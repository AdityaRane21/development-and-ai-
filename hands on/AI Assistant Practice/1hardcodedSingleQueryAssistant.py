# using local ollama model 
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:11434/v1",
    api_key="ollama"
)

print("Sending request to Ollama...")

try:
    response = client.chat.completions.create(
        model="qwen3:4b",
        messages=[
            {"role": "user", "content": "Hello LLM! Explain AI in simple words."}
        ]
    )

    print("\nLLM Response:")
    print(response.choices[0].message.content)

except Exception as e:
    print("Error:", e)
