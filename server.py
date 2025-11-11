import http.server
import socketserver
import urllib.parse
import os

PORT = 8080

class MyHttpRequestHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        filepath = self.path[1:] if self.path.startswith('/') else self.path
        if filepath == '':
            filepath = 'index.html'

        try:
            _, file_extension = os.path.splitext(filepath)

            content_type_map = {
                '.css': 'text/css',
                '.html': 'text/html',
            }
            mimetype = content_type_map.get(file_extension, 'application/octet-stream')

            with open(filepath, 'rb') as f:
                content = f.read()

            self.send_response(200)
            self.send_header('Content-type', mimetype)
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404, f'File Not Found: {filepath}')
        except Exception as e:
            self.send_error(500, f'Server Error: {e}')

    def do_POST(self):
        if self.path == '/submit':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                form_data = urllib.parse.parse_qs(post_data.decode('utf-8'))

                name = form_data.get("name", [""])[0]
                email = form_data.get("email", [""])[0]
                message = form_data.get("message", [""])[0]

                print(f"Menerima data: Nama={name}, Email={email}, Pesan={message}")

                with open("kontak.txt", "a", encoding="utf-8") as f:
                    f.write(f"Nama: {name}, Email: {email}, Pesan: {message}\n")

                self.send_response(200)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.end_headers()
                response = '{"success": true}'
                self.wfile.write(response.encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.end_headers()
                response = f'{{"success": false, "error": "{str(e)}"}}'
                self.wfile.write(response.encode('utf-8'))
        else:
            self.send_error(404, f'File Not Found: {self.path}')

Handler = MyHttpRequestHandler

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Server berjalan di http://localhost:{PORT}")
    httpd.serve_forever()
