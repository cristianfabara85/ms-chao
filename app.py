import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import urlopen


HOST = "0.0.0.0"
PORT = 8001
TIMEOUT_SECONDS = 3


def get_chao_url():
    chao_url = os.environ.get("CHAO_URL", "").strip()
    parsed_url = urlsplit(chao_url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise RuntimeError("CHAO_URL debe ser una URL HTTP o HTTPS configurada en el entorno")
    return chao_url


class RequestHandler(BaseHTTPRequestHandler):
    def respond(self, status, body):
        response = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health/live":
            self.respond(200, "ok")
            return

        if path == "/chao":
            self.respond(200, "chao")
            return

        if path != "/hola":
            self.respond(404, "No encontrado")
            return

        try:
            with urlopen(get_chao_url(), timeout=TIMEOUT_SECONDS) as response:
                chao_response = response.read().decode("utf-8", errors="replace")
        except HTTPError:
            logging.exception("ms-chao devolvió un error HTTP")
            self.respond(502, "Error al consultar ms-chao")
            return
        except (URLError, TimeoutError):
            logging.exception("No se pudo conectar con ms-chao")
            self.respond(502, "No se pudo conectar con ms-chao")
            return

        self.respond(200, chao_response)


if __name__ == "__main__":
    get_chao_url()
    logging.basicConfig(level=logging.INFO)
    ThreadingHTTPServer((HOST, PORT), RequestHandler).serve_forever()
