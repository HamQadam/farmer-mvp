from http.server import BaseHTTPRequestHandler, HTTPServer
import json

# This marker is a grafting point for the farmer.
# It tells the farmer where to insert new handler logic.
# FARMER_GRAFT_POINT_HANDLERS

class MainHandler(BaseHTTPRequestHandler):
    def _send_response(self, message, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(message).encode('utf-8'))

    def do_GET(self):
        # The router will decide which handler to use based on the path.
        if self.path == '/':
            self._send_response({"message": "Server is alive!"})
        
        # This marker is a grafting point for new routes.
        # Handler for User Endpoint

class UserHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'user_id': 1, 'name': 'Dhuha'}).encode('utf-8'))

# Route for User Endpoint


        if self.path == '/user':
            # We need to find a way to call the new handler.
            # For now, let's just put the logic inline.
            self._send_response({'user_id': 1, 'name': 'Dhuha'})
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
