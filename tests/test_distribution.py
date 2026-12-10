"""Real archive installation and recovery checks, using only a loopback server."""
import hashlib
import http.server
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_release import build

spec=importlib.util.spec_from_file_location('public_connect',ROOT/'connect.py')
connector=importlib.util.module_from_spec(spec);spec.loader.exec_module(connector)


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.home=Path(self.tmp.name);self.dist=self.home/'archives'
        build(ROOT,self.dist)
        owner=self
        class API(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                owner.requests.append(self.path)
                if self.path.startswith('/downloads/'):
                    assert self.headers.get('Authorization') is None
                    p=owner.dist/self.path.rsplit('/',1)[1]
                    raw=p.read_bytes()
                elif self.path=='/api/releases':
                    assert self.headers.get('Authorization') is None
                    raw=json.dumps({'protocol_version':1,'release':'2.12.1','changes':[],'migrations':[]}).encode()
                else:
                    assert self.headers.get('Authorization')=='Bearer synthetic-local-only'
                    body={'/api/identity':{'account_id':'fixture'},'/api/usage':{'available':10},'/api/tools':{'tools':[]},
                          }[self.path]
                    raw=json.dumps(body).encode()
                self.send_response(200);self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        self.requests=[];self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),API)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.config={'api_url':f'http://127.0.0.1:{self.server.server_port}/api','api_key':'synthetic-local-only'}
        self.target=self.home/'.agents/skills'
        self.home_patch=patch.object(connector.Path,'home',return_value=self.home);self.home_patch.start()

    def tearDown(self):
        self.home_patch.stop();self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()

    def install(self):return connector.install(self.config,'codex',destination=self.target)

    def test_full_suite_install_is_idempotent_and_private(self):
        first=self.install();second=self.install()
        expected={entry['name'] for entry in json.loads((ROOT/'release.json').read_text())['skills']}
        self.assertEqual(set(first['skills']), expected)
        self.assertEqual(first['skills'], second['skills'])
        credentials=Path(first['credentials_file']);self.assertEqual(credentials.stat().st_mode&0o777,0o600)
        self.assertFalse(any('synthetic-local-only' in f.read_text() for f in self.target.rglob('*.json')))
        self.assertEqual(connector.update(self.config,'codex',self.target)['updated'],[])
        self.assertFalse(any('/jobs' in p for p in self.requests))

    def test_corrupt_archive_preserves_every_installed_file(self):
        self.install()
        before={p.relative_to(self.target):p.read_bytes() for p in self.target.rglob('*') if p.is_file()}
        archive=next(self.dist.glob('kumichem-aso-activity.zip'));archive.write_bytes(b'corrupt')
        with self.assertRaisesRegex(connector.SetupError,'checksum'):connector.update(self.config,'codex',self.target)
        self.assertEqual(before,{p.relative_to(self.target):p.read_bytes() for p in self.target.rglob('*') if p.is_file()})

    def test_local_edits_survive_and_foreign_manager_is_not_overwritten(self):
        self.install();file=self.target/'kumichem-aso-activity/SKILL.md';file.write_text('Researcher customization')
        with self.assertRaisesRegex(connector.SetupError,'Locally modified'):connector.update(self.config,'codex',self.target)
        self.assertEqual(file.read_text(),'Researcher customization')
        (self.target.parent/'.git').write_text('source checkout marker')
        with self.assertRaises(connector.SetupError):connector.update(self.config,'codex',self.target,replace=True)
        self.assertEqual(file.read_text(),'Researcher customization')


if __name__=='__main__':unittest.main()
