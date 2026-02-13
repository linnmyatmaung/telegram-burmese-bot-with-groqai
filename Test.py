from groq import Groq
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

completion = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "user",
            "content": "Say hello in Burmese."
        }
    ],
    temperature=1,
    max_tokens=1024,   # ⚠ use max_tokens (not max_completion_tokens)
    top_p=1,
    stream=True
)

# Stream response
for chunk in completion:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
