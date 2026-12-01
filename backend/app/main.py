"""FastAPI application entry point."""
import logging,os
from contextlib import asynccontextmanager
from fastapi import FastAPI,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .config import settings
from .database import Base,engine
from .models import entities  # noqa: F401
from .api.v1.router import router

logging.basicConfig(level=os.getenv("LOG_LEVEL","INFO"),format="%(asctime)s %(levelname)s %(name)s %(message)s")
@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("data",exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield

app=FastAPI(title=settings.app_name,version="1.0.0",lifespan=lifespan)
origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=True,allow_methods=["GET","POST","PUT","OPTIONS"],allow_headers=["Content-Type","X-Attempt-Token"])
@app.exception_handler(Exception)
async def global_error_handler(request:Request,exc:Exception):
    logging.getLogger("vivoki.api").exception("Unhandled request error")
    return JSONResponse(status_code=500,content={"error":{"code":"internal_error","message":"An unexpected server error occurred."}})
@app.get("/health")
def health(): return {"status":"ok","service":"vivoki-backend"}
app.include_router(router,prefix=settings.api_prefix)
