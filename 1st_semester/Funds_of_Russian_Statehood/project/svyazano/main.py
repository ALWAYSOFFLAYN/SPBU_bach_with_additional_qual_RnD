"""Запуск СВЯЗАНО. Нужен только Python 3.9+ со стандартной библиотекой."""
import argparse
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
import threading
from urllib.parse import parse_qs, urlsplit
import webbrowser

from game import Game
from views import document, render


ASSET_TYPES = {
    "game.css": "text/css;charset=utf-8",
    "game.js": "text/javascript;charset=utf-8",
    "table.png": "image/png",
    "guide.png": "image/png",
    "Inter_400Regular.ttf": "font/ttf",
    "Inter_700Bold.ttf": "font/ttf",
    "OFL.txt": "text/plain;charset=utf-8",
}
# В однофайловом варианте ниже вместо пустого словаря записаны локальные ресурсы.
EMBEDDED = {}


def asset(name):
    if name not in ASSET_TYPES:
        raise FileNotFoundError(name)
    if EMBEDDED:
        return base64.b64decode(EMBEDDED[name])
    return (Path(__file__).resolve().parent / "assets" / name).read_bytes()


def offline_report(game, demo=False):
    css = asset("game.css").decode("utf-8").split("/* CORE */")[-1]
    return document(game, css, demo)


class BoardServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=0):
        self.game = Game()
        self.ticket = secrets.token_hex(24)
        self.lock = threading.RLock()
        super().__init__(("127.0.0.1", port), Handler)
        self.domain = "127.0.0.1:" + str(self.server_port)
        self.url = "http://" + self.domain


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def valid_host(self):
        return self.headers.get("Host") == self.server.domain

    def reply(self, body, mime="text/html;charset=utf-8", code=200, filename=None, static=False):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "frame-ancestors 'none'; form-action 'self'; base-uri 'none'; object-src 'none'")
        self.send_header("Cache-Control", "private, max-age=3600" if static else "no-store")
        self.send_header("Content-Length", str(len(body)))
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def redirect(self):
        self.send_response(303)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Location", "/")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        if not self.valid_host():
            return self.send_error(403)
        path = urlsplit(self.path).path
        if path.startswith("/assets/"):
            name = path[len("/assets/"):]
            if name in ASSET_TYPES:
                return self.reply(asset(name), ASSET_TYPES[name], static=True)
        if path == "/favicon.ico":
            return self.reply(b"", code=204)
        if path == "/example":
            return self.reply(offline_report(Game.example(), True))
        with self.server.lock:
            g = self.server.game
            if path == "/":
                return self.reply(render(g, self.server.ticket))
            if path == "/save" and g.phase not in ("home", "setup"):
                return self.reply(g.save(), "application/json;charset=utf-8",
                                  filename=f"Svyazano2-{g.seed}-r{len(g.played)}.json")
            if path == "/report":
                if g.phase != "final":
                    return self.redirect()
                return self.reply(offline_report(g), filename=f"Svyazano2-{g.seed}.html")
        self.send_error(404)

    def do_POST(self):
        if (not self.valid_host() or self.path != "/play" or
                self.headers.get("Origin") not in (None, "null", self.server.url)):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size < 8192:
                return self.send_error(400)
            params = parse_qs(self.rfile.read(size).decode("utf-8"), keep_blank_values=True,
                              max_num_fields=32)
            data = {k: v[0] for k, v in params.items()}
        except (ValueError, UnicodeError):
            return self.send_error(400)
        with self.server.lock:
            # Одноразовый ключ защищает от двойного нажатия и повторной отправки старой формы.
            if data.get("ticket") != self.server.ticket:
                return self.redirect()
            if data.get("cmd") == "stop" and self.server.game.phase == "home":
                self.reply('<!doctype html><html lang="ru"><meta charset="utf-8"><title>СВЯЗАНО</title>'
                           '<h1>Игра закрыта</h1><p>Теперь можно закрыть вкладку.</p></html>')
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
            try:
                self.server.game.advance(data)
            except (KeyError, ValueError) as err:
                message = str(err) if isinstance(err, ValueError) else "Заполните все поля."
                return self.reply(render(self.server.game, self.server.ticket, message), code=400)
            self.server.ticket = secrets.token_hex(24)
        self.redirect()


def main():
    parser = argparse.ArgumentParser(description="СВЯЗАНО · локальная игра для троих")
    parser.add_argument("--no-browser", action="store_true", help="не открывать браузер автоматически")
    parser.add_argument("--port", type=int, default=0, help="локальный порт, по умолчанию свободный")
    parser.add_argument("--example", type=Path, help="сохранить пример партии как HTML и завершить")
    options = parser.parse_args()
    if options.example:
        options.example.write_text(offline_report(Game.example(), True), encoding="utf-8")
        return
    try:
        server = BoardServer(options.port)
    except (OSError, OverflowError) as err:
        parser.error(f"Не удалось открыть локальный порт. Попробуйте без --port. {err}")
    with server:
        print("SVYAZANO 2.0   " + server.url + "/", flush=True)
        print("Keep this window open while playing. Press Ctrl+C to stop.", flush=True)
        if not options.no_browser:
            threading.Timer(0.3, webbrowser.open, args=(server.url + "/",)).start()
        try:
            server.serve_forever(poll_interval=0.25)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

