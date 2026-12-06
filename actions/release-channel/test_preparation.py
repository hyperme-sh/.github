import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from stable_policy import policy
from stable_policy.preparation_contract import exercise


class PreparationVectorsTest(unittest.TestCase):
    def test_release_contract_is_read_once_for_digest_and_parsing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'contracts').mkdir()
            raw = b'{"schema_version": 1}'
            (root / 'contracts' / 'api.json').write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            manifest = root / 'release.json'
            manifest.write_text(json.dumps({
                'schema_version': 1,
                'line': '1.4',
                'components': {'api': {
                    'version': '1.4.0',
                    'contract': 'contracts/api.json',
                    'contract_sha256': digest,
                    'artifact': {'kind': 'package', 'sha256': digest, 'uri': 'urn:sha256:' + digest},
                }},
            }))
            with patch.object(policy, '_read_regular', wraps=policy._read_regular) as read:
                _, contracts = policy.load_bundle(manifest)
            self.assertEqual(contracts, {'api': {'schema_version': 1}})
            self.assertEqual([call.args for call in read.call_args_list], [(manifest.resolve(),), ('api.json',)])


def make_vector_test(vector):
    def run(self):
        if vector['accepted']:
            self.assertIs(exercise(vector['case'])['publication_authorized'], False)
        else:
            with self.assertRaises(ValueError): exercise(vector['case'])
    return run


for vector in json.loads((Path(__file__).parent / 'stable_policy/preparation-vectors.json').read_text()):
    setattr(PreparationVectorsTest, 'test_' + vector['case'].replace('-', '_'), make_vector_test(vector))
