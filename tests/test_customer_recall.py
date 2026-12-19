import os
import sys
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from services.hindsight_service import (
    create_customer_bank,
    retain_customer_memory,
    recall_customer_memory
)

user_id = 1

print("Hindsight API key loaded:", bool(os.getenv("HINDSIGHT_API_KEY")))

create_customer_bank(user_id)

print("\nSaving customer preference...")

retain_customer_memory(
    user_id=user_id,
    content="The customer prefers Telugu as their support language.",
    ticket_id=None
)

print("Memory saved.")

print("\nRetrieving customer preference...")

result = recall_customer_memory(
    user_id,
    "What language does this customer prefer for support?"
)

print("\nRetrieved memory:")
print(result if result else "NO MEMORY FOUND")
from services.hindsight_service import close_hindsight_client

close_hindsight_client()