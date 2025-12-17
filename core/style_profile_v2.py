"""
StyleProfileV2 - Enhanced Style Profile with 15+ Dimensions
Provides deeper style capture with emotional, structural, and cultural layers.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
import json
import os

STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "storage")


class StyleProfileV2(BaseModel):
    """Enhanced style profile with deep multi-dimensional analysis."""
    
    # === Identity ===
    name: Optional[str] = Field(None, description="Profile identifier")
    
    # === Basic Layer (Original) ===
    tone: str = Field(..., description="Emotional quality: formal, casual, sarcastic, warm, cold")
    voice: str = Field(..., description="Perspective and personality: authoritative, friendly, distant, intimate")
    sentence_complexity: str = Field(..., description="Structure: simple declarative, compound, complex nested")
    avg_sentence_length: str = Field(..., description="Length pattern: short punchy, medium balanced, long flowing")
    vocabulary_level: str = Field(..., description="Word choice: basic, accessible, technical, academic, poetic")
    formatting_style: str = Field(..., description="Layout: dense paragraphs, bullet points, mixed, dialogue-heavy")
    unique_patterns: List[str] = Field(default_factory=list, description="Signature phrases, transitions, quirks")
    
    # === Emotional Layer (NEW) ===
    emotional_range: str = Field(
        default="moderate",
        description="Emotional expression: subtle undertones, moderate, dramatic swings, stoic"
    )
    humor_style: str = Field(
        default="none",
        description="Comedy approach: none, dry wit, self-deprecating, slapstick, dark humor"
    )
    irony_level: str = Field(
        default="literal",
        description="Irony usage: purely literal, occasional irony, deeply sarcastic"
    )
    
    # === Structural Layer (NEW) ===
    paragraph_length: str = Field(
        default="medium",
        description="Paragraph size: one-liners, short (2-3 sentences), medium (4-6), long (7+)"
    )
    opening_style: str = Field(
        default="statement",
        description="How pieces begin: hook question, bold statement, anecdote, quote, scene-setting"
    )
    closing_style: str = Field(
        default="summary",
        description="How pieces end: call to action, reflection, cliffhanger, circular callback, open-ended"
    )
    transition_patterns: List[str] = Field(
        default_factory=list,
        description="Common transition words/phrases used between ideas"
    )
    
    # === Cultural/Context Layer (NEW) ===
    cultural_references: str = Field(
        default="general",
        description="Reference sources: local pop culture, Western media, literature, tech industry, none"
    )
    temporal_awareness: str = Field(
        default="timeless",
        description="Time orientation: current events, nostalgic past, futuristic, timeless"
    )
    assumed_reader_knowledge: str = Field(
        default="general",
        description="Expected reader level: complete beginner, general audience, informed, expert"
    )
    
    # === Meta ===
    summary: str = Field(..., description="Concise summary of overall writing style")
    
    def to_prompt_string(self) -> str:
        """Format profile for LLM prompts."""
        return f"""
STYLE PROFILE (Enhanced):

[Basic Layer]
- Tone: {self.tone}
- Voice: {self.voice}
- Sentence Complexity: {self.sentence_complexity}
- Sentence Length: {self.avg_sentence_length}
- Vocabulary: {self.vocabulary_level}
- Formatting: {self.formatting_style}
- Unique Patterns: {', '.join(self.unique_patterns) if self.unique_patterns else 'None specified'}

[Emotional Layer]
- Emotional Range: {self.emotional_range}
- Humor Style: {self.humor_style}
- Irony Level: {self.irony_level}

[Structural Layer]
- Paragraph Length: {self.paragraph_length}
- Opening Style: {self.opening_style}
- Closing Style: {self.closing_style}
- Transition Patterns: {', '.join(self.transition_patterns) if self.transition_patterns else 'Natural flow'}

[Cultural Layer]
- Cultural References: {self.cultural_references}
- Temporal Awareness: {self.temporal_awareness}
- Assumed Reader Knowledge: {self.assumed_reader_knowledge}

[Summary]: {self.summary}
"""

    def save(self, name: Optional[str] = None) -> str:
        """Save profile to storage."""
        if name:
            self.name = name
        if not self.name:
            raise ValueError("Profile name is required for saving.")
        
        os.makedirs(STORAGE_DIR, exist_ok=True)
        file_path = os.path.join(STORAGE_DIR, f"{self.name}.v2.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.model_dump(), f, indent=2, ensure_ascii=False)
        return file_path

    @classmethod
    def load(cls, name: str) -> "StyleProfileV2":
        """Load profile from storage."""
        # Try V2 first
        file_path = os.path.join(STORAGE_DIR, f"{name}.v2.json")
        if not os.path.exists(file_path):
            # Fallback to V1 format
            file_path = os.path.join(STORAGE_DIR, f"{name}.json")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Profile '{name}' not found.")
        
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)

    @classmethod
    def from_v1(cls, v1_profile) -> "StyleProfileV2":
        """Upgrade a V1 StyleProfile to V2 with default values for new fields."""
        return cls(
            name=v1_profile.name,
            tone=v1_profile.tone,
            voice=v1_profile.voice,
            sentence_complexity=v1_profile.sentence_complexity,
            avg_sentence_length=v1_profile.avg_sentence_length,
            vocabulary_level=v1_profile.vocabulary_level,
            formatting_style=v1_profile.formatting_style,
            unique_patterns=v1_profile.unique_patterns,
            summary=v1_profile.summary,
            # Defaults for new fields
            emotional_range="moderate",
            humor_style="none",
            irony_level="literal",
            paragraph_length="medium",
            opening_style="statement",
            closing_style="summary",
            transition_patterns=[],
            cultural_references="general",
            temporal_awareness="timeless",
            assumed_reader_knowledge="general"
        )
