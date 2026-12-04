import socket
from fastapi import FastAPI, APIRouter, Depends, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import SERVER_IP
from .database import Base, engine, get_db
from . import models  # noqa: F401  (tables register hone ke liye)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Image Describer")
api = APIRouter(prefix="/api/v1")


def ok(data=None, message="OK"):
    return {"success": True, "data": data, "message": message}


def error_response(code: int, message: str):
    return JSONResponse(
        status_code=code,
        content={"success": False, "error": {"code": code, "message": message}},
    )


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    where = ".".join(str(p) for p in first["loc"] if p != "body")
    return error_response(400, f"Invalid input ({where}): {first['msg']}")


@app.exception_handler(StarletteHTTPException)
async def http_handler(request: Request, exc: StarletteHTTPException):
    return error_response(exc.status_code, str(exc.detail))


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    return error_response(500, "Internal server error")


@api.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return ok({"hostname": socket.gethostname(), "ip": SERVER_IP, "database": db_ok})


@api.get("/whoami")
def whoami(request: Request):
    client_ip = request.client.host
    is_local = client_ip in ("127.0.0.1", "::1", SERVER_IP)
    return ok({
        "client_ip": client_ip,
        "server_ip": SERVER_IP,
        "type": "local" if is_local else "remote",
    })


app.include_router(api)
