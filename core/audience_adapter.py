"""
Audience Adaptation System
Auto-adjusts writing style for different target audiences.
"""

import os
import json
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME

AUDIENCES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "library", "audiences")


AUDIENCE_ADAPT_SYSTEM_PROMPT = """You are an expert at adapting content for different audiences.

You will receive:
1. Original text
2. Target audience profile (describing their preferences)

Your task:
- Rewrite the text to perfectly match the audience's expectations.
- Preserve the core message and information.
- Apply all vocabulary rules from the audience profile.
- Follow the structure preferences.
- Avoid everything in the "avoid" list.
"""

AUDIENCE_ADAPT_USER_PROMPT = """
ORIGINAL TEXT:
{original_text}

TARGET AUDIENCE PROFILE:
{audience_profile}

Adapt the text for this audience:
"""

audience_adapt_prompt = ChatPromptTemplate.from_messages([
    ("system", AUDIENCE_ADAPT_SYSTEM_PROMPT),
    ("user", AUDIENCE_ADAPT_USER_PROMPT)
])


class AudienceAdapter:
    """Adapts text for different target audiences."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
        self.chain = audience_adapt_prompt | self.llm | StrOutputParser()
    
    def adapt(self, text: str, audience_name: str) -> str:
        """
        Adapt text for a specific audience.
        
        Args:
            text: The text to adapt
            audience_name: Name of audience profile (e.g., 'professional', 'gen_z')
            
        Returns:
            Adapted text
        """
        audience_profile = self._load_audience(audience_name)
        return self.chain.invoke({
            "original_text": text,
            "audience_profile": json.dumps(audience_profile, indent=2)
        })
    
    def _load_audience(self, name: str) -> dict:
        """Load an audience profile by name."""
        path = os.path.join(AUDIENCES_DIR, f"{name}.json")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Audience '{name}' not found. Available: {self.list_audiences()}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    
    @staticmethod
    def list_audiences() -> list:
        """List all available audience profiles."""
        if not os.path.exists(AUDIENCES_DIR):
            return []
        return [f.replace(".json", "") for f in os.listdir(AUDIENCES_DIR) if f.endswith(".json")]
