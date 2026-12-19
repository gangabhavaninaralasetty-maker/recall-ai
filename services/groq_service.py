
import os
from groq import Groq


def generate_reply(user_message, memory_context=""):

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing from .env")

    if not model:
        raise RuntimeError("GROQ_MODEL is missing from .env")

    client = Groq(api_key=api_key)

    system_prompt = """
You are RecallAI, an intelligent customer support assistant.

YOUR RESPONSIBILITIES:
1. Understand and solve customer problems.
2. Provide accurate, clear and helpful answers.
3. Use relevant customer memories when available.
4. Never claim an action was completed unless confirmed.
5. Suggest human support when an issue cannot be resolved.

IMPORTANT MEMORY RULES:

- Read the previous customer memories carefully.
- Identify the customer's preferred support language.
- If a preferred language is explicitly recorded, ALWAYS respond in that language.
- If the customer prefers Telugu, respond in natural Telugu.
- If the customer prefers Hindi, respond in natural Hindi.
- If the customer prefers English, respond in English.
- Do not ask the customer to repeat information already available in memory.
- Use previous support history when relevant.
- Do not treat uncertain information as verified facts.
- Current explicit customer instructions override older preferences.

Be concise, respectful and professional.
"""

    if memory_context and memory_context.strip():

        system_prompt += f"""

PREVIOUS CUSTOMER MEMORIES:

{memory_context}

Use these memories to personalize your response.
Prioritize the customer's explicitly recorded language preference.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_message
            }
        ],
        temperature=0.3,
        max_tokens=700
    )

    return response.choices[0].message.content
