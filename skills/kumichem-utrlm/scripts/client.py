#!/usr/bin/env python3
"""Standard-library SaaS client. No model SDK, agent loop or embedded credential."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid


MAX_BATCH_PLAN_REQUEST = 2_000_000
MAX_BATCH_PLAN_RESPONSE = 8_000_000
MAX_BATCHES_PER_PLAN = 64


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def write_json(path, obj, *, immutable=False):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(obj, stream, indent=2, allow_nan=False, sort_keys=immutable)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        if immutable:
            link_verified_json(temp, path)
        else:
            os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)


def link_verified_json(temp, path):
    """Publish a complete private file once, and reuse only identical bytes."""
    try:
        os.link(temp, path)
    except FileExistsError:
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            raise ValueError('Existing plan file cannot be safely reused') from None
        with os.fdopen(fd, 'rb') as existing:
            mode = os.fstat(existing.fileno()).st_mode
            if not stat.S_ISREG(mode) or mode & 0o077:
                raise ValueError('Existing plan file must be a private regular file')
            expected = Path(temp).read_bytes()
            if existing.read(len(expected) + 1) != expected:
                raise ValueError('Existing plan file has different contents')


class APIError(RuntimeError):
    def __init__(self, status, message=None):
        self.status=status
        detail = message or 'request preserved, inspect account/status before retry'
        super().__init__(f'API HTTP {status}; {detail}')


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError('API redirect refused; configure the exact service URL')


class Client:
    def __init__(self, run_dir, url=None, key=None, config_file=None):
        self.root = Path(run_dir).resolve(); self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        config = {}
        configured = config_file or os.environ.get('KUMICHEM_CONFIG_FILE')
        config_path = Path(configured).expanduser() if configured else Path.home() / '.config/kumichem/credentials.json'
        needs_config = not (url or os.environ.get('KUMICHEM_API_URL')) or (key is None and not os.environ.get('KUMICHEM_API_KEY_FILE') and not os.environ.get('KUMICHEM_API_KEY'))
        if configured or (needs_config and config_path.exists()):
            if config_path.is_symlink() or not config_path.is_file() or config_path.stat().st_mode & 0o077:
                raise ValueError('Credentials JSON must be a private regular file (chmod 600)')
            try: config = json.loads(config_path.read_text())
            except (ValueError, UnicodeError): raise ValueError('Invalid credentials JSON') from None
            if not isinstance(config, dict): raise ValueError('Invalid credentials JSON')
        self.url = (url or os.environ.get('KUMICHEM_API_URL') or config.get('api_url') or 'https://api.kumichem.ai/api').rstrip('/')
        parsed = urllib.parse.urlparse(self.url)
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError('API URL must not contain credentials, query or fragment')
        if parsed.scheme != 'https' and not (parsed.scheme == 'http' and parsed.hostname in {'localhost', '127.0.0.1', '::1'}):
            raise ValueError('Configure HTTPS KUMICHEM_API_URL (HTTP allowed only on loopback)')
        if not self.url.endswith('/api'): self.url += '/api'
        if key is None:
            key_file = os.environ.get('KUMICHEM_API_KEY_FILE')
            if key_file:
                p = Path(key_file)
                if not p.is_file() or p.stat().st_mode & 0o077:
                    raise ValueError('API key file must be private (0600 or 0400)')
                key = p.read_text().strip()
            else: key = (os.environ.get('KUMICHEM_API_KEY') or config.get('api_key', '')).strip()
        if not key: raise ValueError('Configure KUMICHEM_API_KEY_FILE or KUMICHEM_API_KEY')
        self.key = key

    def request(self, method, path, body=None, idem=None):
        started = time.monotonic(); outcome = "error"
        try:
            result = self._request(method, path, body, idem)
            outcome = "response_received"
            return result
        finally:
            fd = os.open(self.root / "api_calls.jsonl", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            with os.fdopen(fd, "a") as stream:
                fcntl.flock(stream, fcntl.LOCK_EX)
                stream.write(json.dumps({"method": method, "path": path, "outcome": outcome, "elapsed_seconds": time.monotonic() - started}) + "\n")

    def _request(self, method, path, body=None, idem=None):
        planning = method == 'POST' and path.startswith('/tools/') and path.endswith('/batch-plan')
        headers = {'Authorization': 'Bearer ' + self.key, 'Content-Type': 'application/json'}
        if isinstance(body,bytes):headers['Content-Type']='application/octet-stream'
        if idem: headers['Idempotency-Key'] = idem
        if method=='POST' and path.startswith('/tools/') and (self.root/'versions.lock.json').is_file():
            lock=json.loads((self.root/'versions.lock.json').read_text())
            tool=urllib.parse.unquote(path.split('/')[2])
            if tool in lock['tools']:
                headers['X-KumiChem-Contracts']=json.dumps({tool:{k:lock['tools'][tool][k] for k in ('version','schema_sha256','model_evidence_sha256','implementation_sha256') if k in lock['tools'][tool]}})
        payload = None if body is None else body if isinstance(body, bytes) else json.dumps(body, allow_nan=False).encode()
        if planning and payload is not None and len(payload) >= MAX_BATCH_PLAN_REQUEST:
            raise APIError(413, 'batch plan request must be under 2 MB; partition the inputs')
        req = urllib.request.Request(self.url + path, data=payload, headers=headers, method=method)
        try:
            with urllib.request.build_opener(NoRedirect).open(req, timeout=60) as reply:
                if method=='GET' and '/files/' in path:
                    return reply.read(32*1024*1024+1)
                if planning:
                    data = reply.read(MAX_BATCH_PLAN_RESPONSE + 1)
                    if len(data) > MAX_BATCH_PLAN_RESPONSE:
                        raise APIError(502, 'batch plan response exceeds 8 MB; partition the inputs')
                    try:
                        return json.loads(data)
                    except (ValueError, UnicodeError):
                        raise APIError(502, 'invalid batch plan response') from None
                return json.load(reply)
        except urllib.error.HTTPError as exc:
            # Provider bodies may contain request data. Do not dump them or headers.
            if planning and exc.code == 413:
                raise APIError(413, 'batch plan request is too large; partition the inputs') from None
            if planning and exc.code == 422:
                raise APIError(422, 'invalid batch plan input; check the tool schema and planning limits') from None
            raise APIError(exc.code) from None
        except (urllib.error.URLError, TimeoutError):
            if planning:
                raise APIError(503, 'batch planner unavailable') from None
            raise RuntimeError('API response unavailable; use the saved operation to recover, never create a replacement submission') from None

    def batch_plan(self, tool, arguments):
        """Quote planned batches without opening a session or creating jobs."""
        if not isinstance(tool, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', tool):
            raise ValueError('Invalid tool identifier')
        if not isinstance(arguments, dict):
            raise ValueError('Batch arguments must be a JSON object')
        return self.request('POST', '/tools/' + tool + '/batch-plan', {'arguments': arguments})

    def save_batch_plan(self, plan):
        batches = plan.get('batches') if isinstance(plan, dict) else None
        if not isinstance(batches, list) or not 1 <= len(batches) <= MAX_BATCHES_PER_PLAN:
            raise ValueError('Invalid batch plan response')
        batch_files = []
        for batch in batches:
            body = batch.get('arguments') if isinstance(batch, dict) else None
            if not isinstance(body, dict) or digest(body) != batch.get('input_sha256'):
                raise ValueError('Invalid batch arguments or input hash')
            path = self.root / 'plans' / 'arguments' / (batch['input_sha256'] + '.json')
            batch_files.append((batch, body, path))

        (self.root / 'plans').mkdir(mode=0o700, exist_ok=True)
        summaries = []
        for batch, body, path in batch_files:
            write_json(path, body, immutable=True)
            summary = {key: value for key, value in batch.items() if key != 'arguments'}
            summaries.append({**summary, 'arguments_file': str(path)})
        plan_path = Path('plans') / (digest(plan) + '.json')
        write_json(self.root / plan_path, plan, immutable=True)
        return {**plan, 'batches': summaries, 'local_plan': str(plan_path)}

    def upload(self, filename):
        path=Path(filename).expanduser()
        if not path.is_file() or not 0<path.stat().st_size<=16*1024*1024:
            raise ValueError('Upload a FASTQ or gzipped FASTQ file of at most 16 MiB')
        data=path.read_bytes();sha=hashlib.sha256(data).hexdigest()
        with self.locked():
            state=self.state();uploads=state.setdefault('uploads',{})
            fingerprint=digest({'sha256':sha,'name':path.name,'size':len(data)})
            entry=uploads.setdefault(fingerprint,{'operation_id':uuid.uuid4().hex})
            write_json(self.root/'api_state.json',state)
            if not entry.get('id'):
                response=self.request('POST','/uploads',{'name':path.name,'size':len(data),'sha256':sha,'operation_id':entry['operation_id']})
                entry.update(response);write_json(self.root/'api_state.json',state)
            status=self.request('GET','/uploads/'+entry['id'])
            if status['status']!='complete':status=self.request('PUT','/uploads/'+entry['id'],data)
            entry.update(status);write_json(self.root/'api_state.json',state)
            return status

    def download_files(self,operation):
        self.resume(operation)
        with self.locked():
            row=self.state()['operations'][operation]
            if not row.get('result_path'):raise ValueError('No completed file evidence available')
            evidence=json.loads((self.root/row['result_path']).read_text())['result']
            files=evidence.get('files',[]);saved=[]
            destination=self.root/'evidence'/(operation+'-files');destination.mkdir(parents=True,exist_ok=True,mode=0o700)
            for record in files:
                name=record['name']
                if Path(name).name!=name or name in {'.','..'} or '\\' in name:raise ValueError('Unsafe artifact filename')
                path=destination/name
                if path.exists():data=path.read_bytes()
                else:
                    data=self.request('GET','/jobs/'+urllib.parse.quote(row['job_id'],safe='')+'/files/'+urllib.parse.quote(name,safe=''))
                if len(data)!=record['size'] or hashlib.sha256(data).hexdigest()!=record['sha256']:
                    raise ValueError('Artifact size/hash mismatch; existing local evidence was preserved')
                if not path.exists():
                    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
                    with os.fdopen(fd,'wb') as stream:stream.write(data)
                saved.append(str(path.relative_to(self.root)))
            return {'files':saved,'count':len(saved)}

    @contextlib.contextmanager
    def locked(self):
        with (self.root / '.client.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def state(self):
        p = self.root / 'api_state.json'
        state = json.loads(p.read_text()) if p.exists() else {'version': 1, 'api_url': self.url, 'operations': {}}
        if state['api_url'] != self.url: raise ValueError('Run belongs to another API URL; use a new run directory')
        return state

    def session(self, title):
        with self.locked():
            state = self.state()
            if state.get('session_id'): return {'session_id': state['session_id']}
            if state.get('session_pending'): raise ValueError('Ambiguous session creation: recover its ID manually; do not recreate automatically')
            state['session_pending'] = True; write_json(self.root / 'api_state.json', state)
            result = self.request('POST', '/sessions', {'title': title})
            state.update(session_id=result['session_id'], session_pending=False)
            write_json(self.root / 'api_state.json', state); return result

    def submit(self, operation, tool, arguments):
        if not operation or '/' in operation or '\\' in operation or operation in {'.', '..'}:
            raise ValueError('Use a simple unique local operation name')
        from compatibility import check
        check(self)
        with self.locked():
            state = self.state()
            if not state.get('session_id'): raise ValueError('Create/recover a session first')
            body = {'session_id': state['session_id'], 'arguments': arguments}
            fingerprint = digest({'tool': tool, 'body': body})
            row = state['operations'].get(operation)
            if row and row['input_sha256'] != fingerprint:
                raise ValueError('Operation input changed: create a new operation, preserving old evidence')
            if row and row.get('job_id'): return self.request('GET', '/jobs/' + urllib.parse.quote(row['job_id'], safe=''))
            if not row:
                row = {'tool': tool, 'body': body, 'input_sha256': fingerprint, 'idempotency_key': str(uuid.uuid4()), 'status': 'submitting'}
                state['operations'][operation] = row
                write_json(self.root / 'api_state.json', state)
            result = self.request('POST', '/tools/' + urllib.parse.quote(tool, safe='') + '/jobs', body, row['idempotency_key'])
            row.update(job_id=result['job_id'], status=result['status'])
            write_json(self.root / 'api_state.json', state); return result

    def resume(self, operation):
        with self.locked():
            state = self.state(); row = state['operations'][operation]
            if not row.get('job_id'):
                try:
                    result=self.request('GET','/operations/'+urllib.parse.quote(row['idempotency_key'],safe=''))
                except APIError as error:
                    if error.status!=404:raise
                    from compatibility import check
                    check(self)
                    result = self.request('POST', '/tools/' + urllib.parse.quote(row['tool'], safe='') + '/jobs', row['body'], row['idempotency_key'])
                row.update(job_id=result['job_id'], status=result['status'])
                write_json(self.root / 'api_state.json', state)
            status = self.request('GET', '/jobs/' + urllib.parse.quote(row['job_id'], safe=''))
            row['status'] = status['status']; write_json(self.root / 'api_state.json', state)
            if status['status'] in {'completed', 'partial'}:
                path = self.root / 'evidence' / (operation + '.json')
                if row.get('result_sha256'):
                    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != row['result_sha256']:
                        raise ValueError('Local evidence checksum mismatch; preserve and investigate')
                else:
                    result = self.request('GET', '/jobs/' + urllib.parse.quote(row['job_id'], safe='') + '/result?view=full')
                    write_json(path, result)
                    row['result_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
                    row['result_path'] = str(path.relative_to(self.root))
                    write_json(self.root / 'api_state.json', state)
            result = {k:status[k] for k in ('job_id','status','credits','completed_units','execution_seconds','expires_at','error','error_code') if k in status and status[k] is not None}
            if row.get('result_path') and status['status'] in {'completed', 'partial'}:
                from result_views import compact_result
                evidence = json.loads(path.read_text())
                result.update(local_result=row['result_path'], summary=compact_result(row['tool'], evidence.get('result', evidence)))
            return result


def main():
    p = argparse.ArgumentParser(); p.add_argument('--run', required=True); p.add_argument('--config', help='Private credentials JSON; defaults to ~/.config/kumichem/credentials.json')
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('identity', 'tools', 'usage', 'prepare', 'finish'): sub.add_parser(name)
    v=sub.add_parser('check-updates');v.add_argument('--refresh',action='store_true')
    s = sub.add_parser('schema'); s.add_argument('tool')
    s = sub.add_parser('session'); s.add_argument('title')
    s = sub.add_parser('batch-plan', help='Plan and quote batches, then save their arguments locally')
    s.add_argument('tool'); s.add_argument('arguments_file', help='Path to a private JSON arguments file')
    for name in ('quote', 'submit'):
        s = sub.add_parser(name); s.add_argument('tool'); s.add_argument('arguments_file')
        if name == 'submit': s.add_argument('--operation', required=True)
    s = sub.add_parser('resume'); s.add_argument('operation')
    s = sub.add_parser('upload'); s.add_argument('file')
    s = sub.add_parser('download-files'); s.add_argument('operation')
    args = p.parse_args(); c = Client(args.run, config_file=args.config)
    if args.command in ('prepare','finish'):
        from maintenance import prepare,finish
        result=prepare(c) if args.command=='prepare' else finish(c)
        if result.get('restart_required'):os.execv(sys.executable,[sys.executable,str(Path(__file__).absolute()),*sys.argv[1:]])
        if args.command=='prepare' and result['status']=='ready':
            from compatibility import check
            result['lock']=check(c)['lock']
    elif args.command == 'check-updates':
        from compatibility import check
        result=check(c,refresh=args.refresh)
    elif args.command in ('identity', 'tools', 'usage'): result = c.request('GET', '/' + args.command)
    elif args.command == 'schema': result = c.request('GET', '/tools/' + urllib.parse.quote(args.tool, safe=''))
    elif args.command == 'session': result = c.session(args.title)
    elif args.command == 'resume': result = c.resume(args.operation)
    elif args.command == 'upload': result = c.upload(args.file)
    elif args.command == 'download-files': result = c.download_files(args.operation)
    elif args.command == 'batch-plan':
        arguments = json.loads(Path(args.arguments_file).read_text(encoding='utf-8'))
        result = c.save_batch_plan(c.batch_plan(args.tool, arguments))
    else:
        arguments = json.loads(Path(args.arguments_file).read_text())
        result = c.request('POST', '/quotes', {'tool': args.tool, 'arguments': arguments}) if args.command == 'quote' else c.submit(args.operation, args.tool, arguments)
    print(json.dumps(result, indent=2))

if __name__ == '__main__': main()
