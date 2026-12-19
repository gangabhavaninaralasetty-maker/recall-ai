
import os
import sys
import time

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

TEST_USER_ID = 999999

try:
    print("\nCreating test memory bank...")
    bank_id = create_customer_bank(TEST_USER_ID)
    print("Bank:", bank_id)

    print("\nRetaining customer information...")

    retain_customer_memory(
        TEST_USER_ID,
        "TEST: This customer prefers receiving account support "
        "instructions in simple English."
    )

    print("Memory retained successfully!")

    time.sleep(3)

    print("\nRecalling customer information...")

    memories = recall_customer_memory(
        TEST_USER_ID,
        "What language style does this customer prefer?"
    )

    print("\nRetrieved memories:")
    print(memories)

except Exception as error:
    print("\nHindsight memory test failed.")
    print("Error:", error)

finally:
    close_hindsight_client()
    print("\nHindsight client closed.")
