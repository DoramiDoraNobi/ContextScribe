"""
Multi-Author Blender
Fuses 3+ style profiles with weighted contributions.
"""

from typing import List, Tuple
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from prompts.multi_fusion import multi_fusion_prompt
from core.style_profile import StyleProfile


class MultiBlender:
    """Blends multiple style profiles into a single output."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
        self.chain = multi_fusion_prompt | self.llm | StrOutputParser()
    
    def fuse(self, profiles: List[Tuple[StyleProfile, float]], topic: str) -> str:
        """
        Fuse multiple style profiles with weights.
        
        Args:
            profiles: List of (StyleProfile, weight) tuples. Weights should sum to ~1.0.
            topic: The topic to write about.
            
        Returns:
            Fused text blending all styles.
            
        Example:
            blender.fuse([
                (user_profile, 0.4),
                (tere_liye_profile, 0.35),
                (hemingway_profile, 0.25)
            ], "The importance of coding")
        """
        # Format profiles with weights for the prompt
        profiles_text = ""
        for i, (profile, weight) in enumerate(profiles, 1):
            name = profile.name or f"Profile {i}"
            profiles_text += f"\n--- {name} (Weight: {int(weight*100)}%) ---\n"
            profiles_text += profile.to_prompt_string()
        
        return self.chain.invoke({
            "profiles_with_weights": profiles_text,
            "topic": topic
        })
    
    @classmethod
    def load_and_fuse(cls, style_weights: List[Tuple[str, float]], topic: str) -> str:
        """
        Convenience method to load profiles by name and fuse.
        
        Args:
            style_weights: List of (style_name, weight) tuples.
            topic: The topic to write about.
            
        Returns:
            Fused text.
        """
        import os
        import json
        
        profiles = []
        library_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "library", "authors")
        
        for style_name, weight in style_weights:
            # Try loading from storage first
            try:
                profile = StyleProfile.load(style_name)
            except FileNotFoundError:
                # Try library
                library_path = os.path.join(library_dir, f"{style_name}.json")
                if os.path.exists(library_path):
                    with open(library_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    profile = StyleProfile(**data)
                else:
                    raise FileNotFoundError(f"Profile '{style_name}' not found.")
            
            profiles.append((profile, weight))
        
        blender = cls()
        return blender.fuse(profiles, topic)
