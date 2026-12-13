from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str) -> None:
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def _run_operation(
        self, operation: str, amount: float = 0.0
    ) -> OperationResponse:
        if self.storage is None:
            return OperationResponse(OperationResponse.CONNECTION_ERROR)
        if self.active_session is None:
            return OperationResponse(OperationResponse.NOT_LOGGED)
        response = self._request(operation, amount)
        return self._normalize_response(response, operation == "withdraw")

    def _request(self, operation: str, amount: float) -> OperationResponse:
        if self.storage is None or self.active_session is None:
            raise RuntimeError(
                "Account storage and session must be initialized"
            )
        if operation == "withdraw":
            return self.storage.withdraw(
                self.login, self.active_session, amount
            )
        if operation == "deposit":
            return self.storage.deposit(
                self.login, self.active_session, amount
            )
        return self.storage.get_balance(self.login, self.active_session)

    @staticmethod
    def _normalize_response(
        response: OperationResponse, allows_no_money: bool
    ) -> OperationResponse:
        direct_codes = {
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.NOT_LOGGED,
            OperationResponse.INCORRECT_SESSION,
        }
        if response.code in direct_codes:
            return OperationResponse(response.code)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        amount_codes = {OperationResponse.SUCCEED}
        if allows_no_money:
            amount_codes.add(OperationResponse.NO_MONEY)
        if response.code in amount_codes and isinstance(response.body, float):
            return response
        return OperationResponse(
            OperationResponse.INCORRECT_RESPONSE, response
        )

    def withdraw(self, amount: float) -> OperationResponse:
        return self._run_operation("withdraw", amount)

    def deposit(self, amount: float) -> OperationResponse:
        return self._run_operation("deposit", amount)

    def get_balance(self) -> OperationResponse:
        return self._run_operation("balance")

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
