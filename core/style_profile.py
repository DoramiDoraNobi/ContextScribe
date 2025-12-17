from pydantic import BaseModel, Field
from typing import List

class StyleProfile(BaseModel):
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
