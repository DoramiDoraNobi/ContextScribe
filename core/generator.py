from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from prompts.style_generator import style_generator_prompt
from prompts.style_blender import style_blender_prompt
from core.style_profile import StyleProfile

class StyleGenerator:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.7
        )
        self.gen_chain = style_generator_prompt | self.llm | StrOutputParser()
        self.blend_chain = style_blender_prompt | self.llm | StrOutputParser()

    def generate(self, style_profile: StyleProfile, request: str) -> str:
        """
        Generates text based on a single style profile.
        """
        try:
            profile_str = style_profile.to_prompt_string()
            return self.gen_chain.invoke({
                "style_profile": profile_str,
                "request": request
            })
        except Exception as e:
            print(f"Error during style generation: {e}")
            raise e

    def generate_blended(self, profile_a: StyleProfile, profile_b: StyleProfile, instructions: str, topic: str) -> str:
        """
        Generates text by blending two style profiles.
        """
        try:
            return self.blend_chain.invoke({
                "profile_a": profile_a.to_prompt_string(),
                "profile_b": profile_b.to_prompt_string(),
                "instructions": instructions,
                "topic": topic
            })
        except Exception as e:
            print(f"Error during blended generation: {e}")
            raise e
