import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

log = logging.getLogger("shared_wallet")


def register_middleware(app: FastAPI) -> None:
    """ adds the request-id and timing middleware (fastapi doc 11) """

    @app.middleware("http")
    async def request_id_and_timing(request: Request, call_next):
        """ gives every request an id, times it, and turns a crash into a clean 500 """
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            # without this, a crash skips the lines below and the 500 has no request id (fastapi doc 11)
            log.exception("request %s crashed: %s %s", request_id, request.method, request.url.path)
            response = JSONResponse({"error": "server_error", "detail": "Something went wrong"}, status_code=500)
        took_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{took_ms:.1f}ms"
        log.info("%s %s %s -> %s in %.1fms", request_id, request.method, request.url.path, response.status_code, took_ms)
        return response
