"""A standard Skills CLI installation is never owned by the API updater."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class SourceOwnerTest(unittest.TestCase):
    def test_standard_cli_lock_rejects_api_update(self):
        spec=importlib.util.spec_from_file_location('owner_helper',ROOT/'skills/kumichem-aso-activity/scripts/maintenance.py')
        helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
        spec=importlib.util.spec_from_file_location('owner_connector',ROOT/'connect.py')
        connector=importlib.util.module_from_spec(spec);spec.loader.exec_module(connector)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);suite=root/'.agents/skills';suite.mkdir(parents=True)
            (root/'skills-lock.json').write_text(json.dumps({'version':1,'skills':{'kumichem-aso-activity':{'source':'DLeader-Inc/kumichem-skills'}}}))
            self.assertEqual(helper.installation_manager(suite),'skills-cli')
            with self.assertRaisesRegex(connector.SetupError,'CLI-managed'):
                connector.update({'api_url':'https://example.invalid/api'},'codex',suite,replace=True)


if __name__=='__main__':unittest.main()
