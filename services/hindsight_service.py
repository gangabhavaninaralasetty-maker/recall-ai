
import os
from functools import lru_cache

from hindsight_client import Hindsight


@lru_cache(maxsize=1)
def get_hindsight_client():
    api_key = os.getenv("HINDSIGHT_API_KEY")
    base_url = os.getenv(
        "HINDSIGHT_BASE_URL",
        "https://api.hindsight.ai"
    )

    if not api_key:
        raise RuntimeError(
            "HINDSIGHT_API_KEY is missing from .env"
        )

    return Hindsight(
        base_url=base_url,
        api_key=api_key
    )


def get_customer_bank_id(user_id):
    return f"recallai-customer-{user_id}"


def create_customer_bank(user_id):
    client = get_hindsight_client()
    bank_id = get_customer_bank_id(user_id)

    try:
        client.create_bank(
            bank_id=bank_id,
            name=f"RecallAI Customer {user_id}",
            background=(
                "Long-term customer support memory. "
                "Store useful support history, customer preferences, "
                "reported issues, and confirmed resolutions. "
                "Do not store passwords, payment card details, "
                "API keys, or other secrets."
            )
        )
    except Exception as error:
        # A conflict means this customer's bank already exists.
        if getattr(error, "status_code", None) != 409:
            raise

    return bank_id


def retain_customer_memory(user_id, content, ticket_id=None):
    client = get_hindsight_client()
    bank_id = get_customer_bank_id(user_id)

    client.retain(
        bank_id=bank_id,
        content=content,
        context="RecallAI customer support conversation",
        metadata={
            "ticket_id": str(ticket_id) if ticket_id else ""
        }
    )


def recall_customer_memory(user_id, query):
    client = get_hindsight_client()
    bank_id = get_customer_bank_id(user_id)

    result = client.recall(
        bank_id=bank_id,
        query=query
    )

    return "\n".join(
        memory.text for memory in result.results
    )


def reflect_customer_memory(user_id, query):
    client = get_hindsight_client()
    bank_id = get_customer_bank_id(user_id)

    result = client.reflect(
        bank_id=bank_id,
        query=query,
        budget="low"
    )

    return result.text
def close_hindsight_client():
    client = get_hindsight_client()

    try:
        client.close()
    finally:
        get_hindsight_client.cache_clear()