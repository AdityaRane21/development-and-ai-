# debugging or refactoring or debug logging
from openai import OpenAI
from dotenv import load_dotenv
from tools2 import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
from Utilities.utilities import log
import os
import json

load_dotenv()

base_url = os.getenv("BASE_URL")
api_key = os.getenv("API_KEY")
model = os.getenv("MODEL")

if not base_url or not api_key or not model:
    raise ValueError(
        "Missing BASE_URL, API_KEY, or MODEL in .env"
    )

client = OpenAI(
    base_url=base_url,
    api_key=api_key
)

SYSTEM_PROMPT = """
You are a helpful conversational AI assistant.
Keep answers under 20 words when possible.
Use tools whenever appropriate.
For weather questions:
- If the user names a city, use that city.
- If the user asks about their city but does not name it,
  call get_city_weather with city="Pune".
Never claim you know the user's actual device location.
"""

messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]

print("🤖 Conversational AI Assistant")
print("Default weather city: Pune")
print("Type 'exit' to stop.\n")

while True:
    user_input = input("\nYou: ").strip()

    if user_input.lower() in [
        "exit", "quit", "bye", "goodbye"
    ]:
        print("Assistant: Goodbye! Have a great day!")
        break

    if not user_input:
        continue

    messages.append({
        "role": "user",
        "content": user_input
    })

    try:
        print("Assistant is thinking...")

        # Chained tool-calling loop
        for step in range (5):  # Limit to 5 steps # max step5 
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS,
                temperature=0
            )

            msg = response.choices[0].message

            # Stop when no more tools are requested
            if not msg.tool_calls:
                break

            log(f"Step {step+1}: model requested {len(msg.tool_calls)} tool calls")

            # Preserve the assistant's tool-call message
            messages.append(
                msg.model_dump(exclude_none=True)
            )

            # Execute all requested tools
            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name

                try:
                    func_args = json.loads(
                        tool_call.function.arguments or "{}"
                    )

                    log(f"{func_name} called with arguments: {func_args}")
                    fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(
                        func_name
                    )

                    if fn is None:
                        result = f"Unknown tool: {func_name}"
                    else:
                        result = fn(**func_args)

                except Exception as tool_error:
                    result = f"Tool execution failed: {tool_error}"

                log(f"  -> Result: {result}")
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })

        # Display the final LLM response
        assistant_reply = (
            msg.content
            or "Sorry, I couldn't generate a response."
        )

        messages.append({
            "role": "assistant",
            "content": assistant_reply
        })

        print("Assistant:", assistant_reply)

    except Exception as e:
        print("Error communicating with Ollama:", e)

        # Remove the current unanswered user message
        if messages and messages[-1].get("role") == "user":
            messages.pop()
