import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .coordinator import Coordinator
from .routes import handle
from .validation import Refusal

WEB = Path(__file__).resolve().parents[1] / 'web'
MIME = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml'}


class Endpoint(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def send(self, status, body, mime='application/json'):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if self.path == '/rill/view':
            return self.send(200, self.server.engine.view())
        path = self.server.assets.get(self.path)
        if not path:
            return self.send(404, {'error': '没有这个页面'})
        self.send(200, path.read_bytes(), MIME[path.suffix])

    def do_POST(self):
        try:
            if not self.path.startswith('/rill/'):
                raise Refusal('没有这个入口', 404)
            if self.headers.get_content_type() != 'application/json':
                raise Refusal('需要 JSON 请求', 415)
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 8192:
                raise Refusal('请求长度超出允许范围', 413)
            data = json.loads(self.rfile.read(size))
            reply = handle(self.server.engine, self.path[6:], data)
            self.send(200, reply)
        except Refusal as exc:
            self.send(exc.status, {'error': str(exc)})
        except (ValueError, RecursionError):
            self.send(400, {'error': '请求格式有误'})

    def log_message(self, fmt, *args):
        if args and str(args[0]).startswith('5'):
            super().log_message(fmt, *args)


class Service(ThreadingHTTPServer):
    request_queue_size = 128

    def __init__(self, address):
        super().__init__(address, Endpoint)
        self.assets = {'/' + p.name: p for p in WEB.iterdir() if p.is_file() and p.suffix in MIME}
        self.assets['/'] = WEB / 'index.html'
        self.engine = Coordinator()

    def server_close(self):
        super().server_close()
        if hasattr(self, 'engine'):
            self.engine.close()
