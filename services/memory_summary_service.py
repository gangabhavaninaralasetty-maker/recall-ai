
from services.groq_service import generate_reply


def generate_memory_summary(conversation_text):

    if not conversation_text.strip():
        return ""

    prompt = f"""
Analyze this customer support conversation.

Create a concise structured summary containing:

1. Customer preferences
2. Main issue
3. Important details
4. Troubleshooting steps already suggested
5. Confirmed resolution, if any
6. Pending actions

Rules:
- Preserve the customer's explicitly stated preferences.
- Never invent information.
- Do not describe an issue as resolved unless confirmed.
- Exclude passwords, OTPs, payment details and secrets.
- Use clear, concise language.

Conversation:
{conversation_text}

Return only the summary.
"""

    return generate_reply(prompt)
