from langchain_core.prompts import ChatPromptTemplate

MULTI_FUSION_SYSTEM_PROMPT = """You are a master style synthesizer capable of fusing multiple writing styles into a coherent whole.

You will receive:
1. Multiple style profiles with associated weights (percentages).
2. A topic to write about.

Your task:
- Analyze each style profile.
- Blend them according to their weights.
- Create text that feels like a natural fusion, not a choppy mix.
- Higher weight = more dominant influence.

RULES:
- Maintain coherence above all else.
- Apply Negative Constraints: no purple prose, no AI-isms.
- The result should read as if written by a single (new) author.
"""

MULTI_FUSION_USER_PROMPT = """
STYLE PROFILES TO FUSE:
{profiles_with_weights}

TOPIC:
{topic}

Create a fused text that blends all styles according to their weights:
"""

multi_fusion_prompt = ChatPromptTemplate.from_messages([
    ("system", MULTI_FUSION_SYSTEM_PROMPT),
    ("user", MULTI_FUSION_USER_PROMPT)
])
