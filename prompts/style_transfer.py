from langchain_core.prompts import ChatPromptTemplate

STYLE_TRANSFER_SYSTEM_PROMPT = """You are an expert style transfer specialist. Your task is to rewrite text in a completely different style while preserving the original meaning perfectly.

CRITICAL RULES:
1. PRESERVE all factual information, names, dates, and key points.
2. CHANGE only the style: tone, voice, sentence structure, vocabulary.
3. The output should feel like a native of the target style wrote it.
4. Do NOT add new information or opinions.
5. Do NOT remove any essential information.
6. Apply Negative Constraints: avoid purple prose, AI-isms, and forced metaphors.
"""

STYLE_TRANSFER_USER_PROMPT = """
ORIGINAL TEXT:
{original_text}

TARGET STYLE PROFILE:
{target_style}

Rewrite the original text in the target style while preserving all meaning:
"""

style_transfer_prompt = ChatPromptTemplate.from_messages([
    ("system", STYLE_TRANSFER_SYSTEM_PROMPT),
    ("user", STYLE_TRANSFER_USER_PROMPT)
])
