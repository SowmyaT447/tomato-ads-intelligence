
from pathlib import Path
import tomllib
from groq import Groq

# Locate project and read the private API key
PROJECT_DIR = Path(__file__).resolve().parent.parent
SECRETS_PATH = PROJECT_DIR / ".streamlit" / "secrets.toml"

with open(SECRETS_PATH, "rb") as file:
    secrets = tomllib.load(file)

api_key = secrets.get("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from secrets.toml")

# Connect to Groq
client = Groq(api_key=api_key)

# Send a test message
response = client.chat.completions.create(
    messages=[
        {
            "role": "user",
            "content": "Reply exactly: Tomato Ads AI connection successful."
        }
    ],
    model="openai/gpt-oss-120b",
    temperature=0,
    max_completion_tokens=50
)

print("GROQ CONNECTION SUCCESSFUL!")
print(response.choices[0].message.content)
