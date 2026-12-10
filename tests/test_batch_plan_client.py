"""Read-only batch planning through the public SDK and the bundled CLI."""
import copy
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, Mock, patch
from urllib.error import HTTPError


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'clients'))
from kumichem_skills_v3 import APIError, Client


TOOL = 'fixture_tool'
PATH = f'/api/tools/{TOOL}/batch-plan'
QUOTE_PATH = '/api/quotes'
KEY = 'fixture-connection'
ARGS = {
    'mode': 'fixture',
    'items': [
        {'id': 'input-a', 'seed': 11, 'input': 'private-fixture-a'},
        {'id': 'input-b', 'seed': 17, 'input': 'private-fixture-b'},
    ],
}
def make_batch(index):
    body = {'mode': ARGS['mode'], 'items': [ARGS['items'][index]]}
    wire = json.dumps(body, sort_keys=True, separators=(',', ':')).encode()
    return {'batch_number': index + 1, 'input_indexes': [index],
            'input_sha256': hashlib.sha256(wire).hexdigest(), 'arguments': body, 'quote': {'credits': 1}}


PLAN = {
    'tool': TOOL,
    'batch_count': 2,
    'batches': [make_batch(0), make_batch(1)],
    'quoted_credits_total': '2',
    'scientific_jobs_created': 0,
}


class BatchPlanSDKTests(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, {}, clear=True):
            self.client = Client('https://fixture.test/api', KEY)
        self.client._opener = Mock()

    def test_returns_full_plan_from_exact_authenticated_route(self):
        original = copy.deepcopy(ARGS)
        self.client._opener.open.return_value = io.BytesIO(json.dumps(PLAN).encode())

        self.assertEqual(self.client.batch_plan(TOOL, ARGS), PLAN)

        request = self.client._opener.open.call_args.args[0]
        self.assertEqual(request.get_method(), 'POST')
        self.assertEqual(request.full_url, 'https://fixture.test' + PATH)
        self.assertEqual(request.get_header('Authorization'), 'Bearer ' + KEY)
        self.assertIsNone(request.get_header('Idempotency-key'))
        self.assertEqual(json.loads(request.data), {'arguments': original})
        self.assertEqual(ARGS, original)
        self.client._opener.open.assert_called_once()

    def test_invalid_identifier_and_payload_never_leave_client(self):
        with self.assertRaisesRegex(ValueError, 'identifier'):
            self.client.batch_plan('../sessions', ARGS)
        with self.assertRaisesRegex(ValueError, 'JSON object'):
            self.client.batch_plan(TOOL, ['invalid'])
        self.client._opener.open.assert_not_called()

    def test_request_limit_counts_the_arguments_wrapper(self):
        # The inner object fits but adding the wrapper exceeds the wire budget.
        arguments = {'input': 'x' * 1_999_975}
        size = len(json.dumps(arguments, separators=(',', ':')).encode())
        self.assertLess(size, 2_000_000)
        with self.assertRaisesRegex(APIError, 'partition the inputs') as error:
            self.client.batch_plan(TOOL, arguments)
        self.assertEqual(error.exception.status, 413)
        self.client._opener.open.assert_not_called()

    def test_only_planner_reads_use_the_planning_response_limit(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps(PLAN).encode()
        self.client._opener.open.return_value = response

        self.client.batch_plan(TOOL, ARGS)
        response.read.assert_called_once_with(8_000_001)
        response.read.reset_mock()
        self.client.tools()
        response.read.assert_called_once_with(32 * 1024 * 1024 + 1)

    def test_large_plan_response_requests_partition(self):
        self.client._opener.open.return_value = io.BytesIO(b' ' * 8_000_001)
        with self.assertRaisesRegex(APIError, 'exceeds 8 MB') as error:
            self.client.batch_plan(TOOL, ARGS)
        self.assertEqual(error.exception.status, 502)

    def test_auth_failure_hides_payload_and_does_not_submit(self):
        self.client._opener.open.side_effect = HTTPError(
            'https://fixture.test' + PATH, 403, 'Forbidden', {},
            io.BytesIO(json.dumps(ARGS).encode()),
        )
        with self.assertRaises(APIError) as error:
            self.client.batch_plan(TOOL, ARGS)
        self.assertEqual(error.exception.status, 403)
        self.assertNotIn(KEY, str(error.exception))
        self.assertNotIn('private-fixture-a', str(error.exception))
        self.client._opener.open.assert_called_once()


class BatchPlanCLITests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.paths = Path(temporary.name)
        self.calls = []
        self.status = 200
        self.plan = copy.deepcopy(PLAN)
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                owner.calls.append((self.path, self.headers.get('Authorization'),
                                    self.headers.get('Idempotency-Key'), body))
                if self.path == PATH:
                    data = owner.plan if owner.status == 200 else ARGS
                elif self.path == QUOTE_PATH:
                    data = {'credits': 1}
                else:
                    self.send_error(404)
                    return
                response = json.dumps(data).encode()
                self.send_response(owner.status)
                self.send_header('Content-Length', str(len(response)))
                self.end_headers()
                self.wfile.write(response)

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.arguments = self.paths / 'arguments.json'
        self.arguments.write_text(json.dumps(ARGS), encoding='utf-8')
        self.arguments.chmod(0o600)
        self.config = self.paths / 'private.json'
        self.config.write_text(json.dumps({'api_url': f'http://127.0.0.1:{server.server_port}/api',
                                           'api_key': KEY}), encoding='utf-8')
        self.config.chmod(0o600)

    def call_cli(self, *command):
        # Exercise a standalone Skill install, not only the suite's V3 entry point.
        cli = ROOT / 'skills/kumichem-rna-structure/scripts/client.py'
        env = {k:v for k,v in os.environ.items() if not k.startswith('KUMICHEM_')}
        return subprocess.run(
            [sys.executable, str(cli), '--run', str(self.paths / 'run'),
             '--config', str(self.config), *(command or ('batch-plan', TOOL, str(self.arguments)))],
            capture_output=True, text=True, env=env, timeout=10,
        )

    def test_compact_stdout_and_private_full_plan(self):
        result = self.call_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls, [(PATH, 'Bearer ' + KEY, None, {'arguments': ARGS})])
        summary = json.loads(result.stdout)
        self.assertEqual(len(summary['batches']), 2)
        self.assertEqual(summary['scientific_jobs_created'], 0)
        run = self.paths / 'run'
        self.assertFalse((run / 'api_state.json').exists())
        saved = run / summary['local_plan']
        self.assertEqual(saved.parent, run / 'plans')
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(saved.read_text()), PLAN)
        for row, batch in zip(summary['batches'], PLAN['batches']):
            arguments_file = Path(row['arguments_file'])
            self.assertEqual(arguments_file, run / 'plans' / 'arguments' / (batch['input_sha256'] + '.json'))
            self.assertEqual(arguments_file.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(arguments_file.read_text()), batch['arguments'])
            self.assertEqual({k:v for k,v in row.items() if k != 'arguments_file'},
                             {k:v for k,v in batch.items() if k != 'arguments'})
        self.assertEqual(json.loads(self.arguments.read_text()), ARGS)
        log = (run / 'api_calls.jsonl').read_text()
        self.assertEqual(json.loads(log)['path'], PATH.removeprefix('/api'))
        for text in (result.stdout, result.stderr, log):
            self.assertNotIn(KEY, text)
            self.assertNotIn('private-fixture-a', text)

    def test_quote_consumes_the_returned_path_directly(self):
        result = self.call_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        args_file = json.loads(result.stdout)['batches'][1]['arguments_file']
        quote = self.call_cli('quote', TOOL, args_file)
        self.assertEqual(quote.returncode, 0, quote.stderr)
        self.assertEqual(json.loads(quote.stdout), {'credits': 1})
        self.assertEqual(self.calls[-1], (QUOTE_PATH, 'Bearer ' + KEY, None,
                                         {'tool': TOOL, 'arguments': PLAN['batches'][1]['arguments']}))

    def test_replan_fetches_fresh_quote_and_reuses_identical_argument_files(self):
        first = json.loads(self.call_cli().stdout)
        args_file = Path(first['batches'][0]['arguments_file'])
        inode = args_file.stat().st_ino
        self.plan['batches'][0]['quote']['credits'] = 3
        self.plan['quoted_credits_total'] = '4'

        result = self.call_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        second = json.loads(result.stdout)
        self.assertEqual(len(self.calls), 2)
        self.assertNotEqual(first['local_plan'], second['local_plan'])
        self.assertEqual(second['quoted_credits_total'], '4')
        self.assertEqual(second['batches'][0]['arguments_file'], str(args_file))
        self.assertEqual(args_file.stat().st_ino, inode)

    def test_existing_mismatched_file_is_preserved(self):
        first = json.loads(self.call_cli().stdout)
        path = Path(first['batches'][0]['arguments_file'])
        path.write_text('{"edited": true}\n', encoding='utf-8')

        rejected = self.call_cli()
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn('Existing plan file has different contents', rejected.stderr)
        self.assertEqual(rejected.stdout, '')
        self.assertEqual(json.loads(path.read_text()), {'edited': True})

    def test_hash_mismatch_writes_no_plan_or_batch_files(self):
        self.plan['batches'][1]['input_sha256'] = 'f' * 64
        rejected = self.call_cli()
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn('Invalid batch arguments or input hash', rejected.stderr)
        self.assertEqual(rejected.stdout, '')
        self.assertFalse((self.paths / 'run/plans').exists())

    def test_server_cannot_return_more_than_64_batches(self):
        self.plan['batches'] = [self.plan['batches'][0]] * 65
        rejected = self.call_cli()
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn('Invalid batch plan response', rejected.stderr)
        self.assertFalse((self.paths / 'run/plans').exists())

    def test_rejected_plan_creates_no_evidence_or_job(self):
        self.status = 403
        result = self.call_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('HTTP 403', result.stderr)
        self.assertNotIn(KEY, result.stderr)
        self.assertNotIn('private-fixture-a', result.stderr)
        self.assertEqual(self.calls, [(PATH, 'Bearer ' + KEY, None, {'arguments': ARGS})])
        self.assertFalse((self.paths / 'run/plans').exists())
        self.assertFalse((self.paths / 'run/api_state.json').exists())

    def test_oversized_arguments_never_leave_cli(self):
        self.arguments.write_text(json.dumps({'items': ['x' * 2_000_000]}), encoding='utf-8')
        result = self.call_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('HTTP 413', result.stderr)
        self.assertIn('partition the inputs', result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertEqual(self.calls, [])

    def test_server_size_and_schema_errors_are_actionable_and_private(self):
        for status, message in [(413, 'partition the inputs'), (422, 'check the tool schema')]:
            with self.subTest(status=status):
                self.status = status
                result = self.call_cli()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f'HTTP {status}', result.stderr)
                self.assertIn(message, result.stderr)
                self.assertNotIn('private-fixture-a', result.stderr)
