import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env file
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Please set it in your .env file or environment variables."
    )

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": "Reply with: Groq API is working."}
        ],
        max_completion_tokens=100,
    )
    print(response.choices[0].message.content)
except Exception as e:
    print(f"Groq API error: {type(e).__name__}: {e}")