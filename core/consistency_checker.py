"""
Consistency Checker
Analyzes long documents for style consistency/drift.
"""

from typing import List
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME


class SectionAnalysis(BaseModel):
    """Analysis of a document section."""
    section_id: int = Field(..., description="Section number (1-indexed)")
    detected_tone: str
    detected_complexity: str
    drift_from_baseline: str = Field(..., description="'consistent', 'minor drift', 'major drift'")
    notes: str = Field(default="", description="Specific observations")


class ConsistencyResult(BaseModel):
    """Complete consistency analysis."""
    overall_consistency: int = Field(..., ge=0, le=100, description="0=chaotic, 100=perfectly consistent")
    sections: List[SectionAnalysis] = Field(default_factory=list)
    drift_locations: List[str] = Field(default_factory=list, description="Sections with style drift")
    recommendation: str = Field(default="", description="Overall recommendation")


CONSISTENCY_SYSTEM_PROMPT = """You are a document style consistency analyzer.

You will receive a document split into sections. Analyze each section for:
1. Tone consistency
2. Complexity consistency
3. Voice consistency

Compare each section against the baseline (first section or overall feel).
Identify where style drifts occur.

Output:
- Overall consistency score (0-100)
- Per-section analysis
- Locations of drift
- Recommendation for improvement
"""

CONSISTENCY_USER_PROMPT = """
DOCUMENT TO ANALYZE (split into sections):
{document_sections}

Analyze style consistency across all sections:
"""

consistency_prompt = ChatPromptTemplate.from_messages([
    ("system", CONSISTENCY_SYSTEM_PROMPT),
    ("user", CONSISTENCY_USER_PROMPT)
])


class ConsistencyChecker:
    """Checks style consistency in long documents."""
    
    def __init__(self, section_size: int = 500):
        """
        Args:
            section_size: Approximate characters per section for splitting
        """
        self.section_size = section_size
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.2
        )
        self.chain = consistency_prompt | self.llm.with_structured_output(ConsistencyResult)
    
    def check(self, document: str) -> ConsistencyResult:
        """
        Check style consistency across a document.
        
        Args:
            document: The full document text
            
        Returns:
            ConsistencyResult with analysis
        """
        sections = self._split_into_sections(document)
        sections_text = "\n\n".join([
            f"--- Section {i+1} ---\n{s}" for i, s in enumerate(sections)
        ])
        
        return self.chain.invoke({"document_sections": sections_text})
    
    def _split_into_sections(self, text: str) -> List[str]:
        """Split document into analyzable sections."""
        # Simple split by paragraphs, then group by size
        paragraphs = text.split("\n\n")
        sections = []
        current_section = ""
        
        for para in paragraphs:
            if len(current_section) + len(para) < self.section_size:
                current_section += para + "\n\n"
            else:
                if current_section:
                    sections.append(current_section.strip())
                current_section = para + "\n\n"
        
        if current_section:
            sections.append(current_section.strip())
        
        return sections if sections else [text]
    
    def format_report(self, result: ConsistencyResult) -> str:
        """Format consistency result as readable report."""
        output = f"=== Consistency Report ===\n"
        output += f"Overall Consistency: {result.overall_consistency}/100\n\n"
        
        if result.drift_locations:
            output += f"⚠️ Style Drift Detected In: {', '.join(result.drift_locations)}\n\n"
        
        output += "Section Analysis:\n"
        for s in result.sections:
            status = "✅" if s.drift_from_baseline == "consistent" else "⚠️"
            output += f"\n{status} Section {s.section_id}:\n"
            output += f"   Tone: {s.detected_tone}\n"
            output += f"   Complexity: {s.detected_complexity}\n"
            output += f"   Status: {s.drift_from_baseline}\n"
            if s.notes:
                output += f"   Notes: {s.notes}\n"
        
        output += f"\n📋 Recommendation: {result.recommendation}\n"
        return output
