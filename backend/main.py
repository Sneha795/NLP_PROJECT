from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routes.admin_routes import router as admin_router
from routes.analysis_routes import router as analysis_router
from routes.auth_routes import router as auth_router
from services.user_service import ensure_admin_seed
from utils.database import close_connection, get_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_database()["users"].create_index("email", unique=True)
    get_database()["analyses"].create_index("user_id")
    ensure_admin_seed()
    yield
    close_connection()


app = FastAPI(
    title="PlacementAI API",
    description="AI Resume Optimizer & ATS Analyzer",
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")
app.include_router(admin_router, prefix="/api")


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "PlacementAI Backend"}
