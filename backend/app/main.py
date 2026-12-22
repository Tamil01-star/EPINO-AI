from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router as v1_router
from app.core.config import configure_local_storage_paths
from app.core.errors import EpinoAppException
from app.core.schemas import ApiEnvelope
from app.database.sqlite import db
from app.model_manager.adapter import model_manager


@asynccontextmanager
async def lifespan(_app: FastAPI):
    configure_local_storage_paths()
    db.init_schema()
    if model_manager.inspect().available_offline:
        try:
            await model_manager.load()
        except Exception:
            # Keep server starting cleanly; Model Manager surfaces exact load status.
            pass
    yield


app = FastAPI(
    title="EPINO AI — UNICON 2.0 Local Backend",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:1420",
        "http://127.0.0.1:1420",
        "tauri://localhost",
        "http://tauri.localhost",
        "https://tauri.localhost",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(EpinoAppException)
async def epino_exception_handler(_request: Request, exc: EpinoAppException) -> JSONResponse:
    envelope = ApiEnvelope(status="error", error=exc.error)
    return JSONResponse(status_code=exc.status_code, content=envelope.model_dump())


app.include_router(v1_router)
