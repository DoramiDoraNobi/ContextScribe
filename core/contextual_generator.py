"""
Context-Aware Generation
Adds platform, purpose, and constraints awareness to generation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile_v2 import StyleProfileV2


class GenerationContext(BaseModel):
    """Context for generation beyond just topic."""
    
    platform: Literal["linkedin", "twitter", "blog", "email", "academic", "slack", "general"] = Field(
        default="general",
        description="Target platform/medium"
    )
    purpose: Literal["inform", "persuade", "entertain", "educate", "inspire", "sell"] = Field(
        default="inform",
        description="Primary purpose of the content"
    )
    target_length: Literal["tweet", "short", "medium", "long", "unlimited"] = Field(
        default="medium",
        description="Desired length: tweet(<280), short(1-2 para), medium(3-5 para), long(article)"
    )
    urgency: Literal["casual", "normal", "important", "urgent"] = Field(
        default="normal",
        description="Tone urgency level"
    )
    include_cta: bool = Field(
        default=False,
        description="Include call-to-action at end"
    )
    emoji_usage: Literal["none", "minimal", "moderate", "heavy"] = Field(
        default="none",
        description="Emoji inclusion level"
    )

    def to_prompt_string(self) -> str:
        """Format context for prompt."""
        length_guide = {
            "tweet": "Under 280 characters",
            "short": "1-2 paragraphs",
            "medium": "3-5 paragraphs",
            "long": "Full article length",
            "unlimited": "As needed"
        }
        return f"""
GENERATION CONTEXT:
- Platform: {self.platform}
- Purpose: {self.purpose}
- Target Length: {length_guide[self.target_length]}
- Urgency: {self.urgency}
- Include CTA: {"Yes" if self.include_cta else "No"}
- Emoji Usage: {self.emoji_usage}
"""


CONTEXTUAL_GEN_SYSTEM_PROMPT = """You are an expert writer who adapts perfectly to both style profiles AND context requirements.

You will receive:
1. A detailed Style Profile (how to write)
2. A Generation Context (where and why)
3. A Topic

RULES:
- STRICTLY follow the style profile's tone, voice, and patterns.
- ADAPT to the platform conventions (LinkedIn = professional, Twitter = punchy, etc.)
- RESPECT the target length constraint precisely.
- Match the urgency level in your word choice.
- If CTA is requested, end with a clear call-to-action.
- Use emojis according to the emoji_usage setting.

NEGATIVE CONSTRAINTS:
- No AI-isms (Moreover, In conclusion, Furthermore used excessively)
- No purple prose unless style profile explicitly requests it
- No generic filler content
"""

CONTEXTUAL_GEN_USER_PROMPT = """
{style_profile}

{context}

TOPIC: {topic}

Generate content now:
"""

contextual_gen_prompt = ChatPromptTemplate.from_messages([
    ("system", CONTEXTUAL_GEN_SYSTEM_PROMPT),
    ("user", CONTEXTUAL_GEN_USER_PROMPT)
])


class ContextualGenerator:
    """Generates content with awareness of platform and purpose."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
        self.chain = contextual_gen_prompt | self.llm | StrOutputParser()
    
    def generate(
        self, 
        style: StyleProfileV2, 
        topic: str, 
        context: Optional[GenerationContext] = None
    ) -> str:
        """
        Generate content with style and context awareness.
        
        Args:
            style: The style profile to follow
            topic: What to write about
            context: Platform/purpose context (optional, defaults to general)
            
        Returns:
            Generated content
        """
        if context is None:
            context = GenerationContext()
        
        return self.chain.invoke({
            "style_profile": style.to_prompt_string(),
            "context": context.to_prompt_string(),
            "topic": topic
        })
    
    def generate_for_linkedin(self, style: StyleProfileV2, topic: str, include_cta: bool = True) -> str:
        """Convenience method for LinkedIn posts."""
        context = GenerationContext(
            platform="linkedin",
            purpose="inspire",
            target_length="medium",
            urgency="normal",
            include_cta=include_cta,
            emoji_usage="minimal"
        )
        return self.generate(style, topic, context)
    
    def generate_for_twitter(self, style: StyleProfileV2, topic: str) -> str:
        """Convenience method for Twitter/X posts."""
        context = GenerationContext(
            platform="twitter",
            purpose="inform",
            target_length="tweet",
            urgency="normal",
            include_cta=False,
            emoji_usage="moderate"
        )
        return self.generate(style, topic, context)
    
    def generate_for_email(self, style: StyleProfileV2, topic: str, urgency: str = "normal") -> str:
        """Convenience method for professional emails."""
        context = GenerationContext(
            platform="email",
            purpose="inform",
            target_length="short",
            urgency=urgency,
            include_cta=True,
            emoji_usage="none"
        )
        return self.generate(style, topic, context)
