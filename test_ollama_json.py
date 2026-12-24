
import ollama

response = ollama.chat(
    model="llama3.2:3b",
    messages=[
        {
            "role": "system",
            "content": """
            Return JSON only with this structure:
            {"detected_clauses": []}

            Do not return a JSON schema.
            """
        },
        {
            "role": "user",
            "content": """
            The agreement states that liability is unlimited.
            Identify this risk.
            """
        }
    ],
    format="json"
)

print("RESPONSE:", response.message.content)
print("DONE:", response.done_reason)
print("TOKENS:", response.eval_count)
