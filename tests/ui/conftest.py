import socket
import subprocess
from time import sleep

import pytest


@pytest.fixture(scope="session")
def site_url(php, site_dir):
    host = "127.0.0.1"
    with socket.socket() as sock:
        sock.bind((host, 0))
        port = sock.getsockname()[1]

    address = f"{host}:{port}"
    server = subprocess.Popen(
        [
            php,
            "-d",
            "date.timezone=Etc/GMT-7",
            "-d",
            "display_errors=0",
            "-S",
            address,
        ],
        cwd=site_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        for _ in range(50):
            if server.poll() is not None:
                pytest.fail("The PHP test server stopped during startup.")
            try:
                with socket.create_connection((host, port), timeout=0.1):
                    break
            except OSError:
                sleep(0.1)
        else:
            pytest.fail("The PHP test server did not start.")

        yield f"http://{address}/index.php"
    finally:
        if server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=5)
