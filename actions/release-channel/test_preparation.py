import json
from pathlib import Path
import tempfile
import unittest
from stable_policy import policy
from stable_policy.preparation_contract import exercise


class PreparationVectorsTest(unittest.TestCase):
    def test_container_version_tag_and_digest_preserve_artifact_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            accepted, candidate = root / 'accepted.json', root / 'candidate.json'
            digest = 'a' * 64
            image = 'registry.example.org:5000/team/api'

            def write_bundle(path, uri, sha256):
                path.write_text(json.dumps({'schema_version': 1, 'line': '1.4', 'components': {
                    'api': {'version': '1.4.0', 'artifact': {'kind': 'container', 'uri': uri, 'sha256': sha256}},
                }}))

            write_bundle(accepted, f'{image}@sha256:{digest}', digest)
            write_bundle(candidate, f'{image}:v1.4.0', digest)
            self.assertEqual(policy.validate(accepted, candidate)['components']['api']['artifact']['sha256'], digest)
            write_bundle(candidate, f'{image}:v1.4.0', 'b' * 64)
            with self.assertRaisesRegex(policy.PolicyError, 'immutable'):
                policy.validate(accepted, candidate)
            write_bundle(candidate, f'{image}:v1.4.1', digest)
            with self.assertRaisesRegex(policy.PolicyError, 'Container tag'):
                policy.validate(accepted, candidate)


def make_vector_test(vector):
    def run(self):
        if vector['accepted']:
            self.assertIs(exercise(vector['case'])['publication_authorized'], False)
        else:
            with self.assertRaises(ValueError): exercise(vector['case'])
    return run


for vector in json.loads((Path(__file__).parent / 'stable_policy/preparation-vectors.json').read_text()):
    setattr(PreparationVectorsTest, 'test_' + vector['case'].replace('-', '_'), make_vector_test(vector))
