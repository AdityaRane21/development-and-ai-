from openai import OpenAI
from dotenv import load_dotenv
from tools2 import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import os
import json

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
messages = [
    {
        "role": "system",
        "content": "Act like a very humble agent and always respond in under 20 words."
    }
]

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

        # First LLM call: decide whether tools are needed
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS
        )

        msg = response.choices[0].message

        if msg.tool_calls:
            # Maintain assistant tool-call history
            messages.append(msg)

            # Execute each requested tool
            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(
                    tool_call.function.arguments or "{}"
                )

                fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
                result = fn(**func_args)

                # Append tool result
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })

            # Second LLM call: generate the final answer
            response = client.chat.completions.create(
                model=model,
                messages=messages
            )

            msg = response.choices[0].message

        # Save and display the assistant's response
        assistant_reply = msg.content or "I'm sorry, I couldn't generate a response."

        messages.append({
            "role": "assistant",
            "content": assistant_reply
        })

        print("Assistant:", assistant_reply)

    except Exception as e:
        print(f"Error communicating with Ollama: {e}")

        # Remove the unanswered user message
        messages.pop()
