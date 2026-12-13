from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    """ parent of every error the services raise; the handler below turns it into json """

    status_code = 400
    code = "error"

    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


class NotAuthenticated(AppError):
    """ no token, a bad token or an expired token """

    status_code = 401
    code = "not_authenticated"


class PermissionDenied(AppError):
    """ you are in the wallet but your role can't do this """

    status_code = 403
    code = "permission_denied"


class NotFound(AppError):
    """ the thing doesn't exist, or you aren't allowed to know it exists """

    status_code = 404
    code = "not_found"


class Conflict(AppError):
    """ the request is fine but clashes with the current state (archived, changed by someone else, balance not zero) """

    status_code = 409
    code = "conflict"


class RuleBroken(AppError):
    """ the values break a business rule, like a split that doesn't add up """

    status_code = 422
    code = "rule_broken"


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """ one json shape for every app error: {"error": code, "detail": message} """
    headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
    return JSONResponse({"error": exc.code, "detail": exc.detail}, status_code=exc.status_code, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    """ called once from main.py """
    app.add_exception_handler(AppError, app_error_handler)
