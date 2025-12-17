from pydantic import BaseModel, Field
from typing import Literal

class BlendingConfig(BaseModel):
    """Configuration for granular style blending control."""
    
    tone_source: Literal["A", "B", "mixed"] = Field(
        default="mixed",
        description="Which profile's tone to prioritize"
    )
    tone_weight_a: float = Field(
        default=0.5,
        ge=0.0, le=1.0,
        description="Weight of Profile A's tone (0.0-1.0). Only used if tone_source is 'mixed'."
    )
    
    voice_source: Literal["A", "B", "mixed"] = Field(
        default="A",
        description="Which profile's voice/perspective to use"
    )
    
    vocabulary_source: Literal["A", "B", "mixed"] = Field(
        default="B",
        description="Which profile's vocabulary level to follow"
    )
    
    sentence_structure_source: Literal["A", "B"] = Field(
        default="A",
        description="Which profile's sentence structure to follow"
    )
    
    use_patterns_from: Literal["A", "B", "both"] = Field(
        default="both",
        description="Which profile's unique patterns to incorporate"
    )

    def to_instructions(self, name_a: str = "Profile A", name_b: str = "Profile B") -> str:
        """Convert config to natural language instructions."""
        parts = []
        
        # Tone
        if self.tone_source == "A":
            parts.append(f"Use the tone of {name_a}.")
        elif self.tone_source == "B":
            parts.append(f"Use the tone of {name_b}.")
        else:
            parts.append(f"Blend tones: {int(self.tone_weight_a*100)}% {name_a}, {int((1-self.tone_weight_a)*100)}% {name_b}.")
        
        # Voice
        if self.voice_source == "A":
            parts.append(f"Adopt the voice and perspective of {name_a}.")
        elif self.voice_source == "B":
            parts.append(f"Adopt the voice and perspective of {name_b}.")
        else:
            parts.append("Blend the voices of both profiles naturally.")
        
        # Vocabulary
        if self.vocabulary_source == "A":
            parts.append(f"Use vocabulary level of {name_a}.")
        elif self.vocabulary_source == "B":
            parts.append(f"Use vocabulary level of {name_b}.")
        else:
            parts.append("Mix vocabulary from both profiles.")
        
        # Sentence structure
        if self.sentence_structure_source == "A":
            parts.append(f"Follow sentence structure patterns of {name_a}.")
        else:
            parts.append(f"Follow sentence structure patterns of {name_b}.")
        
        # Patterns
        if self.use_patterns_from == "A":
            parts.append(f"Incorporate unique patterns from {name_a} only.")
        elif self.use_patterns_from == "B":
            parts.append(f"Incorporate unique patterns from {name_b} only.")
        else:
            parts.append("Incorporate unique patterns from both profiles where natural.")
        
        return " ".join(parts)
