from pydantic import BaseModel, Field
from typing import List, Optional
import json
import os

STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "storage")

class StyleProfile(BaseModel):
    name: Optional[str] = Field(None, description="Name identifier for the profile")
    tone: str = Field(..., description="The emotional quality of the writing (e.g., 'formal', 'casual', 'sarcastic')")
    voice: str = Field(..., description="The perspective and personality of the narrator (e.g., 'authoritative expert', 'friendly peer')")
    sentence_complexity: str = Field(..., description="Complexity of sentence structures (e.g., 'simple and direct', 'complex and layered')")
    avg_sentence_length: str = Field(..., description="General length of sentences (e.g., 'short and punchy', 'long and flowing')")
    vocabulary_level: str = Field(..., description="Level of vocabulary used (e.g., 'accessible', 'academic', 'technical')")
    formatting_style: str = Field(..., description="Preference for formatting (e.g., 'dense paragraphs', 'bullet points', 'short stanzas')")
    unique_patterns: List[str] = Field(..., description="Distinctive phrases, transitions, or stylistic quirks")
    summary: str = Field(..., description="A concise summary of the overall writing style")

    def to_prompt_string(self) -> str:
        """Helper to format the profile for inclusion in prompts."""
        return f"""
        STYLE PROFILE:
        - Tone: {self.tone}
        - Voice: {self.voice}
        - Sentence Complexity: {self.sentence_complexity}
        - Sentence Length: {self.avg_sentence_length}
        - Vocabulary Level: {self.vocabulary_level}
        - Formatting: {self.formatting_style}
        - Unique Patterns: {', '.join(self.unique_patterns)}
        - Summary: {self.summary}
        """

    def save(self, name: Optional[str] = None) -> str:
        """Save the profile to storage. Returns the file path."""
        if name:
            self.name = name
        if not self.name:
            raise ValueError("Profile name is required for saving.")
        
        os.makedirs(STORAGE_DIR, exist_ok=True)
        file_path = os.path.join(STORAGE_DIR, f"{self.name}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.model_dump(), f, indent=2, ensure_ascii=False)
        return file_path

    @classmethod
    def load(cls, name: str) -> "StyleProfile":
        """Load a profile from storage by name."""
        file_path = os.path.join(STORAGE_DIR, f"{name}.json")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Profile '{name}' not found in storage.")
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)

    @classmethod
    def list_saved(cls) -> List[str]:
        """List all saved profile names."""
        if not os.path.exists(STORAGE_DIR):
            return []
        return [f.replace(".json", "") for f in os.listdir(STORAGE_DIR) if f.endswith(".json")]

