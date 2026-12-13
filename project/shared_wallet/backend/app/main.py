import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api import auth, balances, budgets, categories, expenses, history, imports, members, recurring, wallets, ws
from app.config import settings
from app.core.errors import register_error_handlers
from app.core.middleware import register_middleware
from app.core.scheduler import scheduler_loop
from app.database import engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """ start-up: launch the scheduled job; shut-down: stop it and close database connections """
    task = None
    if settings.run_scheduler and not settings.testing:
        task = asyncio.create_task(scheduler_loop(settings.scheduler_interval_seconds))
    yield
    if task:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    await engine.dispose()


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """ 422 in the same shape as every other error, with each bad field listed """
    fields = [{"field": ".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]), "message": e["msg"]} for e in exc.errors()]
    first = fields[0] if fields else {"field": "", "message": "Invalid request"}
    return JSONResponse({"error": "validation_error", "detail": f"{first['field']}: {first['message']}", "fields": fields}, status_code=422)


async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    """ a database unique or foreign-key rule caught something the services didn't (a race between two requests) """
    return JSONResponse({"error": "conflict", "detail": "That clashes with data saved a moment ago; reload and try again"}, status_code=409)


def create_app() -> FastAPI:
    """ builds the app: middleware, error handlers and every router """
    app = FastAPI(title="Shared Wallet", version="1.0.0", lifespan=lifespan)
    register_middleware(app)
    # added last, so it is the outermost layer and even error responses get cors headers (fastapi doc 11)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                       allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Request-ID"])
    register_error_handlers(app)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    for module in (auth, wallets, members, categories, expenses, balances, budgets, recurring, imports, history, ws):
        app.include_router(module.router)

    @app.get("/health", tags=["health"])
    async def health():
        """ for a load balancer or a quick check that the server is up """
        return {"status": "ok"}

    return app


app = create_app()
