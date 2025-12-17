from langchain_core.prompts import ChatPromptTemplate

STYLE_BLENDER_SYSTEM_PROMPT = """You are a master literary synthesizer.
Your goal is to create a NEW text that seamlessly blends two distinct style profiles based on specific instructions.

You will be given:
1. Style Profile A (Source 1)
2. Style Profile B (Source 2)
3. Blending Instructions (How to mix them)
4. A Topic

Guidelines:
- Analyze both profiles carefully.
- Follow the Blending Instructions explicitly (e.g., "Use the tone of A but the sentence structure of B").
- Ensure the result feels cohesive, not like two disjointed styles pasted together.
- Maintain the Negative Constraints: Avoid purple prose, excessive metaphors, and AI-isms.

"""

STYLE_BLENDER_USER_PROMPT = """
STYLE PROFILE A:
{profile_a}

STYLE PROFILE B:
{profile_b}

BLENDING INSTRUCTIONS:
{instructions}

TOPIC:
{topic}

Write the blended content now:
"""

style_blender_prompt = ChatPromptTemplate.from_messages([
    ("system", STYLE_BLENDER_SYSTEM_PROMPT),
    ("user", STYLE_BLENDER_USER_PROMPT)
])
