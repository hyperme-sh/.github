"""Conservative, offline validation of coordinated release bundles."""
from __future__ import annotations

import json
from pathlib import Path
import re

from service_channels import REPOSITORY

VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")
LINE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")
NAME = re.compile(r"[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
IMAGE = re.compile(r"[a-z0-9][a-z0-9._:/-]*@sha256:([0-9a-f]{64})\Z")


class PolicyError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise PolicyError(message)


def version(value):
    match = VERSION.fullmatch(value) if isinstance(value, str) else None
    require(match is not None, f"Invalid stable SemVer: {value!r}")
    return tuple(map(int, match.groups()))


def json_document(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    def invalid(value):
        raise PolicyError(f"Non-finite JSON number: {value}")
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique,
                      parse_constant=invalid)


def contract_path(root, value):
    require(isinstance(value, str) and value, "Contract path is required")
    path = Path(value)
    require(not path.is_absolute() and '..' not in path.parts, "Contract path must stay inside its bundle")
    resolved = (root / path).resolve()
    require(resolved.is_relative_to(root.resolve()), "Contract symlink escapes its bundle")
    require(resolved.is_file(), f"Missing contract: {value}")
    return resolved


def container_reference(artifact, component_version):
    uri = artifact['uri']
    tag = f'v{component_version}'
    repository, _, suffix = uri.rpartition(':')
    if suffix == tag and re.fullmatch(REPOSITORY, repository):
        return uri
    historical = IMAGE.fullmatch(uri)
    require(historical and historical.group(1) == artifact['sha256'], 'Container tag or legacy digest/URI mismatch')
    repository = uri.split('@', 1)[0]
    if ':' in repository.rsplit('/', 1)[-1]:
        repository = repository.rsplit(':', 1)[0]
    return f'{repository}:{tag}'


def load_bundle(manifest):
    manifest = Path(manifest).resolve()
    data = json_document(manifest)
    require(isinstance(data, dict) and type(data.get('schema_version')) is int and data['schema_version'] == 1, 'Unsupported bundle schema')
    line = data.get('line')
    match = LINE.fullmatch(line) if isinstance(line, str) else None
    require(match is not None, 'Release line must be MAJOR.MINOR')
    line_tuple = tuple(map(int, match.groups()))
    components = data.get('components')
    require(isinstance(components, dict) and components, 'A release must contain components')
    entries = {}
    for name, component in components.items():
        require(NAME.fullmatch(name) is not None, f'Invalid component name: {name}')
        require(isinstance(component, dict), f'{name}: component must be an object')
        require(version(component.get('version'))[:2] == line_tuple,
                f'{name}: version must use coordinated line {line}')
        artifact = component.get('artifact')
        require(isinstance(artifact, dict), f'{name}: artifact metadata required')
        require(artifact.get('kind') in ('container', 'package'), f'{name}: unknown artifact kind')
        require(isinstance(artifact.get('sha256'), str) and DIGEST.fullmatch(artifact['sha256']),
                f'{name}: invalid artifact digest')
        require(isinstance(artifact.get('uri'), str) and artifact['uri'], f'{name}: artifact URI required')
        if artifact['kind'] == 'container':
            container_reference(artifact, component['version'])
        # Older published declarations may still list files. The release
        # inventory uses only version and artifact metadata from each entry.
        entries[name] = {'version': component['version'], 'artifact': artifact}
        if 'installer_artifact' in component:
            entries[name]['installer_artifact'] = component['installer_artifact']
    return {**data, 'components': entries}


def same_json(left, right):
    # Python considers True == 1, but those are different API/schema values.
    return json.dumps(left, sort_keys=True, separators=(',', ':'), allow_nan=False) == json.dumps(
        right, sort_keys=True, separators=(',', ':'), allow_nan=False)


def artifact_identity(component):
    artifact = component['artifact']
    if artifact['kind'] == 'container':
        return {**artifact, 'uri': container_reference(artifact, component['version'])}
    return artifact


def validate(previous, candidate):
    old = load_bundle(previous)
    new = load_bundle(candidate)
    old_line = tuple(map(int, old['line'].split('.')))
    new_line = tuple(map(int, new['line'].split('.')))
    require(new_line >= old_line, 'Release line cannot go backwards')
    old_names, new_names = set(old['components']), set(new['components'])
    if old_line == new_line:
        require(old_names == new_names, 'Component membership changes require a coordinated minor release')
    elif old_line[0] == new_line[0]:
        require(old_names <= new_names, 'Removing components requires a major release')
    for name in old_names & new_names:
        before, after = old['components'][name], new['components'][name]
        require(version(after['version']) >= version(before['version']), f'{name}: version rollback')
        if before['version'] == after['version']:
            require(same_json(artifact_identity(before), artifact_identity(after)),
                    f'{name}: existing version is immutable')
    return new
