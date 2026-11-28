"""Serve the site from the repository folder for the tests: python tests/serve.py [port] (default 8771)."""
import http.server, os, sys, functools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
class Server(http.server.ThreadingHTTPServer): request_queue_size = 256
if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8771
    print(f'Serving {ROOT} at http://localhost:{port}/', flush=True)
    Server(('127.0.0.1', port), functools.partial(Quiet, directory=ROOT)).serve_forever()
