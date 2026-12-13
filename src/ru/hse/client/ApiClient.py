import subprocess
import shutil
from typing import Any

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    REQUEST_TIMEOUT = 10.0

    def __init__(self, url: str) -> None:
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, payload: dict[str, Any]) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{path}",
                json=payload,
                timeout=self.REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as error:
            return OperationResponse(
                OperationResponse.CONNECTION_ERROR, str(error)
            )
        except requests.RequestException as error:
            return OperationResponse(
                OperationResponse.UNDEFINED_ERROR, str(error)
            )
        except Exception as error:
            return OperationResponse(
                OperationResponse.UNDEFINED_ERROR, str(error)
            )

    def withdraw(
        self, login: str, session: int, balance: float
    ) -> OperationResponse:
        return self._post(
            "/account/withdraw",
            {
                "login": login,
                "session": session,
                "amount": balance,
            },
        )

    def deposit(
        self, login: str, session: int, balance: float
    ) -> OperationResponse:
        return self._post(
            "/account/deposit",
            {
                "login": login,
                "session": session,
                "amount": balance,
            },
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post(
            "/account/balance", {"login": login, "session": session}
        )

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def ping(self, host: str, retry_count: int) -> bool:
        ping_executable = shutil.which("ping")
        if ping_executable is None:
            return False
        for _ in range(max(1, retry_count)):
            try:
                result = subprocess.run(
                    [ping_executable, "-c", "1", host],
                    capture_output=True,
                    check=False,
                    timeout=self.REQUEST_TIMEOUT,
                )
            except (OSError, subprocess.TimeoutExpired):
                continue
            if result.returncode == 0:
                return True
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout",
            {
                "login": login,
                "session": active_session,
            },
        )
