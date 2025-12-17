"""
Transfer/Blend/Fuse Router
Endpoints for style operations.
"""

import os
import json
from fastapi import APIRouter, HTTPException
from api.schemas import TransferRequest, BlendRequest, FuseRequest, AdaptRequest, TransferResponse
from core.style_transfer import StyleTransferEngine
from core.generator import StyleGenerator
from core.multi_blender import MultiBlender
from core.audience_adapter import AudienceAdapter
from core.style_profile import StyleProfile

router = APIRouter()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIBRARY_AUTHORS = os.path.join(PROJECT_ROOT, "library", "authors")
STORAGE_DIR = os.path.join(PROJECT_ROOT, "storage")


def load_profile(name: str) -> StyleProfile:
    """Load profile from storage or library."""
    for ext in [".v2.json", ".json"]:
        path = os.path.join(STORAGE_DIR, f"{name}{ext}")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return StyleProfile(**json.load(f))
    
    path = os.path.join(LIBRARY_AUTHORS, f"{name}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return StyleProfile(**json.load(f))
    
    raise HTTPException(status_code=404, detail=f"Profile '{name}' not found")


@router.post("/transfer", response_model=TransferResponse)
async def transfer_style(request: TransferRequest):
    """Transfer text to a different style."""
    profile = load_profile(request.to_style)
    engine = StyleTransferEngine()
    result = engine.transfer(request.text, profile)
    return TransferResponse(original_length=len(request.text), result=result)


@router.post("/blend")
async def blend_styles(request: BlendRequest):
    """Blend two styles and generate text."""
    profile_a = load_profile(request.style_a)
    profile_b = load_profile(request.style_b)
    
    instructions = request.instructions or f"Blend {request.style_a} with {request.style_b}"
    
    generator = StyleGenerator()
    result = generator.generate_blended(profile_a, profile_b, instructions, request.topic)
    
    return {
        "result": result,
        "styles_used": [request.style_a, request.style_b]
    }


@router.post("/fuse")
async def fuse_styles(request: FuseRequest):
    """Fuse 3+ styles with weights."""
    style_weights = [(s["name"], s["weight"]) for s in request.styles]
    result = MultiBlender.load_and_fuse(style_weights, request.topic)
    
    return {
        "result": result,
        "styles_used": [s["name"] for s in request.styles]
    }


@router.post("/adapt")
async def adapt_for_audience(request: AdaptRequest):
    """Adapt text for a specific audience."""
    adapter = AudienceAdapter()
    
    try:
        result = adapter.adapt(request.text, request.audience)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    return {
        "result": result,
        "audience": request.audience,
        "available_audiences": adapter.list_audiences()
    }
