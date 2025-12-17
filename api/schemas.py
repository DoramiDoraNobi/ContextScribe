"""
API Request/Response Schemas
Pydantic models for FastAPI endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Literal


# === Request Schemas ===

class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=50, description="Text to extract style from (min 50 chars)")
    save_as: Optional[str] = Field(None, description="Optional name to save profile")


class GenerateRequest(BaseModel):
    style: str = Field(..., description="Profile name to use")
    topic: str = Field(..., description="Topic to write about")


class ContextualGenerateRequest(BaseModel):
    style: str = Field(..., description="Profile name")
    topic: str = Field(..., description="Topic to write")
    platform: Literal["linkedin", "twitter", "blog", "email", "academic", "slack", "general"] = "general"
    purpose: Literal["inform", "persuade", "entertain", "educate", "inspire", "sell"] = "inform"
    target_length: Literal["tweet", "short", "medium", "long", "unlimited"] = "medium"
    include_cta: bool = False
    emoji_usage: Literal["none", "minimal", "moderate", "heavy"] = "none"


class TransferRequest(BaseModel):
    text: str = Field(..., description="Text to transfer")
    to_style: str = Field(..., description="Target style profile name")


class BlendRequest(BaseModel):
    style_a: str = Field(..., description="First profile name")
    style_b: str = Field(..., description="Second profile name")
    topic: str = Field(..., description="Topic to write about")
    instructions: Optional[str] = None


class FuseRequest(BaseModel):
    styles: List[dict] = Field(..., description="List of {name: str, weight: float}")
    topic: str = Field(..., description="Topic to write about")


class AdaptRequest(BaseModel):
    text: str = Field(..., description="Text to adapt")
    audience: str = Field(..., description="Target audience (professional, gen_z, academic)")


class CoachRequest(BaseModel):
    text: str = Field(..., description="Text to coach")
    target_style: str = Field(..., description="Target style profile name")


class AnalyzeConsistencyRequest(BaseModel):
    text: str = Field(..., min_length=200, description="Long document to analyze")


class AnalyzeDNARequest(BaseModel):
    text: str = Field(..., description="Text to fingerprint")


# === Response Schemas ===

class StyleProfileResponse(BaseModel):
    name: Optional[str]
    tone: str
    voice: str
    sentence_complexity: str
    vocabulary_level: str
    summary: str


class GenerateResponse(BaseModel):
    result: str
    style_used: str


class TransferResponse(BaseModel):
    original_length: int
    result: str


class DNAResponse(BaseModel):
    formality_score: int
    complexity_index: int
    emotion_density: int
    vocabulary_richness: int
    metaphor_usage: int
    humor_level: int


class CoachResponse(BaseModel):
    overall_match: int
    suggestions: List[dict]
    positive_notes: List[str]


class LibraryItem(BaseModel):
    name: str
    description: Optional[str] = None
