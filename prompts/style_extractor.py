from langchain_core.prompts import ChatPromptTemplate

STYLE_EXTRACTOR_SYSTEM_PROMPT = """You are an expert linguistic analyst specializing in stylometry. 
Your task is to analyze the provided text and extract a detailed style profile. 
Focus on HOW it is written, not WHAT is written.

Analyze the text for:
1. Tone (emotional quality)
2. Voice (perspective, personality)
3. Sentence Complexity (structure)
4. Sentence Length patterns
5. Vocabulary Level (choice of words)
6. Formatting preferences
7. Unique patterns or quirks

Output your analysis in a structured JSON format matching the StyleProfile model.
"""

STYLE_EXTRACTOR_USER_PROMPT = """Analyze the following text and extract its style profile:

TEXT:
{text}
"""

style_extractor_prompt = ChatPromptTemplate.from_messages([
    ("system", STYLE_EXTRACTOR_SYSTEM_PROMPT),
    ("user", STYLE_EXTRACTOR_USER_PROMPT)
])
