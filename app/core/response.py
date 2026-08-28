from typing import Any, Optional
from pydantic import BaseModel
import time

class ApiResponse(BaseModel):
    responseCode: int = 200
    responseMessage: str = "Success"
    execTime: Optional[int] = 0
    errors: Optional[Any] = None
    results: Optional[Any] = None

def success_response(
    results: Any = None,
    data: Any = None,
    message: str = "Success",
    code: int = 200,
    exec_time: int = 0
) -> dict:
    payload = results if results is not None else data
    return {
        "responseCode": code,
        "responseMessage": message,
        "execTime": exec_time,
        "errors": None,
        "results": payload,
        "data": payload
    }

def error_response(
    message: str = "Error occurred",
    code: int = 400,
    errors: Any = None,
    exec_time: int = 0
) -> dict:
    return {
        "responseCode": code,
        "responseMessage": message,
        "execTime": exec_time,
        "errors": errors or message,
        "results": None
    }
