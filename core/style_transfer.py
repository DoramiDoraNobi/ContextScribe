"""
Style Transfer Engine
Rewrites existing text in a different style while preserving meaning.
"""

from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from prompts.style_transfer import style_transfer_prompt
from core.style_profile import StyleProfile


class StyleTransferEngine:
    """Engine for transferring text from one style to another."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
        self.chain = style_transfer_prompt | self.llm | StrOutputParser()
    
    def transfer(self, original_text: str, target_style: StyleProfile) -> str:
        """
        Rewrite text in a new style.
        
        Args:
            original_text: The text to rewrite
            target_style: The style profile to transfer to
            
        Returns:
            Rewritten text in the target style
        """
        return self.chain.invoke({
            "original_text": original_text,
            "target_style": target_style.to_prompt_string()
        })
    
    def transfer_to_author(self, original_text: str, author_name: str) -> str:
        """
        Convenience method to transfer to a pre-built author style.
        
        Args:
            original_text: The text to rewrite
            author_name: Name of author profile (e.g., 'tere_liye')
            
        Returns:
            Rewritten text in the author's style
        """
        import os
        import json
        
        library_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "library", "authors", f"{author_name}.json"
        )
        
        if not os.path.exists(library_path):
            raise FileNotFoundError(f"Author '{author_name}' not found in library.")
        
        with open(library_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        target_style = StyleProfile(**data)
        return self.transfer(original_text, target_style)
