"""Erros da API em JSON, sempre no mesmo formato (H01).

Qualquer erro sai da API assim:
    {"error": {"code": "...", "message": "...", "details": [...]}}

Nos services lança-se AppError; não é preciso usar a HTTPException do FastAPI.
"""

import logging
import time
import traceback
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.config import settings

logger = logging.getLogger("hawraf.api")

_DEFAULTS = {
    400: ("bad_request", "Pedido inválido."),
    401: ("unauthorized", "Sessão inválida."),
    403: ("forbidden", "Não tem permissão para esta operação."),
    404: ("not_found", "Recurso não encontrado."),
    405: ("method_not_allowed", "Operação não permitida neste endereço."),
    409: ("conflict", "A operação entra em conflito com o estado actual."),
    413: ("file_too_large", "Ficheiro demasiado grande."),
    422: ("validation_error", "Dados inválidos."),
    429: ("too_many_requests", "Demasiados pedidos. Tente mais tarde."),
    500: ("internal_error", "Ocorreu um erro interno."),
}


class AppError(Exception):
    """Erro de negócio. Sem `code` ou `message`, usa os do status."""

    def __init__(
        self, status_code: int, message: str | None = None, code: str | None = None
    ) -> None:
        default_code, default_message = _DEFAULTS.get(status_code, _DEFAULTS[400])
        self.status_code = status_code
        self.code = code or default_code
        self.message = message or default_message
        super().__init__(self.message)


def _body(code: str, message: str, details: list[Any] | None = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details or []}}


async def _app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(_body(exc.code, exc.message), exc.status_code)


async def _http_error(_: Request, exc: HTTPException) -> JSONResponse:
    code, message = _DEFAULTS.get(exc.status_code, ("http_error", str(exc.detail)))
    # Os erros do próprio Starlette trazem o texto em inglês, ex.: "Not Found".
    if exc.detail and exc.detail not in ("Not Found", "Method Not Allowed"):
        message = str(exc.detail)
    return JSONResponse(_body(code, message), exc.status_code, headers=exc.headers)


async def _validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    # Nunca devolver nem registar o "input": pode trazer uma palavra-passe.
    details = []
    for error in exc.errors():
        item = {
            "field": ".".join(str(part) for part in error["loc"]),
            "code": error["type"],
        }
        if error["type"] == "value_error":  # mensagem escrita nos nossos validadores
            item["message"] = error["msg"].removeprefix("Value error, ")
        details.append(item)
    code, message = _DEFAULTS[422]
    return JSONResponse(_body(code, message, details), 422)


class RequestLogMiddleware:
    """Regista cada pedido HTTP e converte excepções inesperadas num 500 em JSON.

    A mensagem da excepção pode ter dados pessoais (ex.: uma linha da base de
    dados), por isso só vai para o log em development. O tipo e a stack vão sempre.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid.uuid4().hex[:12]
        start = time.perf_counter()
        status = 0

        async def send_with_id(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                message["headers"] = [
                    *message.get("headers", []),
                    (b"x-request-id", request_id.encode()),
                ]
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception as exc:
            text = f": {exc}" if settings.app_env == "development" else ""
            logger.error(
                "request_id=%s erro %s%s\n%s",
                request_id,
                type(exc).__name__,
                text,
                "".join(traceback.format_tb(exc.__traceback__)),
            )
            if status:  # a resposta já começou a sair: não dá para enviar mais nada
                raise
            response = JSONResponse(_body(*_DEFAULTS[500]), 500)
            await response(scope, receive, send_with_id)
        finally:
            logger.log(
                logging.WARNING if status >= 400 else logging.INFO,
                "request_id=%s %s %s status=%s ms=%.0f",
                request_id,
                scope["method"],
                scope["path"],
                status,
                (time.perf_counter() - start) * 1000,
            )


def register_error_handling(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(HTTPException, _http_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_middleware(RequestLogMiddleware)
