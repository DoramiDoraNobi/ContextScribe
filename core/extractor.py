from langchain_openai import ChatOpenAI
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME
from prompts.style_extractor import style_extractor_prompt
from core.style_profile import StyleProfile

class StyleExtractor:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=MODEL_NAME,
            openai_api_key=OPENROUTER_API_KEY,
            openai_api_base=OPENROUTER_BASE_URL,
            temperature=0.1  # Low temp for analytical tasks
        )
        # Using with_structured_output to force JSON structure matching StyleProfile
        self.chain = style_extractor_prompt | self.llm.with_structured_output(StyleProfile)

    def extract(self, text: str) -> StyleProfile:
        """
        Extracts a StyleProfile from the given text.
        """
        try:
            return self.chain.invoke({"text": text})
        except Exception as e:
            print(f"Error during style extraction: {e}")
            # Fallback or re-raise depending on requirements
            raise e
