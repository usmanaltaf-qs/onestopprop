from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.routers import auth, search, contracts, reminders


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting OneStopProp API...")
    yield
    # Shutdown
    print("Shutting down OneStopProp API...")


app = FastAPI(
    title="OneStopProp API",
    description="UK Property Setup Companion - Find and compare home service deals",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(search.router, prefix="/api/search", tags=["Search"])
app.include_router(contracts.router, prefix="/api/contracts", tags=["Contracts"])
app.include_router(reminders.router, prefix="/api/reminders", tags=["Reminders"])


@app.get("/")
async def root():
    return {
        "name": "OneStopProp API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
