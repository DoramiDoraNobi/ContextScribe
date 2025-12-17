"""
Analysis Router
Endpoints for style analysis.
"""

import os
import json
from fastapi import APIRouter, HTTPException
from api.schemas import AnalyzeDNARequest, CoachRequest, AnalyzeConsistencyRequest, DNAResponse, CoachResponse
from core.style_dna import StyleDNAAnalyzer
from core.style_coach import StyleCoach
from core.consistency_checker import ConsistencyChecker
from core.style_profile import StyleProfile

router = APIRouter()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIBRARY_AUTHORS = os.path.join(PROJECT_ROOT, "library", "authors")
LIBRARY_AUDIENCES = os.path.join(PROJECT_ROOT, "library", "audiences")
LIBRARY_GENRES = os.path.join(PROJECT_ROOT, "library", "genres")
STORAGE_DIR = os.path.join(PROJECT_ROOT, "storage")


def load_profile(name: str) -> StyleProfile:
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


@router.post("/dna", response_model=DNAResponse)
async def analyze_dna(request: AnalyzeDNARequest):
    """Get style DNA fingerprint."""
    analyzer = StyleDNAAnalyzer()
    dna = analyzer.analyze_text(request.text)
    return DNAResponse(**dna.model_dump())


@router.post("/coach", response_model=CoachResponse)
async def coach_writing(request: CoachRequest):
    """Get coaching suggestions to match a style."""
    profile = load_profile(request.target_style)
    coach = StyleCoach()
    result = coach.coach(request.text, profile)
    
    return CoachResponse(
        overall_match=result.overall_match,
        suggestions=[s.model_dump() for s in result.suggestions],
        positive_notes=result.positive_notes
    )


@router.post("/consistency")
async def check_consistency(request: AnalyzeConsistencyRequest):
    """Check style consistency in a long document."""
    checker = ConsistencyChecker()
    result = checker.check(request.text)
    
    return {
        "overall_consistency": result.overall_consistency,
        "sections": [s.model_dump() for s in result.sections],
        "drift_locations": result.drift_locations,
        "recommendation": result.recommendation
    }


# Library endpoints
@router.get("/library/authors")
async def list_authors():
    """List available author profiles."""
    authors = []
    if os.path.exists(LIBRARY_AUTHORS):
        for f in os.listdir(LIBRARY_AUTHORS):
            if f.endswith(".json"):
                with open(os.path.join(LIBRARY_AUTHORS, f), "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                authors.append({"name": data.get("name", f.replace(".json", "")), "summary": data.get("summary", "")})
    return authors


@router.get("/library/audiences")
async def list_audiences():
    """List available audience profiles."""
    audiences = []
    if os.path.exists(LIBRARY_AUDIENCES):
        for f in os.listdir(LIBRARY_AUDIENCES):
            if f.endswith(".json"):
                with open(os.path.join(LIBRARY_AUDIENCES, f), "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                audiences.append({"name": data.get("name", f.replace(".json", "")), "description": data.get("description", "")})
    return audiences


@router.get("/library/genres")
async def list_genres():
    """List available genre profiles."""
    genres = []
    if os.path.exists(LIBRARY_GENRES):
        for f in os.listdir(LIBRARY_GENRES):
            if f.endswith(".json"):
                with open(os.path.join(LIBRARY_GENRES, f), "r", encoding="utf-8") as fp:
                    data = json.load(fp)
                genres.append({"name": data.get("name", f.replace(".json", "")), "description": data.get("description", "")})
    return genres
