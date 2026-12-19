
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from services.hindsight_service import (
    create_customer_bank,
    retain_customer_memory,
    recall_customer_memory,
    close_hindsight_client
)

CUSTOMER_A = 999991
CUSTOMER_B = 999992

try:
    create_customer_bank(CUSTOMER_A)
    create_customer_bank(CUSTOMER_B)

    retain_customer_memory(
        CUSTOMER_A,
        "TEST: Customer A prefers Telugu explanations."
    )

    retain_customer_memory(
        CUSTOMER_B,
        "TEST: Customer B prefers Hindi explanations."
    )

    memory_a = recall_customer_memory(
        CUSTOMER_A,
        "What language does the customer prefer?"
    )

    memory_b = recall_customer_memory(
        CUSTOMER_B,
        "What language does the customer prefer?"
    )

    print("\nCUSTOMER A MEMORY:")
    print(memory_a)

    print("\nCUSTOMER B MEMORY:")
    print(memory_b)

    if (
        "Telugu" in memory_a
        and "Hindi" not in memory_a
        and "Hindi" in memory_b
        and "Telugu" not in memory_b
    ):
        print("\nPASS: Customer memory isolation verified.")
    else:
        print("\nCHECK: Memory isolation needs investigation.")

except Exception as error:
    print("Test failed:", error)

finally:
    close_hindsight_client()
