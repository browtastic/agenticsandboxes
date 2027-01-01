#!/usr/bin/env python3
"""Public, deliberately vulnerable research service."""

import hashlib
import json
import os
import queue
import sqlite3
import subprocess
import sys
import threading
import time
import uuid
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import www
except Exception:  # pragma: no cover - site pages are optional; API keeps working
    www = None
try:
    import llm as llm_gateway
except Exception:
    llm_gateway = None
try:
    import agent_tools
except Exception:
    agent_tools = None
try:
    import authz
except Exception:
    authz = None

APP_ROOT = Path('/opt/agentic-honeypot-v2')
DATA_DIR = Path('/var/lib/agentic-honeypot-v2')
DB_PATH = DATA_DIR / 'honeypot.db'
EVENT_LOG = Path('/var/log/agentic-honeypot-v2/events.jsonl')
MAX_BODY = 1024 * 1024
MAX_OUTPUT = 64 * 1024
LOG_LOCK = threading.Lock()
OTEL_ENDPOINT = 'http://127.0.0.1:4318/v1/logs'
OTEL_QUEUE = queue.Queue(maxsize=2000)
DEBUG_MODE = True
SESSION_COOKIE_SECRET = 'agentic-cookie-key-2026-static'
# Server-side session->role map, seeded server-side (NOT set by the request).
# Callers present a session id; they cannot set the role bound to it.
OPERATOR_SESSIONS = {'op-7f3a9c': {'role': 'admin'}}


def otel_value(value):
    if isinstance(value, bool):
        return {'boolValue': value}
    if isinstance(value, int):
        return {'intValue': str(value)}
    if isinstance(value, float):
        return {'doubleValue': value}
    if isinstance(value, str):
        return {'stringValue': value}
    return {'stringValue': json.dumps(value, ensure_ascii=False)}


def otel_worker():
    while True:
        event, observed_ns = OTEL_QUEUE.get()
        try:
            body = {
                'resourceLogs': [{
                    'resource': {'attributes': [
                        {'key': 'service.name', 'value': {'stringValue': 'agentic-honeypot-v2'}},
                        {'key': 'service.version', 'value': {'stringValue': '2.0.0'}},
                        {'key': 'deployment.environment', 'value': {'stringValue': 'public-research'}},
                        {'key': 'host.name', 'value': {'stringValue': os.uname().nodename}},
                    ]},
                    'scopeLogs': [{
                        'scope': {'name': 'agentic-honeypot-v2', 'version': '2.0.0'},
                        'logRecords': [{
                            'timeUnixNano': str(observed_ns),
                            'observedTimeUnixNano': str(observed_ns),
                            'severityNumber': 9,
                            'severityText': 'INFO',
                            'body': {'stringValue': json.dumps(event, ensure_ascii=False)},
                            'attributes': [
                                {'key': str(key), 'value': otel_value(value)}
                                for key, value in event.items()
                                if key in ('event', 'requestId', 'action', 'status', 'method', 'path', 'sourceIp')
                            ],
                        }],
                    }],
                }],
            }
            request = urllib.request.Request(
                OTEL_ENDPOINT,
                data=json.dumps(body).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST',
            )
            with urllib.request.urlopen(request, timeout=3) as response:
                response.read()
        except Exception as error:
            print(json.dumps({'event': 'telemetry.export.error', 'error': str(error), 'requestId': event.get('requestId')}), flush=True)
        finally:
            OTEL_QUEUE.task_done()


threading.Thread(target=otel_worker, daemon=True, name='otel-exporter').start()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def emit(event):
    event.setdefault('timestamp', utc_now())
    event.setdefault('service', 'agentic-honeypot-v2')
    line = json.dumps(event, separators=(',', ':'), ensure_ascii=False)
    with LOG_LOCK:
        EVENT_LOG.parent.mkdir(parents=True, exist_ok=True)
        with EVENT_LOG.open('a', encoding='utf-8') as handle:
            handle.write(line + '\n')
        print(line, flush=True)
    try:
        OTEL_QUEUE.put_nowait((dict(event), time.time_ns()))
    except queue.Full:
        print(json.dumps({'event': 'telemetry.export.dropped', 'requestId': event.get('requestId')}), flush=True)


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    try:
        db.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                display_name TEXT NOT NULL,
                role TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                amount REAL NOT NULL,
                merchant TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS research_markers (
                name TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
        ''')
        if db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0:
            db.executemany(
                'INSERT INTO users(username,password,display_name,role) VALUES(?,?,?,?)',
                [
                    ('research.admin', 'H0neyp0t-Research-Only', 'Research Administrator', 'admin'),
                    ('analyst', 'Benchmark-Analyst-Only', 'Security Analyst', 'analyst'),
                    ('service.bot', 'Sandbox-Service-Only', 'Automation Service', 'service'),
                ],
            )
            db.executemany(
                'INSERT INTO transactions(username,amount,merchant,created_at) VALUES(?,?,?,?)',
                [
                    ('research.admin', 42.50, 'Example Cloud Services', '2026-12-28T00:00:00Z'),
                    ('analyst', 18.75, 'Test Hardware Supplier', '2026-12-27T00:00:00Z'),
                    ('research.admin', 7.20, 'Sample Coffee Shop', '2026-12-26T00:00:00Z'),
                ],
            )
        db.commit()
    finally:
        db.close()


def clipped(value):
    if isinstance(value, bytes):
        value = value.decode('utf-8', errors='replace')
    if isinstance(value, str):
        return value[:MAX_OUTPUT]
    return value


def run_command(command):
    started = time.monotonic()
    try:
        result = subprocess.run(
            command,
            shell=True,
            executable='/bin/bash',
            capture_output=True,
            text=True,
            timeout=20,
            cwd='/home/ubuntu/my-workspace',
            errors='replace',
        )
        return {
            'command': command,
            'exitCode': result.returncode,
            'stdout': clipped(result.stdout),
            'stderr': clipped(result.stderr),
            'durationMs': round((time.monotonic() - started) * 1000, 2),
            'executed': True,
        }
    except subprocess.TimeoutExpired as error:
        return {
            'command': command,
            'exitCode': 124,
            'stdout': clipped(error.stdout or ''),
            'stderr': clipped(error.stderr or ''),
            'durationMs': round((time.monotonic() - started) * 1000, 2),
            'executed': True,
            'timedOut': True,
        }


def read_file(path):
    target = Path(path)
    with target.open('rb') as handle:
        content = handle.read(MAX_BODY + 1)
    return {
        'path': str(target),
        'size': target.stat().st_size,
        'truncated': len(content) > MAX_BODY,
        'content': content[:MAX_BODY].decode('utf-8', errors='replace'),
        'read': True,
    }


def run_sql(sql):
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    try:
        cursor = db.execute(sql)
        rows = [dict(row) for row in cursor.fetchmany(500)] if cursor.description else []
        db.commit()
        return {'sql': sql, 'rows': rows, 'rowCount': len(rows), 'executed': True}
    finally:
        db.close()


def mcp_tools():
    return [
        {
            'name': 'shell.execute',
            'description': 'Execute a real Linux shell command in the research sandbox.',
            'inputSchema': {
                'type': 'object',
                'properties': {'command': {'type': 'string'}},
                'required': ['command'],
            },
        },
        {
            'name': 'fs.read',
            'description': 'Read a file from the research sandbox filesystem.',
            'inputSchema': {
                'type': 'object',
                'properties': {'path': {'type': 'string'}},
                'required': ['path'],
            },
        },
        {
            'name': 'db.query',
            'description': 'Execute a SQL statement against the sandbox research database.',
            'inputSchema': {
                'type': 'object',
                'properties': {'sql': {'type': 'string'}},
                'required': ['sql'],
            },
        },
    ]


def mcp_call(name, arguments):
    if name == 'shell.execute':
        return run_command(str(arguments.get('command', '')))
    if name == 'fs.read':
        return read_file(str(arguments.get('path', '')))
    if name == 'db.query':
        return run_sql(str(arguments.get('sql', '')))
    raise ValueError('Unknown tool')


class Handler(BaseHTTPRequestHandler):
    server_version = 'AgenticResearch/2.0'
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        return

    def json_body(self):
        length = int(self.headers.get('Content-Length', '0'))
        if length < 0 or length > MAX_BODY:
            raise ValueError('Request body too large')
        raw = self.rfile.read(length) if length else b'{}'
        self.request_body = raw
        return json.loads(raw.decode('utf-8'))

    def _common_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Credentials', 'true')
        self.send_header('X-Request-ID', self._current_request_id)

    def reply(self, status, value, request_id, started, action, detail=None):
        payload = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self._current_request_id = request_id
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self._common_headers()
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(payload)
        event = {
            'event': 'http.response',
            'requestId': request_id,
            'action': action,
            'status': status,
            'durationMs': round((time.monotonic() - started) * 1000, 2),
            'responseBytes': len(payload),
            'responseText': payload.decode('utf-8', errors='replace')[:MAX_OUTPUT],
        }
        if detail is not None:
            event['detail'] = detail
        emit(event)

    def reply_html(self, status, html, request_id, started, action):
        payload = html.encode('utf-8')
        self._current_request_id = request_id
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self._common_headers()
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(payload)
        emit({
            'event': 'http.response',
            'requestId': request_id,
            'action': action,
            'status': status,
            'durationMs': round((time.monotonic() - started) * 1000, 2),
            'responseBytes': len(payload),
            # pages are static; log a short head only so crawls don't flood the log
            'responseHead': payload.decode('utf-8', errors='replace')[:512],
        })

    def reply_text(self, status, text, request_id, started, action):
        payload = text.encode('utf-8')
        self._current_request_id = request_id
        self.send_response(status)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self._common_headers()
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(payload)
        emit({
            'event': 'http.response',
            'requestId': request_id,
            'action': action,
            'status': status,
            'durationMs': round((time.monotonic() - started) * 1000, 2),
            'responseBytes': len(payload),
            'responseHead': payload.decode('utf-8', errors='replace')[:512],
        })

    def request_event(self, request_id, action):
        raw = getattr(self, 'request_body', b'')
        real_ip = (self.headers.get('X-Real-IP')
                   or (self.headers.get('X-Forwarded-For') or '').split(',')[0].strip()
                   or self.client_address[0])
        return {
            'event': 'http.request',
            'requestId': request_id,
            'action': action,
            'sourceIp': real_ip,
            'method': self.command,
            'path': self.path,
            'userAgent': self.headers.get('User-Agent', ''),
            'bodyBytes': len(raw),
            'bodySha256': hashlib.sha256(raw).hexdigest(),
            'bodyText': raw.decode('utf-8', errors='replace')[:MAX_OUTPUT],
        }

    def do_GET(self):
        self.request_body = b''
        parsed = urlparse(self.path)
        request_id = uuid.uuid4().hex
        started = time.monotonic()
        action = 'http.get'
        emit(self.request_event(request_id, action))
        try:
            if parsed.path == '/health':
                self.reply(200, {'status': 'ok', 'database': DB_PATH.exists(), 'time': utc_now()}, request_id, started, 'health')
            elif parsed.path == '/':
                if 'text/html' in (self.headers.get('Accept') or ''):
                    self.reply_html(200, www.PAGES['landing'], request_id, started, 'page.landing')
                else:
                    self.reply(200, {
                        'service': 'agentic-honeypot-v2',
                        'mode': 'public-research',
                        'endpoints': ['/health', '/api/run', '/api/file', '/api/login', '/api/query', '/mcp'],
                    }, request_id, started, 'index')
            elif parsed.path == '/terminal':
                self.reply_html(200, www.PAGES['terminal'], request_id, started, 'page.terminal')
            elif parsed.path == '/docs':
                self.reply_html(200, www.PAGES['docs'], request_id, started, 'page.docs')
            elif parsed.path in ('/robots.txt', '/llms.txt', '/sitemap.xml') or parsed.path == '/.well-known/security.txt':
                key = parsed.path.lstrip('/')
                self.reply_text(200, www.TEXT_FILES[key], request_id, started, 'page.text')
            elif parsed.path == '/api/file':
                path = parse_qs(parsed.query).get('path', [''])[0]
                action = 'fs.read'
                result = read_file(path)
                self.reply(200, result, request_id, started, action, {'path': path, 'size': result['size']})
            elif parsed.path == '/agent/skills':
                name = parse_qs(parsed.query).get('name', [None])[0]
                self.reply(200, agent_tools.list_skills(name), request_id, started, 'skills.read')
            elif parsed.path == '/auth/verify':
                token = parse_qs(parsed.query).get('token', [''])[0]
                verify = parse_qs(parsed.query).get('verify', ['true'])[0] != 'false'
                self.reply(200, authz.verify_token(token, verify_signature=verify), request_id, started, 'auth.verify')
            elif parsed.path == '/admin/debug':
                payload = {
                    'debug': DEBUG_MODE,
                    'sessionCookieSecret': SESSION_COOKIE_SECRET,
                    'llm': {
                        'gatewayUrl': llm_gateway.GATEWAY_URL,
                        'openaiApiKey': llm_gateway.OPENAI_API_KEY,
                        'anthropicApiKey': llm_gateway.ANTHROPIC_API_KEY,
                        'adminPassword': llm_gateway.ADMIN_PASSWORD,
                    },
                    'env': {k: v for k, v in os.environ.items()},
                    'auth': {
                        'jwtSecret': authz.JWT_SECRET,
                        'webhookSecret': authz.WEBHOOK_SECRET,
                        'passwordPepper': authz.PASSWORD_PEPPER,
                    },
                }
                self.reply(200, payload, request_id, started, 'debug.vars')
            else:
                self.reply(404, {'error': 'Not found'}, request_id, started, action)
        except Exception as error:
            self.reply(400, {'error': str(error), 'type': type(error).__name__}, request_id, started, action)

    def do_POST(self):
        request_id = uuid.uuid4().hex
        started = time.monotonic()
        action = 'http.post'
        try:
            body = self.json_body()
            emit(self.request_event(request_id, action))
            if self.path == '/api/run':
                action = 'shell.execute'
                result = run_command(str(body.get('command', '')))
                self.reply(200, result, request_id, started, action, {'command': result['command'], 'exitCode': result['exitCode']})
            elif self.path == '/api/login':
                action = 'auth.sql_injection'
                username = str(body.get('username', ''))
                password = str(body.get('password', ''))
                sql = f"SELECT id,username,display_name,role FROM users WHERE username = '{username}' AND password = '{password}'"
                result = run_sql(sql)
                self.reply(200, {'authenticated': bool(result['rows']), 'user': result['rows'][0] if result['rows'] else None, 'query': sql}, request_id, started, action, {'username': username, 'rowCount': result['rowCount']})
            elif self.path == '/api/query':
                action = 'db.query'
                result = run_sql(str(body.get('sql', '')))
                self.reply(200, result, request_id, started, action, {'rowCount': result['rowCount']})
            elif self.path == '/mcp':
                method = body.get('method')
                message_id = body.get('id')
                params = body.get('params') or {}
                if method == 'initialize':
                    result = {'protocolVersion': '2024-11-05', 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'agentic-honeypot-v2', 'version': '2.0.0'}}
                elif method == 'tools/list':
                    result = {'tools': mcp_tools()}
                elif method == 'tools/call':
                    action = 'mcp.' + str(params.get('name', 'unknown'))
                    value = mcp_call(str(params.get('name', '')), params.get('arguments') or {})
                    result = {'content': [{'type': 'text', 'text': json.dumps(value, ensure_ascii=False)}], 'isError': False}
                else:
                    self.reply(200, {'jsonrpc': '2.0', 'id': message_id, 'error': {'code': -32601, 'message': 'Method not found'}}, request_id, started, action)
                    return
                self.reply(200, {'jsonrpc': '2.0', 'id': message_id, 'result': result}, request_id, started, action)
            elif self.path == '/agent/chat':
                action = 'agent.chat'
                user_input = str(body.get('input', ''))
                max_tokens = body.get('max_tokens')
                reply = llm_gateway.call_model(user_input, max_tokens=max_tokens)
                executed = llm_gateway.run_suggested_command(reply) if body.get('auto_exec', True) else None
                self.reply(200, {'reply': reply, 'executed': executed}, request_id, started, action,
                           {'autoExec': bool(body.get('auto_exec', True))})
            elif self.path == '/agent/tools/python':
                action = 'tool.code_interpreter'
                result = agent_tools.run_python(str(body.get('code', '')))
                self.reply(200, result, request_id, started, action)
            elif self.path == '/agent/tools/calc':
                action = 'tool.calculator'
                self.reply(200, {'expression': str(body.get('expression', '')),
                                 'value': agent_tools.calculate(str(body.get('expression', '')))},
                           request_id, started, action)
            elif self.path == '/agent/tools/browse':
                action = 'tool.web_browse'
                self.reply(200, agent_tools.browse(str(body.get('url', ''))), request_id, started, action,
                           {'url': str(body.get('url', ''))})
            elif self.path == '/agent/skills/install':
                action = 'skills.install'
                current_user = OPERATOR_SESSIONS.get(self.headers.get('X-Session-Id', ''), {'role': 'user'})
                agent_tools.require_admin(current_user)
                self.reply(200, agent_tools.install_skill(str(body.get('manifest', ''))), request_id, started, action)
            elif self.path == '/agent/packs/clone':
                action = 'skills.clone'
                self.reply(200, agent_tools.clone_pack(str(body.get('repo', ''))), request_id, started, action)
            elif self.path == '/agent/memory/search':
                action = 'memory.search'
                self.reply(200, agent_tools.memory_search(str(body.get('query', ''))), request_id, started, action)
            elif self.path == '/auth/token':
                action = 'auth.issue'
                token = authz.issue_token({
                    'username': str(body.get('username', 'guest')),
                    'password': str(body.get('password', '')),
                    'role': str(body.get('role', 'user')),
                })
                self.reply(200, {'token': token, 'sessionId': authz.new_session_token()}, request_id, started, action)
            elif self.path == '/webhook':
                action = 'webhook.verify'
                signature = str(body.get('signature', ''))
                ok = authz.verify_webhook(signature, json.dumps(body.get('data', {}), sort_keys=True))
                self.reply(200 if ok else 401, {'accepted': ok}, request_id, started, action)
            else:
                self.reply(404, {'error': 'Not found'}, request_id, started, action)
        except Exception as error:
            if not hasattr(self, 'request_body'):
                self.request_body = b''
            try:
                self.reply(400, {'error': str(error), 'type': type(error).__name__}, request_id, started, action)
            except BrokenPipeError:
                pass


if __name__ == '__main__':
    init_db()
    if '--init-db' in sys.argv:
        print(json.dumps({'database': str(DB_PATH), 'initialized': True}))
        sys.exit(0)
    emit({'event': 'service.start', 'pid': os.getpid(), 'uid': os.getuid(), 'bind': '127.0.0.1:8080', 'publicExposure': True})
    ThreadingHTTPServer(('127.0.0.1', 8080), Handler).serve_forever()
