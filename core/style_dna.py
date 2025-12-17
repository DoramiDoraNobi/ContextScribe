"""
Style DNA Fingerprinting
Generates numeric "DNA" metrics for style comparison.
"""

from pydantic import BaseModel, Field
from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile import StyleProfile


class StyleDNA(BaseModel):
    """Numeric fingerprint of a writing style."""
    
    formality_score: int = Field(..., ge=0, le=100, description="0=very casual, 100=very formal")
    complexity_index: int = Field(..., ge=0, le=100, description="0=simple sentences, 100=complex nested")
    emotion_density: int = Field(..., ge=0, le=100, description="0=neutral/factual, 100=emotionally charged")
    vocabulary_richness: int = Field(..., ge=0, le=100, description="0=basic words, 100=varied/advanced")
    sentence_length_avg: int = Field(..., ge=5, le=50, description="Average words per sentence")
    metaphor_usage: int = Field(..., ge=0, le=100, description="0=literal, 100=highly metaphorical")
    humor_level: int = Field(..., ge=0, le=100, description="0=serious, 100=comedic")
    
    def compare(self, other: "StyleDNA") -> dict:
        """Compare this DNA with another, returning differences."""
        return {
            "formality_diff": abs(self.formality_score - other.formality_score),
            "complexity_diff": abs(self.complexity_index - other.complexity_index),
            "emotion_diff": abs(self.emotion_density - other.emotion_density),
            "vocabulary_diff": abs(self.vocabulary_richness - other.vocabulary_richness),
            "metaphor_diff": abs(self.metaphor_usage - other.metaphor_usage),
            "humor_diff": abs(self.humor_level - other.humor_level),
            "total_distance": sum([
                abs(self.formality_score - other.formality_score),
                abs(self.complexity_index - other.complexity_index),
                abs(self.emotion_density - other.emotion_density),
                abs(self.vocabulary_richness - other.vocabulary_richness),
                abs(self.metaphor_usage - other.metaphor_usage),
                abs(self.humor_level - other.humor_level)
            ])
        }
    
    def to_radar_data(self) -> dict:
        """Format for radar chart visualization."""
        return {
            "labels": ["Formality", "Complexity", "Emotion", "Vocabulary", "Metaphor", "Humor"],
            "values": [
                self.formality_score,
                self.complexity_index,
                self.emotion_density,
                self.vocabulary_richness,
                self.metaphor_usage,
                self.humor_level
            ]
        }


DNA_ANALYZER_SYSTEM_PROMPT = """You are a linguistic analyst. Analyze the text or style profile and generate numeric metrics.

Rate each dimension from 0-100:
- formality_score: 0=very casual slang, 100=academic formal
- complexity_index: 0=simple declarative, 100=nested complex
- emotion_density: 0=neutral factual, 100=emotionally charged
- vocabulary_richness: 0=basic 1000 words, 100=varied advanced
- metaphor_usage: 0=literal only, 100=heavy metaphors
- humor_level: 0=serious, 100=comedic

Also estimate sentence_length_avg (5-50 words).
"""

DNA_ANALYZER_USER_PROMPT = """
Analyze this text/profile:

{input_text}

Generate StyleDNA metrics:
"""

dna_analyzer_prompt = ChatPromptTemplate.from_messages([
    ("system", DNA_ANALYZER_SYSTEM_PROMPT),
    ("user", DNA_ANALYZER_USER_PROMPT)
])


class StyleDNAAnalyzer:
    """Generates DNA fingerprints from text or profiles."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.1
        )
        self.chain = dna_analyzer_prompt | self.llm.with_structured_output(StyleDNA)
    
    def analyze_text(self, text: str) -> StyleDNA:
        """Generate DNA from raw text."""
        return self.chain.invoke({"input_text": text})
    
    def analyze_profile(self, profile: StyleProfile) -> StyleDNA:
        """Generate DNA from a StyleProfile."""
        return self.chain.invoke({"input_text": profile.to_prompt_string()})
