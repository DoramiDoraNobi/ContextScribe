"""
Iterative Refinement Engine
Multi-pass generation with self-critique and revision.
"""

from typing import List
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile_v2 import StyleProfileV2


class RefinementFeedback(BaseModel):
    """Self-critique feedback from review pass."""
    style_match_score: int = Field(..., ge=0, le=100)
    issues_found: List[str] = Field(default_factory=list)
    specific_fixes: List[str] = Field(default_factory=list)
    ai_isms_detected: List[str] = Field(default_factory=list)


DRAFT_PROMPT = """You are a skilled writer. Create initial content following the style profile.

{style_profile}

TOPIC: {topic}

Write a complete first draft:
"""

CRITIQUE_PROMPT = """You are a style critic. Review this draft against the target style profile.

TARGET STYLE:
{style_profile}

DRAFT TO REVIEW:
{draft}

Analyze:
1. Style match score (0-100)
2. Issues found (tone mismatches, voice inconsistencies, etc.)
3. Specific fixes needed
4. AI-isms detected (overused transitions, generic phrases)

Be harsh but constructive.
"""

REVISE_PROMPT = """You are an editor. Revise this draft based on the critique.

ORIGINAL DRAFT:
{draft}

CRITIQUE FEEDBACK:
{critique}

TARGET STYLE (reminder):
{style_profile}

Write the revised version, addressing ALL issues mentioned:
"""

POLISH_PROMPT = """You are a final polish editor. Make the text feel completely natural.

TEXT TO POLISH:
{text}

Your job:
1. Remove ANY remaining AI-isms
2. Ensure natural flow between sentences
3. Add subtle personality touches matching the style
4. Make it feel written by a human, not generated

Final polished version:
"""


class RefinementEngine:
    """Multi-pass generation with self-improvement."""
    
    def __init__(self, max_iterations: int = 2):
        self.max_iterations = max_iterations
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
        self.critic_llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.2  # Lower temp for critique
        )
    
    def generate_refined(
        self, 
        style: StyleProfileV2, 
        topic: str,
        verbose: bool = False
    ) -> str:
        """
        Generate content with iterative refinement.
        
        Args:
            style: The style profile to follow
            topic: What to write about
            verbose: If True, print intermediate steps
            
        Returns:
            Final refined content
        """
        style_str = style.to_prompt_string()
        
        # Pass 1: Initial Draft
        draft_chain = ChatPromptTemplate.from_template(DRAFT_PROMPT) | self.llm | StrOutputParser()
        current_draft = draft_chain.invoke({"style_profile": style_str, "topic": topic})
        
        if verbose:
            print("=== DRAFT 1 ===")
            print(current_draft[:200] + "...")
        
        # Iterative critique-revise loop
        for i in range(self.max_iterations):
            # Critique
            critique_chain = ChatPromptTemplate.from_template(CRITIQUE_PROMPT) | self.critic_llm | StrOutputParser()
            critique = critique_chain.invoke({
                "style_profile": style_str,
                "draft": current_draft
            })
            
            if verbose:
                print(f"\n=== CRITIQUE {i+1} ===")
                print(critique[:300] + "...")
            
            # Revise
            revise_chain = ChatPromptTemplate.from_template(REVISE_PROMPT) | self.llm | StrOutputParser()
            current_draft = revise_chain.invoke({
                "draft": current_draft,
                "critique": critique,
                "style_profile": style_str
            })
            
            if verbose:
                print(f"\n=== REVISION {i+1} ===")
                print(current_draft[:200] + "...")
        
        # Final Polish
        polish_chain = ChatPromptTemplate.from_template(POLISH_PROMPT) | self.llm | StrOutputParser()
        final = polish_chain.invoke({"text": current_draft})
        
        if verbose:
            print("\n=== FINAL POLISHED ===")
            print(final)
        
        return final
    
    def quick_refine(self, style: StyleProfileV2, draft: str) -> str:
        """
        Quick single-pass refinement of existing draft.
        
        Args:
            style: Target style profile
            draft: Existing draft to refine
            
        Returns:
            Refined version
        """
        style_str = style.to_prompt_string()
        
        # Single critique
        critique_chain = ChatPromptTemplate.from_template(CRITIQUE_PROMPT) | self.critic_llm | StrOutputParser()
        critique = critique_chain.invoke({
            "style_profile": style_str,
            "draft": draft
        })
        
        # Single revise + polish combined
        quick_polish = f"""Revise this draft based on critique, then polish to feel natural.

DRAFT: {draft}

CRITIQUE: {critique}

STYLE: {style_str}

Output final refined version:
"""
        chain = ChatPromptTemplate.from_template(quick_polish) | self.llm | StrOutputParser()
        return chain.invoke({})
