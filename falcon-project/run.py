from wsgiref import simple_server
from app import app
# Python Version: 3.13.6
if __name__ == "__main__":
    with simple_server.make_server("0.0.0.0", 8000, app) as httpd:
        print("Serving on http://0.0.0.0:8000")
        httpd.serve_forever()