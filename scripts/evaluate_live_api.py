"""Fresh live-API evaluation for the public Tomato Ads demo database.

No response cache is read or written. Run:
    python scripts/evaluate_live_api.py
"""
import csv
import math
import time
import requests

API_URL = "https://tomato-ads-ai-analyst.onrender.com/api/ask"
OUTPUT = "reports/M6_live_api_evaluation.csv"
TOLERANCE = 0.02
CASES = [
    (1, "How many total raw ad clicks were recorded?", 804876),
    (2, "How many eligible ad clicks are there?", 804508),
    (3, "What is the total ad spend in INR across all raw clicks?", 7774394.02),
    (4, "What is the total eligible ad spend in INR?", 7770833.48),
    (5, "How many total ad impressions are there?", 35090638),
    (6, "How many delivered orders were attributed to ads within seven days?", 50726),
    (7, "How many cancelled orders were attributed to ads within seven days?", 2120),
    (8, "How many payment-failed orders were attributed to ads within seven days?", 914),
    (9, "What is the total seven-day attributed revenue from delivered ad orders in INR?", 29247342),
    (10, "What is the click-through rate as a percentage using eligible clicks and impressions?", 2.2926570899),
    (11, "What is the seven-day attributed ROAS using eligible ad spend?", 3.763732),
    (12, "How many restaurants are there in the restaurant dimension?", 1080),
    (13, "How many restaurants have Boost campaigns?", 411),
    (14, "How many distinct cities are represented in the restaurant data?", 9),
    (15, "How many distinct restaurant cuisines are represented?", 8),
    (16, "What is the seven-day click conversion rate as a percentage?", 6.66),
    (17, "What is the average order value of delivered seven-day attributed orders in INR?", 576.57),
    (18, "How many total orders were attributed to ads within seven days, regardless of order status?", 53760),
    (19, "How many raw ad clicks were not eligible for attribution?", 368),
    (20, "What is the total ad spend across all raw clicks, in rupees?", 7774394.02),
]

def main():
    print("TOMATO ADS — FRESH LIVE API EVALUATION (NO CACHE)")
    print(f"Endpoint: {API_URL}")
    print(f"Tests: {len(CASES)} | Tolerance: ±{TOLERANCE}")
    rows = []
    passed = 0
    for test_id, question, expected in CASES:
        print(f"\n[{test_id:02d}/20] {question}")
        try:
            response = requests.post(
                API_URL,
                json={"question": question},
                timeout=180,
            )
            response.raise_for_status()
            payload = response.json()
            raw_value = payload.get("value")
            actual = float(raw_value) if raw_value is not None else None
            ok = actual is not None and math.isfinite(actual) and abs(actual - expected) <= TOLERANCE
            status = "PASS" if ok else "FAIL"
            if ok:
                passed += 1
            print(f"{status} | expected={expected} | actual={actual}")
            if not ok:
                print("Answer:", payload.get("answer", ""))
                print("SQL:", payload.get("sql", ""))
            rows.append({
                "id": test_id, "question": question, "expected": expected,
                "actual": actual, "status": status,
                "sql": payload.get("sql", ""), "answer": payload.get("answer", ""),
                "http_status": response.status_code, "error": "",
            })
        except Exception as exc:
            print(f"ERROR | {exc}")
            rows.append({
                "id": test_id, "question": question, "expected": expected,
                "actual": "", "status": "ERROR", "sql": "", "answer": "",
                "http_status": "", "error": str(exc),
            })
        time.sleep(1)

    with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("\n" + "=" * 60)
    print(f"LIVE API SCORE: {passed}/{len(CASES)} ({passed / len(CASES) * 100:.1f}%)")
    print(f"Results saved to: {OUTPUT}")
    print("This score reflects fresh HTTP requests to the deployed API; it is not a cached/local evaluation.")

if __name__ == "__main__":
    main()
