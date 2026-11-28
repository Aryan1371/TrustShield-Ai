import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Load environment before any services or database imports
load_dotenv()

from database import init_db
from services.auth_service import get_jwt_secret
from services.storage_service import ensure_upload_dir

from routes.auth import router as auth_router
from routes.message_analysis import router as message_router
from routes.url_analysis import router as url_router
from routes.screenshot_analysis import router as screenshot_router
from routes.news_verification import router as news_router
from routes.history import router as history_router
from routes.pdf_report import router as pdf_router
from routes.chatbot import router as chatbot_router
from routes.quiz import router as quiz_router
from routes.community import router as community_router
from routes.admin import router as admin_router
from routes.alerts import router as alerts_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Initialize DB tables & seed initial scam alerts + quiz questions
    init_db()

    # 2. Validate JWT secret key meets strict security standards
    get_jwt_secret()

    # 3. Ensure upload directory exists
    ensure_upload_dir()

    print("[TrustShield AI] Backend core initialized successfully.")
    yield
    print("[TrustShield AI] Backend shutting down.")


app = FastAPI(
    title="TrustShield AI Backend API",
    description="Full-stack cybersecurity and anti-fraud platform empowering citizens to combat digital threats.",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173")
origins = [origin.strip() for origin in allowed_origins_env.split(",") if origin.strip()]
if not origins:
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under /api namespace
app.include_router(auth_router, prefix="/api")
app.include_router(message_router, prefix="/api")
app.include_router(url_router, prefix="/api")
app.include_router(screenshot_router, prefix="/api")
app.include_router(news_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(pdf_router, prefix="/api")
app.include_router(chatbot_router, prefix="/api")
app.include_router(quiz_router, prefix="/api")
app.include_router(community_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(alerts_router, prefix="/api")


@app.get("/")
def root():
    return {
        "service": "TrustShield AI",
        "status": "operational",
        "documentation": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": os.environ.get("SERVER_START_TIME", "active"),
        "helpline": "1930"
    }

