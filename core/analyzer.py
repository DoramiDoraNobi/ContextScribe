"""
Output Quality Analyzer
Analyzes generated text against a target style profile.
"""

from pydantic import BaseModel, Field
from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile import StyleProfile


class StyleAnalysisResult(BaseModel):
    """Result of style analysis comparison."""
    similarity_score: int = Field(..., ge=0, le=100, description="Overall similarity score 0-100")
    tone_match: str = Field(..., description="How well the tone matches")
    voice_match: str = Field(..., description="How well the voice matches")
    detected_issues: List[str] = Field(default_factory=list, description="List of style mismatches")
    suggestions: List[str] = Field(default_factory=list, description="Improvement suggestions")


ANALYZER_SYSTEM_PROMPT = """You are a writing style analyst. Compare the generated text against the target style profile.

Evaluate:
1. Tone match (does the emotional quality align?)
2. Voice match (does the perspective/personality align?)
3. Sentence structure match
4. Vocabulary level match
5. Unique patterns presence

Output a JSON with:
- similarity_score: 0-100 overall match
- tone_match: brief assessment
- voice_match: brief assessment
- detected_issues: list of mismatches found
- suggestions: list of improvements
"""

ANALYZER_USER_PROMPT = """
TARGET STYLE PROFILE:
{style_profile}

GENERATED TEXT:
{generated_text}

Analyze how well the generated text matches the target style.
"""

analyzer_prompt = ChatPromptTemplate.from_messages([
    ("system", ANALYZER_SYSTEM_PROMPT),
    ("user", ANALYZER_USER_PROMPT)
])


class StyleAnalyzer:
    """Analyzes how well generated text matches a style profile."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.1
        )
        self.chain = analyzer_prompt | self.llm.with_structured_output(StyleAnalysisResult)
    
    def analyze(self, generated_text: str, target_profile: StyleProfile) -> StyleAnalysisResult:
        """Analyze how well generated text matches the target profile."""
        return self.chain.invoke({
            "style_profile": target_profile.to_prompt_string(),
            "generated_text": generated_text
        })
