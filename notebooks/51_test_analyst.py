
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from api.analyst import ask_analyst

question = "How many eligible ad clicks are there?"

print("\nQUESTION:")
print(question)

result = ask_analyst(question)

print("\nAI ANSWER:")
print(result["answer"])

print("\nHEADLINE VALUE:")
print(result["value"])

print("\nSQL GENERATED:")
print(result["sql"])
