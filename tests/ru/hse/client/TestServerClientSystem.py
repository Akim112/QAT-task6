import os
import shutil
import time
import socket
import pytest
import requests
from subprocess import PIPE, Popen, TimeoutExpired
from pathlib import Path
from uuid import uuid4

from ru.hse.client.Client import Client


def _wait_server(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            response = requests.get(
                f"http://{host}:{port}/", timeout=0.5
            )
            if response.status_code == 200:
                return
        except requests.RequestException:
            time.sleep(0.1)
    raise RuntimeError(
        f"Server API did not become ready on {host}:{port} "
        f"within {timeout_s}s"
    )


def _free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        configured_url = os.getenv("SERVER_URL")
        if configured_url:
            type(self).server_url = configured_url
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"
        java_executable = shutil.which("java")
        if java_executable is None:
            raise RuntimeError("Java must be installed to run system tests")
        port = _free_port()

        process = Popen(
            [java_executable, "-jar", jar_path.name, str(port)],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )


        _wait_server("127.0.0.1", port, timeout_s=12)
        type(self).server_url = f"http://127.0.0.1:{port}"

        yield "local-server"

        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except TimeoutExpired:
                process.kill()
                process.wait()

    def setup_method(self):
        self.client = Client(self.server_url, None)

    def test_client_register_success(self):
        #arrange
        login = f"loginRegisterCorrect_{uuid4().hex[:8]}"

        #act
        account = self.client.register(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        #arrange
        login = f"loginCorrectForRelogin_{uuid4().hex[:8]}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        #act
        account = self.client.login(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
