"""
Generation Router
Endpoints for text generation.
"""

import os
import json
from fastapi import APIRouter, HTTPException
from api.schemas import GenerateRequest, ContextualGenerateRequest, GenerateResponse
from core.generator import StyleGenerator
from core.contextual_generator import ContextualGenerator, GenerationContext
from core.refinement_engine import RefinementEngine
from core.style_profile import StyleProfile
from core.style_profile_v2 import StyleProfileV2

router = APIRouter()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIBRARY_AUTHORS = os.path.join(PROJECT_ROOT, "library", "authors")
STORAGE_DIR = os.path.join(PROJECT_ROOT, "storage")


def load_profile(name: str):
    """Load profile from storage or library."""
    # Try storage
    for ext in [".v2.json", ".json"]:
        path = os.path.join(STORAGE_DIR, f"{name}{ext}")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if ".v2" in ext:
                return StyleProfileV2(**data)
            return StyleProfile(**data)
    
    # Try library
    path = os.path.join(LIBRARY_AUTHORS, f"{name}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return StyleProfile(**data)
    
    raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")


@router.post("/", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """Generate text using a style profile."""
    profile = load_profile(request.style)
    generator = StyleGenerator()
    result = generator.generate(profile, request.topic)
    return GenerateResponse(result=result, style_used=request.style)


@router.post("/contextual", response_model=GenerateResponse)
async def generate_contextual(request: ContextualGenerateRequest):
    """Generate with platform/purpose context."""
    profile = load_profile(request.style)
    
    # Convert to V2 if needed
    if not isinstance(profile, StyleProfileV2):
        profile = StyleProfileV2.from_v1(profile)
    
    context = GenerationContext(
        platform=request.platform,
        purpose=request.purpose,
        target_length=request.target_length,
        include_cta=request.include_cta,
        emoji_usage=request.emoji_usage
    )
    
    generator = ContextualGenerator()
    result = generator.generate(profile, request.topic, context)
    return GenerateResponse(result=result, style_used=request.style)


@router.post("/refined", response_model=GenerateResponse)
async def generate_refined(request: GenerateRequest):
    """Generate with multi-pass refinement."""
    profile = load_profile(request.style)
    
    if not isinstance(profile, StyleProfileV2):
        profile = StyleProfileV2.from_v1(profile)
    
    engine = RefinementEngine(max_iterations=2)
    result = engine.generate_refined(profile, request.topic)
    return GenerateResponse(result=result, style_used=request.style)
