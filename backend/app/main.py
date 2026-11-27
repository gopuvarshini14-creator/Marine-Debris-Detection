from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.api import auth, upload, detect, analytics, gps, reports, chat, admin

app = FastAPI(
    title="MarineGuard AI API",
    description="Intelligent marine debris monitoring: detection, tracking, severity scoring, "
                 "GPS mapping, report generation, and an AI environmental assistant.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.ENV}


app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(detect.router)
app.include_router(analytics.router)
app.include_router(gps.router)
app.include_router(reports.router)
app.include_router(chat.router)
app.include_router(admin.router)
