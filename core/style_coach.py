"""
Real-time Style Coach
Provides inline suggestions to match a target style.
"""

from typing import List
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile import StyleProfile


class CoachingSuggestion(BaseModel):
    """A single coaching suggestion."""
    issue_type: str = Field(..., description="Category: 'tone', 'vocabulary', 'structure', 'pattern'")
    original_segment: str = Field(..., description="The problematic text segment")
    suggestion: str = Field(..., description="How to improve it")
    severity: str = Field(..., description="'minor', 'moderate', 'major'")


class CoachingResult(BaseModel):
    """Complete coaching analysis."""
    overall_match: int = Field(..., ge=0, le=100, description="How well the text matches target style")
    suggestions: List[CoachingSuggestion] = Field(default_factory=list)
    positive_notes: List[str] = Field(default_factory=list, description="Things done well")


COACH_SYSTEM_PROMPT = """You are a writing style coach. Analyze the user's text against a target style profile.

Provide:
1. Overall match score (0-100)
2. Specific suggestions for improvement (with original text + fix)
3. Positive notes (what matches well)

Be constructive, not harsh. Focus on actionable improvements.
Categorize issues: tone, vocabulary, structure, pattern.
Severity: minor (subtle), moderate (noticeable), major (significant mismatch).
"""

COACH_USER_PROMPT = """
TARGET STYLE PROFILE:
{target_style}

USER'S TEXT TO COACH:
{user_text}

Provide coaching feedback:
"""

coach_prompt = ChatPromptTemplate.from_messages([
    ("system", COACH_SYSTEM_PROMPT),
    ("user", COACH_USER_PROMPT)
])


class StyleCoach:
    """Provides real-time coaching to match a target style."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.3
        )
        self.chain = coach_prompt | self.llm.with_structured_output(CoachingResult)
    
    def coach(self, user_text: str, target_profile: StyleProfile) -> CoachingResult:
        """
        Analyze user text and provide coaching suggestions.
        
        Args:
            user_text: The text to analyze
            target_profile: The style to match
            
        Returns:
            CoachingResult with suggestions
        """
        return self.chain.invoke({
            "target_style": target_profile.to_prompt_string(),
            "user_text": user_text
        })
    
    def format_feedback(self, result: CoachingResult) -> str:
        """Format coaching result as readable text."""
        output = f"=== Style Coach Feedback ===\n"
        output += f"Overall Match: {result.overall_match}/100\n\n"
        
        if result.positive_notes:
            output += "✅ What you did well:\n"
            for note in result.positive_notes:
                output += f"  - {note}\n"
            output += "\n"
        
        if result.suggestions:
            output += "📝 Suggestions:\n"
            for s in result.suggestions:
                output += f"\n[{s.severity.upper()}] {s.issue_type}\n"
                output += f"  Original: \"{s.original_segment}\"\n"
                output += f"  Suggestion: {s.suggestion}\n"
        else:
            output += "No suggestions - great match!\n"
        
        return output
