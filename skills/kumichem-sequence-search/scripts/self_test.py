#!/usr/bin/env python3
"""Self-contained local client contract check; never contacts a scientific API."""
import hashlib
import http.server
import json
from pathlib import Path
import tempfile
import threading
import urllib.parse
from client import Client

ROOT = Path(__file__).resolve().parents[1]
TOOL = {'kumichem-aso-activity':'aso_activity','kumichem-rna-structure':'rna_structure','kumichem-sequence-search':'sequence_search'}[ROOT.name]

class Fixture(http.server.BaseHTTPRequestHandler):
    submissions = []
    created = {}
    drop_first_reply = True
    def log_message(self, *args): pass
    def reply(self, body):
        raw=json.dumps(body).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def body(self):return json.loads(self.rfile.read(int(self.headers['Content-Length'])))
    def auth(self):assert self.headers.get('Authorization')=='Bearer offline-fixture-only'
    def do_POST(self):
        self.auth(); body=self.body()
        if self.path=='/api/sessions':return self.reply({'session_id':'fixture-session'})
        if self.path=='/api/quotes':
            assert body['tool']==TOOL;return self.reply({'credits':1,'units':1,'price_version':'fixture-not-real-pricing'})
        assert self.path=='/api/tools/'+TOOL+'/jobs'
        key=self.headers.get('Idempotency-Key');assert key
        self.submissions.append((key,body));self.created.setdefault(key,'fixture-job')
        if type(self).drop_first_reply:
            type(self).drop_first_reply=False;self.close_connection=True;return
        return self.reply({'job_id':'fixture-job','status':'completed'})
    def do_GET(self):
        self.auth()
        if urllib.parse.urlsplit(self.path).path.endswith('/result'):return self.reply({'result':{'fixture_only':True,'tool':TOOL}})
        if self.path=='/api/releases':
            required=json.loads((ROOT/'package_manifest.json').read_text())['requires']['tools']
            return self.reply({'protocol_version':1,'sha256':'fixture-release','tools':{name:{'version':str(major)+'.0.0' if isinstance(major,int) else major,'available':True} for name,major in required.items()}})
        if self.path.startswith('/api/operations/'):
            assert self.path.split('/')[-1] in self.created
            return self.reply({'job_id':'fixture-job','status':'completed'})
        if self.path.startswith('/api/jobs/'):return self.reply({'job_id':'fixture-job','status':'completed'})
        return self.reply({'tool':TOOL,'fixture_only':True})

def main():
    assets=list((ROOT/'assets').glob('*.json'));assert assets
    for asset in assets:assert isinstance(json.loads(asset.read_text()),dict)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Fixture)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with tempfile.TemporaryDirectory() as work:
            c=Client(work,url=f'http://127.0.0.1:{server.server_port}/api',key='offline-fixture-only')
            payload=json.loads(assets[0].read_text())
            c.request('GET','/tools/'+TOOL);c.request('POST','/quotes',{'tool':TOOL,'arguments':payload});c.session('Offline fixture')
            try:c.submit('lost-reply',TOOL,payload)
            except Exception:pass
            else:raise AssertionError('Expected intentionally lost HTTP reply')
            row=c.state()['operations']['lost-reply'];assert row['idempotency_key'] and not row.get('job_id')
            result=c.resume('lost-reply');assert result['status']=='completed'
            assert len(Fixture.created)==1 and len(Fixture.submissions)==1
            try:c.submit('lost-reply',TOOL,{'changed':True})
            except ValueError:pass
            else:raise AssertionError('Changed operation was accepted')
            saved=Path(work)/result['local_result'];assert json.loads(saved.read_text())['result']['fixture_only'] is True;saved.write_text('tampered')
            try:c.resume('lost-reply')
            except ValueError:pass
            else:raise AssertionError('Result tampering was not detected')
            assert 'offline-fixture-only' not in (Path(work)/'api_state.json').read_text()
            assert 'offline-fixture-only' not in (Path(work)/'api_calls.jsonl').read_text()
    finally:server.shutdown();server.server_close();thread.join()
    manifest=ROOT/'package_manifest.json'
    if manifest.exists():
        for name,expected in json.loads(manifest.read_text())['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name
    print(json.dumps({'status':'passed','tool':TOOL,'json_examples':len(assets),'checks':['real_loopback_HTTP','saved_idempotency_after_lost_reply','one_logical_job','changed_input_rejected','evidence_tampering_detected','credentials_not_logged','manifest_hashes'],'scientific_calls':0}))

if __name__=='__main__':main()
