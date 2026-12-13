import base64
import json
from io import BytesIO
from typing import Any

from javaobj import load


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    ACCOUNT_MANAGER_RESPONSE: "OperationResponse"
    NO_USER_INCORRECT_PASSWORD_RESPONSE: "OperationResponse"
    UNDEFINED_ERROR_RESPONSE: "OperationResponse"
    NOT_LOGGED_RESPONSE: "OperationResponse"
    INCORRECT_SESSION_RESPONSE: "OperationResponse"
    SUCCEED_RESPONSE: "OperationResponse"
    NO_MONEY_RESPONSE: "OperationResponse"
    ENCODING_ERROR_RESPONSE: "OperationResponse"
    ALREADY_INITIATED_RESPONSE: "OperationResponse"
    NULL_ARGUMENT_EXCEPTION: "OperationResponse"
    CONNECTION_ERROR_RESPONSE: "OperationResponse"

    def __init__(self, code: int, body: Any = None) -> None:
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        result = str(self.code)
        if self.body is None:
            return result
        if isinstance(self.body, OperationResponse):
            return result + "|3|" + self.body.to_result_string()
        if isinstance(self.body, str):
            return result + "|1|" + self.body
        return result + "|2|" + self._response_to_string(self.body)

    @classmethod
    def from_string(cls, value: str) -> "OperationResponse":
        try:
            return cls._parse_response(value)
        except (ValueError, IndexError):
            return cls(cls.UNDEFINED_ERROR, value)

    @classmethod
    def _parse_response(cls, value: str) -> "OperationResponse":
        parts = value.split("|", 2)
        code = int(parts[0])
        if len(parts) == 1:
            if code >= 0:
                return cls(code)
            raise ValueError("Response code must be non-negative")
        if len(parts) != 3:
            raise ValueError("Malformed response body")
        mode, body = int(parts[1]), parts[2]
        if mode == 1:
            return cls(code, body)
        if mode == 2:
            return cls(code, cls._response_from_string(body))
        if mode == 3:
            return cls(code, cls.from_string(body))
        raise ValueError("Unknown response body mode")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: (
                "INCORRECT PASSWORD OR NO SUCH USER"
            ),
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        result = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{result}[{self.body}]"
        return result

    @staticmethod
    def _response_to_string(obj: Any) -> str:
        try:
            payload = json.dumps(obj).encode("utf-8")
            return base64.b64encode(payload).decode("utf-8")
        except (TypeError, ValueError) as error:
            raise RuntimeError(f"Serialization error: {error}") from error

    @staticmethod
    def _response_from_string(value: str) -> Any:
        try:
            data = base64.b64decode(value, validate=True)
            try:
                return json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                java_obj = load(BytesIO(data))
                return java_obj.value
        except Exception as error:
            raise RuntimeError(f"Deserialization error: {error}") from error


OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(
    OperationResponse.NOT_LOGGED
)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(
    OperationResponse.SUCCEED
)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(
    OperationResponse.NO_MONEY
)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
