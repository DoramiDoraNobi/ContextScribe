"""
Deep Style Extractor with Chain-of-Thought Analysis
Multi-pass extraction for richer style capture.
"""

from typing import List
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile_v2 import StyleProfileV2


class ExtractionReasoning(BaseModel):
    """Intermediate reasoning during extraction."""
    surface_observations: List[str] = Field(..., description="Quick first-pass observations")
    linguistic_patterns: List[str] = Field(..., description="Deep pattern analysis")
    emotional_inferences: List[str] = Field(..., description="Emotional/cultural conclusions")
    self_critique: str = Field(..., description="Self-review of analysis accuracy")


DEEP_EXTRACT_SYSTEM_PROMPT = """You are an expert stylometrist performing DEEP multi-pass analysis.

ANALYSIS PROCESS (Chain-of-Thought):

**PASS 1 - Surface Scan:**
- First impressions of tone and voice
- Obvious sentence length patterns
- Immediate vocabulary observations

**PASS 2 - Pattern Mining:**
- Word frequency patterns
- Sentence rhythm analysis
- Transition word preferences
- Opening/closing patterns

**PASS 3 - Emotional/Cultural Inference:**
- Humor style detection
- Irony/sarcasm patterns
- Cultural reference sources
- Assumed reader knowledge level

**PASS 4 - Self-Critique:**
- Review your conclusions
- Identify any biases or assumptions
- Refine uncertain assessments

After reasoning, output a complete StyleProfileV2 with ALL fields filled.
"""

DEEP_EXTRACT_USER_PROMPT = """
ANALYZE THIS TEXT (use chain-of-thought reasoning):

{text}

First show your reasoning for each pass, then output the final StyleProfileV2.
"""

deep_extract_prompt = ChatPromptTemplate.from_messages([
    ("system", DEEP_EXTRACT_SYSTEM_PROMPT),
    ("user", DEEP_EXTRACT_USER_PROMPT)
])


class DeepExtractor:
    """Extracts style profiles using multi-pass chain-of-thought analysis."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.2  # Low temp for analytical tasks
        )
        self.chain = deep_extract_prompt | self.llm.with_structured_output(StyleProfileV2)
    
    def extract(self, text: str) -> StyleProfileV2:
        """
        Extract a deep style profile using chain-of-thought.
        
        Args:
            text: The text to analyze
            
        Returns:
            StyleProfileV2 with all dimensions filled
        """
        return self.chain.invoke({"text": text})
    
    def extract_with_reasoning(self, text: str) -> tuple:
        """
        Extract profile and return intermediate reasoning.
        
        Returns:
            Tuple of (StyleProfileV2, reasoning_text)
        """
        # Use a different chain that returns both
        reasoning_prompt = ChatPromptTemplate.from_messages([
            ("system", DEEP_EXTRACT_SYSTEM_PROMPT),
            ("user", DEEP_EXTRACT_USER_PROMPT + "\n\nIMPORTANT: Show ALL your reasoning steps before the final profile.")
        ])
        
        from langchain_core.output_parsers import StrOutputParser
        reasoning_chain = reasoning_prompt | self.llm | StrOutputParser()
        
        # Get full reasoning
        full_response = reasoning_chain.invoke({"text": text})
        
        # Then get structured output
        profile = self.chain.invoke({"text": text})
        
        return profile, full_response
    
    def extract_from_multiple_samples(self, texts: List[str]) -> StyleProfileV2:
        """
        Extract a unified profile from multiple text samples.
        Useful for getting a more accurate profile from varied examples.
        
        Args:
            texts: List of text samples from the same author
            
        Returns:
            Unified StyleProfileV2
        """
        combined_text = "\n\n---SAMPLE BREAK---\n\n".join(texts)
        
        multi_sample_prompt = f"""
The following are MULTIPLE samples from the SAME author/style.
Analyze ALL samples together to identify the CONSISTENT style elements.
Ignore one-off variations, focus on patterns that appear across samples.

{combined_text}
"""
        return self.chain.invoke({"text": multi_sample_prompt})
