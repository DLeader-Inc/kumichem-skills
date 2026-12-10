"""Three execution forms; no provider SDK, model weights or local scientific runtime."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import stat
import time
import urllib.error
import urllib.parse
import urllib.request

MAX_JSON = 32 * 1024 * 1024
MAX_BATCH_PLAN_REQUEST = 2_000_000
MAX_BATCH_PLAN_RESPONSE = 8_000_000

class APIError(RuntimeError):
    def __init__(self, status, message='KumiChem request failed'):
        self.status = status
        super().__init__(f'{message} (HTTP {status})')

class SubmissionUncertain(RuntimeError):
    """The request may have been accepted. Reconcile its key before any new submit."""
    def __init__(self, operation_key, path):
        self.operation_key, self.path = operation_key, path
        super().__init__('Submission outcome unknown; recover the existing operation key before submitting again')

class ObservationTimeout(TimeoutError):
    def __init__(self, run_id):
        self.run_id = run_id
        super().__init__('Observation deadline reached; the remote task was not cancelled. Resume by its existing ID')

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise APIError(code, 'Redirect refused')

def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', value):
        raise ValueError('Invalid resource identifier')
    return value

def operation(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.:-]{1,200}', value):
        raise ValueError('An explicit valid idempotency key is required')
    return value

def hosted_operation(value):
    operation(value)
    if len(value) > 128 or value in ('.', '..'):
        raise ValueError('Hosted execution requires an idempotency key of 1–128 safe characters')
    return value

def template_options(template_id, template_sha256, template_mode):
    if template_mode not in (None, 'auto', 'none'):
        raise ValueError('template_mode must be auto or none')
    if template_mode == 'none' and (template_id is not None or template_sha256 is not None):
        raise ValueError('A pinned template cannot be combined with template_mode=none')
    fields = {}
    if template_id is not None: fields['template_id'] = template_id
    if template_sha256 is not None: fields['template_sha256'] = template_sha256
    if template_mode is not None: fields['template_mode'] = template_mode
    return fields

class Client:
    def __init__(self, api_url=None, api_key=None, *, timeout=60, config_file=None):
        config = {}
        private = config_file or os.environ.get('KUMICHEM_CONFIG_FILE')
        path = Path(private).expanduser() if private else Path.home() / '.config/kumichem/credentials.json'
        if private or (api_key is None and path.exists()):
            if path.is_symlink() or not path.is_file() or stat.S_IMODE(path.stat().st_mode) & 0o077:
                raise ValueError('Credentials must be a private regular file (chmod 600)')
            config = json.loads(path.read_text())
            if not isinstance(config, dict):
                raise ValueError('Invalid private configuration')
        configured = (api_url or os.environ.get('KUMICHEM_V3_API_URL') or os.environ.get('KUMICHEM_API_URL')
                      or config.get('api_url') or 'https://api.kumichem.ai/api')
        self.api_url = configured.rstrip('/')
        parsed = urllib.parse.urlsplit(self.api_url)
        if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
                or parsed.query or parsed.fragment or parsed.path != '/api'):
            raise ValueError('An HTTPS V3 API base ending in /api is required')
        secret = api_key or os.environ.get('KUMICHEM_API_KEY') or config.get('api_key')
        if not secret and os.environ.get('KUMICHEM_API_KEY_FILE'):
            with Path(os.environ['KUMICHEM_API_KEY_FILE']).open() as source:
                secret = source.read(8193).strip()
        if not isinstance(secret, str) or not secret or len(secret) > 8192 or '\r' in secret or '\n' in secret:
            raise ValueError('Configure a valid KUMICHEM_API_KEY_FILE or API key')
        self._key = secret
        self.timeout = timeout
        # Preserve configured session proxies and CA trust; never follow credential redirects.
        self._opener = urllib.request.build_opener(NoRedirect())

    def __repr__(self):
        return f'Client(api_url={self.api_url!r}, api_key=<redacted>)'

    def request(self, method, path, body=None, *, operation_key=None, query=None, expected_id=None):
        if (not re.fullmatch(r'/[A-Za-z0-9_./:-]*', path) or path.startswith('//')
                or any(part in ('.', '..') for part in path.split('/'))):
            raise ValueError('Invalid API path')
        headers = {'Authorization': 'Bearer ' + self._key, 'Accept': 'application/json'}
        planning = method == 'POST' and path.startswith('/tools/') and path.endswith('/batch-plan')
        if operation_key is not None:
            headers['Idempotency-Key'] = operation(operation_key)
        payload = None if body is None else json.dumps(body, allow_nan=False, separators=(',', ':')).encode()
        if payload is not None:
            if planning and len(payload) >= MAX_BATCH_PLAN_REQUEST:
                raise APIError(413, 'Batch plan request must be under 2 MB; partition the inputs')
            headers['Content-Type'] = 'application/json'
        url = self.api_url + path + ('?' + urllib.parse.urlencode(query) if query else '')
        req = urllib.request.Request(url, data=payload, headers=headers, method=method)
        response_limit = MAX_BATCH_PLAN_RESPONSE if planning else MAX_JSON
        try:
            with self._opener.open(req, timeout=self.timeout) as response:
                data = response.read(response_limit + 1)
            if len(data) > response_limit:
                if planning:
                    raise APIError(502, 'Batch plan response exceeds 8 MB; partition the inputs')
                if method == 'POST' and operation_key:
                    raise SubmissionUncertain(operation_key, path)
                raise APIError(502, 'Response exceeds client limit; use advertised file artifacts')
            value = json.loads(data)
            valid = isinstance(value, dict)
            if expected_id:
                valid = valid and isinstance(value.get(expected_id), str) and bool(re.fullmatch(r'[A-Za-z0-9_-]{1,128}', value[expected_id]))
            if not valid:
                if method == 'POST' and operation_key:
                    raise SubmissionUncertain(operation_key, path)
                raise APIError(502, 'Invalid response shape')
            return value
        except urllib.error.HTTPError as error:
            if planning and error.code == 413:
                raise APIError(413, 'Batch plan request is too large; partition the inputs') from None
            if planning and error.code == 422:
                raise APIError(422, 'Invalid batch plan input; check the tool schema and planning limits') from None
            if method == 'POST' and operation_key and (error.code >= 500 or error.code == 408):
                raise SubmissionUncertain(operation_key, path) from None
            messages = {401:'Invalid or revoked credential',403:'Account or resource access denied',404:'Resource not found',409:'State or idempotency conflict',422:'Invalid input; inspect the advertised schema',429:'Capacity or account limit reached',503:'Service unavailable'}
            raise APIError(error.code, messages.get(error.code, 'KumiChem request failed')) from None
        except (json.JSONDecodeError, UnicodeError):
            if method == 'POST' and operation_key:
                raise SubmissionUncertain(operation_key, path) from None
            raise APIError(502, 'Invalid JSON response') from None
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException):
            if planning:
                raise APIError(503, 'Batch planner unavailable') from None
            if method == 'POST' and operation_key:
                raise SubmissionUncertain(operation_key, path) from None
            raise APIError(503, 'Observation failed; retain accepted resource identifiers') from None

    def identity(self): return self.request('GET', '/identity')
    def capabilities(self): return self.request('GET', '/v3/skills')
    def tools(self): return self.request('GET', '/tools')
    def tool(self, name): return self.request('GET', '/tools/' + identifier(name))
    def quote(self, name, arguments): return self.request('POST', '/quotes', {'tool':name,'arguments':arguments})
    def batch_plan(self, tool, arguments):
        """Quote planned batches and return their full arguments without creating jobs."""
        if not isinstance(arguments, dict):
            raise ValueError('Batch arguments must be a JSON object')
        return self.request('POST', '/tools/' + identifier(tool) + '/batch-plan', {'arguments': arguments})

    def atomic_session(self, title=''):
        return self.request('POST', '/sessions', {'title':title})
    def submit_tool(self, name, arguments, *, operation_key, session_id=None):
        body = {'arguments':arguments}
        if session_id is not None: body['session_id'] = identifier(session_id)
        return self.request('POST', '/tools/' + identifier(name) + '/jobs', body, operation_key=operation_key, expected_id='job_id')
    def tool_job(self, job_id): return self.request('GET', '/jobs/' + identifier(job_id))
    def tool_result(self, job_id, *, full=False):
        return self.request('GET', '/jobs/' + identifier(job_id) + '/result', query={'view':'full' if full else 'summary'})
    def cancel_tool(self, job_id): return self.request('DELETE', '/jobs/' + identifier(job_id))
    def recover_tool(self, operation_key): return self.request('GET', '/operations/' + operation(operation_key))
    def workflows(self): return self.request('GET', '/v3/workflows')
    def workflow(self, workflow_id): return self.request('GET', '/v3/workflows/' + identifier(workflow_id))
    def start_interactive(self, workflow_id, revision, inputs, *, operation_key):
        return self.request('POST', '/v3/interactive-runs', {'workflow_id':identifier(workflow_id),'revision':revision,'inputs':inputs}, operation_key=operation_key, expected_id='run_id')
    def interactive_run(self, run_id): return self.request('GET', '/v3/interactive-runs/' + identifier(run_id))
    def recover_interactive(self, operation_key): return self.request('GET', '/v3/interactive-operations/' + operation(operation_key))
    def record_step(self, run_id, step_id, *, expected_version, status, evidence, reason=None):
        body = {'expected_version':expected_version,'status':status,'evidence':evidence}
        if reason is not None: body['reason'] = reason
        return self.request('PUT', '/v3/interactive-runs/' + identifier(run_id) + '/steps/' + identifier(step_id), body)

    def download_artifact(self, artifact, destination, *, limit_bytes=256 * 1024 * 1024):
        """Use only a returned URL. Never infer S3 URLs from object keys/local paths."""
        raw = artifact.get('presigned_url') or artifact.get('url')
        if not isinstance(raw, str) or not raw or any(c in raw for c in ('\r','\n')):
            raise ValueError('An explicit advertised artifact URL is required')
        url = urllib.parse.urljoin(self.api_url + '/', raw)
        parsed, base = urllib.parse.urlsplit(url), urllib.parse.urlsplit(self.api_url)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise ValueError('An HTTPS artifact URL without credentials is required')
        checksum = artifact.get('sha256')
        if checksum is not None and (not isinstance(checksum, str) or not re.fullmatch(r'[a-fA-F0-9]{64}', checksum)):
            raise ValueError('Invalid advertised checksum')
        headers = {}
        if (parsed.scheme, parsed.netloc) == (base.scheme, base.netloc) and parsed.path.startswith(base.path + '/'):
            headers['Authorization'] = 'Bearer ' + self._key
        request = urllib.request.Request(url, headers=headers)
        target = Path(destination)
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        digest, size = hashlib.sha256(), 0
        try:
            with os.fdopen(fd, 'wb') as output:
                try:
                    with self._opener.open(request, timeout=self.timeout) as response:
                        while chunk := response.read(65536):
                            size += len(chunk)
                            if size > limit_bytes: raise ValueError('Artifact exceeds configured download limit')
                            digest.update(chunk)
                            output.write(chunk)
                except urllib.error.HTTPError as error:
                    raise APIError(error.code, 'Artifact access failed; refresh advertised links') from None
            if checksum and digest.hexdigest() != checksum.lower():
                raise ValueError('Artifact checksum mismatch')
            advertised_size = artifact.get('file_size')
            if isinstance(advertised_size, int) and size != advertised_size:
                raise ValueError('Artifact size mismatch')
        except BaseException:
            target.unlink(missing_ok=True)
            raise
        return {'path':str(target),'bytes':size,'sha256':digest.hexdigest(),'source_sha256_verified':checksum is not None}

    def interactive_workflow(self, run_id):
        """Get the frozen package belonging to this run, not a newer catalogue revision."""
        return self.request('GET', '/v3/interactive-runs/' + identifier(run_id) + '/workflow')

    def agent_templates(self): return self.request('GET', '/v3/agent-templates')
    def agent_entitlements(self): return self.request('GET', '/v3/agent-entitlements')

    def start_agent_run(self, query, *, operation_key, language='en', template_id=None, template_sha256=None, template_mode=None):
        body = {'query':query, 'language':language}
        body.update(template_options(template_id, template_sha256, template_mode))
        return self.request('POST', '/v3/agent-runs', body, operation_key=hosted_operation(operation_key), expected_id='execution_id')

    def continue_agent(self, session_id, query, *, operation_key, language='en', template_id=None, template_sha256=None, template_mode=None):
        """Explicitly create a new turn. Observing a task never calls this method."""
        body = {'query':query, 'language':language}
        body.update(template_options(template_id, template_sha256, template_mode))
        return self.request('POST', '/v3/sessions/' + identifier(session_id) + '/turns', body, operation_key=hosted_operation(operation_key), expected_id='execution_id')

    def recover_agent(self, operation_key, *, session_id=None):
        query = {'session_id':identifier(session_id)} if session_id else None
        return self.request('GET', '/v3/operations/' + hosted_operation(operation_key), query=query)

    def agent_run(self, execution_id): return self.request('GET', '/v3/agent-runs/' + identifier(execution_id))
    def agent_plan(self, execution_id): return self.request('GET', '/v3/agent-runs/' + identifier(execution_id) + '/plan')
    def agent_events(self, execution_id): return self.request('GET', '/v3/agent-runs/' + identifier(execution_id) + '/events')
    def agent_result(self, execution_id): return self.request('GET', '/v3/agent-runs/' + identifier(execution_id) + '/result')
    def agent_artifacts(self, execution_id): return self.request('GET', '/v3/agent-runs/' + identifier(execution_id) + '/artifacts')
    def agent_structures(self, execution_id): return self.request('GET', '/v3/agent-runs/' + identifier(execution_id) + '/structures')
    def cancel_agent(self, execution_id): return self.request('POST', '/v3/agent-runs/' + identifier(execution_id) + '/cancel', {})

    def wait_agent(self, execution_id, *, timeout=1800, interval=5):
        """Observe existing execution; a completed state is not scientific approval."""
        import math
        if not math.isfinite(timeout) or timeout < 0 or not math.isfinite(interval) or interval <= 0:
            raise ValueError('Use a finite observation deadline and positive polling interval')
        deadline = time.monotonic() + timeout
        while True:
            state = self.agent_run(execution_id)
            if not isinstance(state.get('is_complete'), bool):
                raise APIError(502, 'Invalid execution state; inspect the advertised contract')
            if state['is_complete']:
                return state
            remaining = deadline - time.monotonic()
            if remaining <= 0: raise ObservationTimeout(execution_id)
            time.sleep(min(interval, remaining))
