import os
import sys
import json
import subprocess

from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer
)

from datetime import datetime
from src.code_webhook import handle_code_webhook


def log(message):

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"[{now}] {message}", flush=True)


log("Starting Highrise bot process...")

bot_process = subprocess.Popen(
    [sys.executable, "-u", "main.py"],
    stdout=sys.stdout,
    stderr=sys.stderr
)

log(f"Bot process started. PID: {bot_process.pid}")


class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.check_health()

    def do_HEAD(self):
        self.check_health()

    def do_POST(self):

        if self.path != "/webhook/codes":

            self.send_json(
                404,
                {"status": "not_found"}
            )

            return

        self.connection.settimeout(20)

        try:

            status, response = handle_code_webhook(self)

        except Exception as e:

            log(f"Webhook error: {e}")

            status = 500
            response = {
                "status": "internal_error"
            }

        self.send_json(status, response)

    def send_json(self, status, data):

        body = json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.end_headers()

        self.wfile.write(body)

    def check_health(self):

        exit_code = bot_process.poll()

        if self.path == "/health" and exit_code is None:

            self.send_response(200)
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(
                    b"Bot process is running"
                )

        else:

            self.send_response(500)
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(
                    b"Bot process is not running"
                )

            if exit_code is not None:

                log(
                    f"Bot process terminated. "
                    f"Exit code: {exit_code}"
                )

    def log_message(self, format, *args):

        log(format % args)


port = int(os.environ.get("PORT", 10000))

server = ThreadingHTTPServer(
    ("0.0.0.0", port),
    HealthHandler
)

log(f"Health server started on port {port}")

log("[WEBHOOK] Endpoint /webhook/codes enabled.")

try:

    server.serve_forever()

except KeyboardInterrupt:

    log("Health server interrupted.")

finally:

    log("Stopping bot process...")

    server.server_close()

    if bot_process.poll() is None:

        bot_process.terminate()
        bot_process.wait(timeout=10)

    log("Web server stopped.")
