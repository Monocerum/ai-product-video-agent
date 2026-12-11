import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing.")

if not model:
    raise ValueError("GEMINI_MODEL is missing.")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model=model,
    contents="Describe the role of an AI agent in video editing."
)

print(response.text)