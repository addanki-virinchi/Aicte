import requests
import pandas as pd
import time
import re

API_URL = "https://facilities.aicte-india.org/dashboard/pages/php/approvedcourse.php"
INPUT_FILE = "aicte_with_coordinates.csv"
OUTPUT_FILE = "aicte_with_coordinates_with_intake.csv"
YEAR = "2025-2026"
COURSE = "1"


def _parse_int(value) -> int:
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if not text:
        return 0
    # Remove commas and non-digit characters except dot
    text = text.replace(",", "")
    m = re.match(r"^-?\d+(?:\.\d+)?$", text)
    if m:
        return int(float(text))
    # Fallback: extract first integer sequence
    m = re.search(r"-?\d+", text)
    return int(m.group(0)) if m else 0


def _sum_intake_rows(data) -> int:
    if not isinstance(data, list):
        return 0
    total = 0
    for row in data:
        if isinstance(row, (list, tuple)) and len(row) > 10:
            total += _parse_int(row[10])
    return total


def fetch_total_intake(course_details: str) -> int:
    if course_details is None:
        return 0
    course_details = str(course_details).strip()
    if not course_details:
        return 0

    # First try: match the API format with slashes
    params = {
        "method": "fetchdata",
        "aicteid": f"/{course_details}/",
        "course": f"/{COURSE}/",
        "year": f"/{YEAR}/",
    }
    try:
        resp = requests.get(API_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        total = _sum_intake_rows(data)
        if total > 0 or isinstance(data, list):
            return total
    except Exception:
        pass

    # Fallback: try without slashes
    params = {
        "method": "fetchdata",
        "aicteid": course_details,
        "course": COURSE,
        "year": YEAR,
    }
    try:
        resp = requests.get(API_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return _sum_intake_rows(data)
    except Exception:
        return 0


def main():
    df = pd.read_csv(INPUT_FILE)
    totals = []
    cache = {}

    for i, course_details in enumerate(df["Course Details"].tolist(), start=1):
        if course_details in cache:
            total = cache[course_details]
        else:
            total = fetch_total_intake(course_details)
            cache[course_details] = total
            time.sleep(0.2)
        totals.append(total)

        if i % 50 == 0 or i == len(df):
            print(f"Processed {i}/{len(df)} rows")

    df["total intake"] = totals
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {len(df)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
