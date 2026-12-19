
import os
import sys

# Add RecallAI root directory to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from services.groq_service import generate_reply


try:
    print("\nTesting RecallAI Groq connection...\n")

    reply = generate_reply(
        "Hello! I need help with my customer support account."
    )

    print("Groq connection successful!")
    print("\nRecallAI response:")
    print(reply)

except Exception as error:
    print("\nGroq connection failed.")
    print("Error:", error)
