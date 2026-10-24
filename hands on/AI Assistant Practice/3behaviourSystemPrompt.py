
# Conversational AI Assistant using Ollama and OpenAI API

from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

base_url = os.getenv("BASE_URL")
api_key = os.getenv("API_KEY")
model = os.getenv("MODEL")

if not base_url or not api_key or not model:
    raise ValueError("Missing BASE_URL, API_KEY, or MODEL in .env")

# Connect to Ollama
client = OpenAI(
    base_url=base_url,
    api_key=api_key
)

print("🤖 Conversational AI Assistant")
print("Type 'exit', 'quit', 'bye', or 'goodbye' to stop.\n")

# Store conversation history
messages = []

messages.append(
    {
        "role":"system",
        "content":"Act like a very humble agent and respond always under 20 words"
    }
)

while True:
    user_input = input("\nYou: ").strip()

    # Exit the conversation
    if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        print("Assistant: Goodbye! Have a great day!")
        break

    # Ignore empty input
    if not user_input:
        continue

    # Add the user's message to conversation history
    messages.append({
        "role": "user",
        "content": user_input
    })

    try:
        print("Assistant is thinking...")

        response = client.chat.completions.create(
            model=model,
            messages=messages
        )

        assistant_reply = response.choices[0].message.content

        print(f"\nAssistant: {assistant_reply}")

        # Save the assistant's reply for conversational context
        messages.append({
            "role": "assistant",
            "content": assistant_reply
        })

    except Exception as e:
        print(f"Error communicating with Ollama: {e}")

        # Remove the unanswered user message so history stays consistent
        messages.pop()
