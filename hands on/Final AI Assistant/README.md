# What is this?
A local AI agent built from scratch in Python. It talks to a model running on Ollama through the OpenAI-compatible API, so there is no paid key and no framework hiding the logic.
It remembers the conversation, follows a system prompt, streams its answers, and can use tools in several steps. It can also answer from your own documents (RAG): it searches a small knowledge base, answers only from what it finds, cites the source, and says so when the documents do not contain the answer.

# Features
	Feature	Details
🧠	Conversation memory	The full history is sent on every call, because the model itself has no memory
🎭	System prompt	Sets the agent's behavior and style
🔧	Tool calling	Tools are described with JSON schema and run by our own code
🔗	Chained tool calls	A loop with a step limit (MAX_STEPS = 5) so it can never run forever
📝	Required parameters	get_city_weather needs a city, declared in the schema
🛡️	Safe errors	Tool failures go back to the model as text, so the program does not crash
🪲	Debug trace	Grey step-by-step logs, switched on with DEBUG=True
⚡	Streaming responses	The reply is printed token by token as the model generates it, so you do not wait for the full answer
⏹️	Stop with Ctrl+C	Press Ctrl+C while the assistant is answering to stop the stream. The partial reply is kept in the history and you can ask the next question
🧵	Streamed tool calls	Tool requests arrive in small chunks while streaming. The code stitches them together, including several tool calls in one step
🚧	Step-limit fallback	If the model has not given a final answer after MAX_STEPS, you get a clear "could not finish" message instead of a hang
📚	Agentic RAG	The model decides when to call search_knowledge_base. Our code runs the search, so the model never touches the vector store
✂️	Chunking with metadata	Each document is split at blank lines, one section per chunk, with the heading kept inside. Every chunk carries source and chunk_id
💾	Saved vector store	Chunks are embedded once and saved to vector_store.json, so the next start loads instantly with no re-embedding
📎	Grounded answers with citations	Company answers come only from the retrieved text, with a source like (leave_policy.txt #3)

# How it works
The model never runs code. It only asks for a tool. Our Python code runs it, sends the result back, and the loop repeats until the model answers in plain text.
The 4-step loop in words:
We send the conversation plus the list of tools to the model.
The model replies with a request such as get_city_weather(city="Bangalore"), not an answer.
Our code runs the real function and sends the result back with the tool role.
The model reads the result and either asks for another tool or writes the final answer.
This repeats up to MAX_STEPS times per question.

<img width="1492" height="412" alt="image" src="https://github.com/user-attachments/assets/1c5ac00d-7a50-4d2d-9793-bbc4ad0c9ea8" />

Streaming: each call to the model is made with stream=True. Text is printed as soon as it arrives, while any tool request is collected piece by piece and run only after the stream ends.
This repeats up to MAX_STEPS times per question.

Streaming: each call to the model is made with stream=True. Text is printed as soon as it arrives, while any tool request is collected piece by piece and run only after the stream ends.
