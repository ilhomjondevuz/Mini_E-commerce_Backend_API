from pathlib import Path
from typing import Dict

from fastapi.responses import FileResponse
from fastapi import FastAPI, Request
from starlette.staticfiles import StaticFiles

from .media.routes import media_router
from .users.routes import auth_router

app = FastAPI(
    title="Mini E-commerce Backend API",
    description="Mini ecommerce App API description",
    version="1.0.0",
    docs_url="/api/docs/swagger",
    redoc_url="/api/docs/redoc",
    openapi_url="/api/docs/openapi.json",
)

app.include_router(auth_router, tags=["authentication"])

app.mount("/media", StaticFiles(directory="media"), name="media")

BASE_DIR = Path(__file__).resolve().parent.parent

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(BASE_DIR / "static/favicon.ico")

@app.get("/")
async def root(request: Request) -> Dict[str, str]:
    host = str(request.base_url).rstrip("/")
    return {
        "message": "Hello, Welcome to Mini ecommerce App!",
        "version": "1.0.0",
        "swagger": host + "/api/docs/swagger",
        "redoc": host + "/api/docs/redoc",
    }