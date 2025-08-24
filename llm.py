from groq import Groq
import os

def ask_llm(task: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set")
    
    client = Groq(api_key=api_key)
    resp = client.chat.completions.create(
        model="llama3-70b-8192",  # very good at coding
        messages=[
            {"role": "system", "content": "You are an AI coding assistant."},
            {"role": "user", "content": task}
        ]
    )
    return resp.choices[0].message.content
