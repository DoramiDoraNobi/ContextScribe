"""
Example-Based Learning
Learn writing patterns from provided examples.
"""

from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from core.style_profile_v2 import StyleProfileV2


PATTERN_EXTRACT_PROMPT = """You are a pattern recognition expert analyzing writing samples.

You have been given MULTIPLE EXAMPLES from the same author/source.
Your task is to identify the CONSISTENT PATTERNS that appear across ALL examples.

Examples to analyze:
{examples}

Identify:
1. Consistent tone across all examples
2. Recurring structural patterns
3. Signature phrases or transitions
4. Opening and closing tendencies
5. Vocabulary preferences
6. Any unique quirks that repeat

Then generate a complete StyleProfileV2 capturing these patterns.
"""

EXAMPLE_GENERATE_PROMPT = """You are a skilled mimic. You have learned patterns from examples.

LEARNED PATTERNS (from provided examples):
{learned_patterns}

STYLE PROFILE (extracted from examples):
{style_profile}

NEW TOPIC TO WRITE ABOUT:
{topic}

Write new content that feels EXACTLY like it came from the same author as the examples.
Match the patterns precisely.
"""


class ExampleLearner:
    """Learns writing patterns from provided examples."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.3
        )
        self.gen_llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
    
    def learn_from_examples(self, examples: List[str]) -> StyleProfileV2:
        """
        Extract a style profile from multiple examples.
        
        Args:
            examples: List of text samples (minimum 2 recommended)
            
        Returns:
            StyleProfileV2 learned from the examples
        """
        formatted_examples = "\n\n---EXAMPLE BREAK---\n\n".join([
            f"EXAMPLE {i+1}:\n{ex}" for i, ex in enumerate(examples)
        ])
        
        extract_chain = ChatPromptTemplate.from_template(PATTERN_EXTRACT_PROMPT) | \
                        self.llm.with_structured_output(StyleProfileV2)
        
        return extract_chain.invoke({"examples": formatted_examples})
    
    def generate_like_examples(
        self, 
        examples: List[str], 
        topic: str,
        use_cached_profile: StyleProfileV2 = None
    ) -> str:
        """
        Learn from examples and generate new content.
        
        Args:
            examples: List of example texts
            topic: Topic for new content
            use_cached_profile: Optional pre-learned profile to skip extraction
            
        Returns:
            New content matching the example patterns
        """
        # Learn patterns (or use cached)
        if use_cached_profile:
            profile = use_cached_profile
        else:
            profile = self.learn_from_examples(examples)
        
        # Format examples as patterns reminder
        pattern_summary = f"""
Patterns learned from {len(examples)} examples:
- Tone: {profile.tone}
- Voice: {profile.voice}
- Unique Patterns: {', '.join(profile.unique_patterns)}
- Opening Style: {profile.opening_style}
- Closing Style: {profile.closing_style}
"""
        
        gen_chain = ChatPromptTemplate.from_template(EXAMPLE_GENERATE_PROMPT) | \
                    self.gen_llm | StrOutputParser()
        
        return gen_chain.invoke({
            "learned_patterns": pattern_summary,
            "style_profile": profile.to_prompt_string(),
            "topic": topic
        })
    
    def quick_mimic(self, single_example: str, topic: str) -> str:
        """
        Quick generation from a single example.
        Less accurate but faster.
        
        Args:
            single_example: One example text
            topic: Topic for new content
            
        Returns:
            New content mimicking the example
        """
        quick_prompt = f"""
Study this example carefully:

{single_example}

Now write about "{topic}" in EXACTLY the same style.
Match the tone, voice, sentence patterns, and any unique quirks.
"""
        chain = ChatPromptTemplate.from_template(quick_prompt) | self.gen_llm | StrOutputParser()
        return chain.invoke({})
