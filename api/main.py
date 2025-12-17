"""
ContextScribe FastAPI Application
REST API for Style-Aware AI Writing Assistant.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import profiles, generate, transfer, analysis

app = FastAPI(
    title="ContextScribe API",
    description="Style-Aware AI Writing Assistant - REST API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(profiles.router, prefix="/profiles", tags=["Profiles"])
app.include_router(generate.router, prefix="/generate", tags=["Generation"])
app.include_router(transfer.router, prefix="", tags=["Style Operations"])
app.include_router(analysis.router, prefix="/analyze", tags=["Analysis"])


@app.get("/")
async def root():
    return {
        "name": "ContextScribe API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "profiles": "/profiles",
            "generate": "/generate",
            "transfer": "/transfer",
            "blend": "/blend",
            "fuse": "/fuse",
            "analyze": "/analyze"
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
