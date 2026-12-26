"""One-question live smoke test for complete nine-city AI analyst coverage.

Run after the Groq daily request quota has reset:
    python scripts/test_city_coverage.py

This test is separate from the 20 numeric M6 evaluation questions because it
checks a categorical list, not a single numeric headline value.
"""
import json
import requests

API_URL = "https://tomato-ads-ai-analyst.onrender.com/api/ask"
EXPECTED_CITIES = {
    "Ahmedabad", "Bengaluru", "Chennai", "Delhi", "Hyderabad",
    "Jaipur", "Kolkata", "Mumbai", "Pune",
}
QUESTION = "List all nine cities in the restaurant data and give the restaurant count for each city."

def main():
    response = requests.post(API_URL, json={"question": QUESTION}, timeout=180)
    print("HTTP status:", response.status_code)
    response.raise_for_status()
    payload = response.json()
    print("\nANSWER:\n", payload.get("answer", ""))
    print("\nVALUE:\n", payload.get("value"))
    print("\nSQL:\n", payload.get("sql", ""))
    text = json.dumps(payload, ensure_ascii=False).lower()
    missing = sorted(city for city in EXPECTED_CITIES if city.lower() not in text)
    print("\nExpected cities:", ", ".join(sorted(EXPECTED_CITIES)))
    if missing:
        print("FAIL — city names missing from response:", ", ".join(missing))
        raise SystemExit(1)
    if not payload.get("sql"):
        print("FAIL — no SQL returned")
        raise SystemExit(1)
    print("PASS — all nine city names appear in the live API response.")

if __name__ == "__main__":
    main()
