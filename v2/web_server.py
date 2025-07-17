# web_server.py
from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class MainHandler(BaseHTTPRequestHandler):
    def _send_response(self, message, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(message).encode('utf-8'))

    def do_GET(self):
        if self.path == '/':
            self._send_response({"message": "Server is alive!"})

        elif self.path == '/users':
            self._send_response({"name": "duha"})
# FARMER_GRAFT_POINT_ROUTES

        else:
            self._send_response({"message": "Endpoint not found"}, 404)


def run(server_class=HTTPServer, handler_class=MainHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting web server on port {port}...")
    httpd.serve_forever()


if __name__ == '__main__':
    run()