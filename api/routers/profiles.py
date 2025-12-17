"""
Profiles Router
Endpoints for style profile management.
"""

import os
import json
from fastapi import APIRouter, HTTPException
from api.schemas import ExtractRequest, StyleProfileResponse
from core.extractor import StyleExtractor
from core.deep_extractor import DeepExtractor
from core.style_profile import StyleProfile
from core.style_profile_v2 import StyleProfileV2

router = APIRouter()

# Go up 3 levels: profiles.py -> routers -> api -> project_root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIBRARY_AUTHORS = os.path.join(PROJECT_ROOT, "library", "authors")
STORAGE_DIR = os.path.join(PROJECT_ROOT, "storage")


@router.post("/extract", response_model=dict)
async def extract_style(request: ExtractRequest):
    """Extract style profile from text."""
    extractor = StyleExtractor()
    profile = extractor.extract(request.text)
    
    if request.save_as:
        profile.name = request.save_as
        path = profile.save(request.save_as)
        return {"profile": profile.model_dump(), "saved_to": path}
    
    return {"profile": profile.model_dump()}


@router.post("/extract/deep", response_model=dict)
async def extract_style_deep(request: ExtractRequest):
    """Deep extraction with chain-of-thought analysis."""
    extractor = DeepExtractor()
    profile = extractor.extract(request.text)
    
    if request.save_as:
        profile.name = request.save_as
        path = profile.save(request.save_as)
        return {"profile": profile.model_dump(), "saved_to": path}
    
    return {"profile": profile.model_dump()}


@router.get("/")
async def list_profiles():
    """List all available profiles (saved + library)."""
    result = {"saved": [], "library": []}
    
    # User saved profiles
    if os.path.exists(STORAGE_DIR):
        for f in os.listdir(STORAGE_DIR):
            if f.endswith(".json"):
                result["saved"].append(f.replace(".json", "").replace(".v2", ""))
    
    # Library authors
    if os.path.exists(LIBRARY_AUTHORS):
        for f in os.listdir(LIBRARY_AUTHORS):
            if f.endswith(".json"):
                result["library"].append(f.replace(".json", ""))
    
    return result


@router.get("/{name}")
async def get_profile(name: str):
    """Get a specific profile by name."""
    # Try storage first
    for ext in [".v2.json", ".json"]:
        path = os.path.join(STORAGE_DIR, f"{name}{ext}")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    
    # Try library
    path = os.path.join(LIBRARY_AUTHORS, f"{name}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    
    raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")


@router.delete("/{name}")
async def delete_profile(name: str):
    """Delete a saved profile."""
    for ext in [".v2.json", ".json"]:
        path = os.path.join(STORAGE_DIR, f"{name}{ext}")
        if os.path.exists(path):
            os.remove(path)
            return {"deleted": name}
    
    raise HTTPException(status_code=404, detail=f"Profile '{name}' not found in storage")
