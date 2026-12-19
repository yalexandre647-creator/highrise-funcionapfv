import os
import sys
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime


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


# Teste temporário do Instagram
if os.getenv("INSTAGRAM_TEST") == "1":
    log("Starting Instagram connection test...")

    subprocess.Popen(
        [sys.executable, "-u", "src/instagram_monitor.py"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )


class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.check_health()

    def do_HEAD(self):
        self.check_health()

    def check_health(self):
        exit_code = bot_process.poll()

        if self.path == "/health" and exit_code is None:
            self.send_response(200)
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(b"Bot process is running")

        else:
            self.send_response(500)
            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(b"Bot process is not running")

            if exit_code is not None:
                log(f"Bot process terminated. Exit code: {exit_code}")

    def log_message(self, format, *args):
        log(format % args)


port = int(os.environ.get("PORT", 10000))

server = HTTPServer(("0.0.0.0", port), HealthHandler)

log(f"Health server started on port {port}")

try:
    server.serve_forever()

except KeyboardInterrupt:
    log("Health server interrupted.")

finally:
    log("Stopping bot process...")

    if bot_process.poll() is None:
        bot_process.terminate()
        bot_process.wait(timeout=10)

    log("Web server stopped.")
