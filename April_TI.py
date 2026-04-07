import requests
import pandas as pd
import time
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ─────────────────────────────────────────────
# All Indian states/UTs from AICTE dropdown
# ─────────────────────────────────────────────

STATES = [
    # "Andaman and Nicobar Islands ",
    # "Andhra Pradesh ",
    "Arunachal Pradesh ",
    # "Assam ",
    # "Bihar ",
    # "Chandigarh ",
    # "Chhattisgarh ",
    # "Dadra and Nagar Haveli ",
    # "Daman and Diu ",
    # "Delhi ",
    # "Goa ",
    # "Gujarat ",
    # "Haryana ",
    # "Himachal Pradesh ",
    # "Jammu and Kashmir ",
    # "Jharkhand ",
    # "Karnataka ",
    # "Kerala ",
    # "Madhya Pradesh ",
    # "Maharashtra ",
    # "Manipur ",
    # "Meghalaya ",
    # "Mizoram ",
    # "Nagaland ",
    # "Odisha ",
    # "Orissa ",
    # "Puducherry ",
    # "Punjab ",
    # "Rajasthan ",
    # "Sikkim ",
    # "Tamil Nadu ",
    # "Telangana ",
    # "Tripura ",
    # "Uttar Pradesh ",
    # "Uttarakhand ",
    # "West Bengal ",
]

AICTE_URL      = "https://facilities.aicte-india.org/dashboard/pages/php/approvedinstituteserver.php"
INTAKE_URL     = "https://facilities.aicte-india.org/dashboard/pages/php/approvedcourse.php"

COLUMNS = [
    "Aicte ID",
    "Name",
    "Address",
    "District",
    "Institution Type",
    "Women",
    "Minority",
    "Course Details"
]

OUTPUT_FILE = "aicte_all_states_with_coordinates.csv"

# ─────────────────────────────────────────────
# STEP 1: Fetch data for all states from AICTE
# ─────────────────────────────────────────────

def fetch_state_data(state: str) -> pd.DataFrame:
    params = {
        "method": "fetchdata",
        "year": "2025-2026",
        "program": "1",
        "level": "1",
        "institutiontype": "1",
        "Women": "1",
        "Minority": "1",
        "state": state,
        "course": "1"
    }
    try:
        response = requests.get(AICTE_URL, params=params, timeout=30)
        data = response.json()
        df = pd.DataFrame(data, columns=COLUMNS)
        df["State"] = state.strip()
        return df
    except Exception as e:
        print(f"  [!] Failed to fetch {state.strip()}: {e}")
        return pd.DataFrame(columns=COLUMNS + ["State"])


# ─────────────────────────────────────────────
# STEP 1b: Fetch total intake for one college
# ─────────────────────────────────────────────
def fetch_total_intake(aicte_id: str, max_retries: int = 4) -> int:
    """
    Calls the approvedcourse API using the Aicte ID,
    sums index-10 of every returned row, and returns the total intake.
    Retries up to max_retries times with exponential backoff on failure.
    Returns 0 if all attempts fail.
    """
    params = {
        "method": "fetchdata",
        "aicteid": f"/{aicte_id}/",
        "course": "/1/",
        "year": "/2025-2026/"
    }

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(INTAKE_URL, params=params, timeout=30)
            response.raise_for_status()
            rows = response.json()
            if not rows:
                return 0
            total = 0
            for row in rows:
                try:
                    total += int(row[10])
                except (IndexError, ValueError, TypeError):
                    pass
            return total

        except requests.exceptions.Timeout:
            wait = 2 ** attempt          # 2, 4, 8, 16 seconds
            print(f"    [!] Timeout for {aicte_id} (attempt {attempt}/{max_retries}) — retrying in {wait}s...")
            time.sleep(wait)

        except requests.exceptions.HTTPError as e:
            wait = 2 ** attempt
            print(f"    [!] HTTP error {e} for {aicte_id} (attempt {attempt}/{max_retries}) — retrying in {wait}s...")
            time.sleep(wait)

        except Exception as e:
            print(f"    [!] Intake fetch failed for {aicte_id} (attempt {attempt}/{max_retries}): {e}")
            if attempt < max_retries:
                wait = 2 ** attempt
                print(f"        Retrying in {wait}s...")
                time.sleep(wait)

    print(f"    [✗] All {max_retries} attempts exhausted for {aicte_id}. Defaulting to 0.")
    return 0

# def fetch_total_intake(aicte_id: str) -> int:
#     """
#     Calls the approvedcourse API using the Aicte ID,
#     sums index-10 of every returned row, and returns the total intake.
#     Returns 0 on any error.
#     """
#     params = {
#         "method": "fetchdata",
#         "aicteid": f"/{aicte_id}/",
#         "course": "/1/",
#         "year": "/2025-2026/"
#     }
#     try:
#         response = requests.get(INTAKE_URL, params=params, timeout=30)
#         rows = response.json()
#         if not rows:
#             return 0
#         total = 0
#         for row in rows:
#             try:
#                 total += int(row[10])
#             except (IndexError, ValueError, TypeError):
#                 pass
#         return total
#     except Exception as e:
#         print(f"    [!] Intake fetch failed for {aicte_id}: {e}")
#         return 0


# print("=" * 60)
# print("STEP 1: Fetching AICTE data for all states...")
# print("=" * 60)

# all_dfs = []
# for state in STATES:
#     print(f"  Fetching: {state.strip()}")
#     df_state = fetch_state_data(state)
#     print(f"  → {len(df_state)} colleges found")
#     all_dfs.append(df_state)
#     time.sleep(1)

# df = pd.concat(all_dfs, ignore_index=True)
# df.drop_duplicates(subset=["Aicte ID"], inplace=True)

# df["Faculty Details"] = "NA"
# df["Latitude"]        = None
# df["Longitude"]       = None
# df["Maps URL"]        = None
# df["Total Intake"]    = 0

# print(f"\nTotal unique colleges fetched: {len(df)}")

# # ─────────────────────────────────────────────
# # STEP 1c: Fetch total intake for every college
# # ─────────────────────────────────────────────

# print("\n" + "=" * 60)
# print("STEP 1c: Fetching total intake for each college...")
# print("=" * 60)

# for index, row in df.iterrows():
#     aicte_id = row["Aicte ID"]
#     intake = fetch_total_intake(aicte_id)
#     df.loc[index, "Total Intake"] = intake
#     print(f"  [{index+1}/{len(df)}] {row['Name']} → intake: {intake}")
#     time.sleep(0.5)   # be polite to the server

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def extract_coords(url: str):
    """Returns (lat, lon) or (None, None)."""
    match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
    if match:
        return match.group(1), match.group(2)
    return None, None


def is_search_listing(url: str) -> bool:
    """True when Maps shows a list of results instead of a single place."""
    return "/maps/search/" in url


def click_first_result(driver, wait) -> str:
    """
    Clicks the first place card in a Google Maps search listing.
    Returns the new URL after clicking, or the current URL if it fails.
    """
    # Primary selector — the clickable place card anchor
    try:
        first_card = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a.hfpxzc"))
        )
        first_card.click()
        time.sleep(5)
        return driver.current_url
    except Exception:
        pass

    # Fallback selector — any link inside the results feed
    try:
        feed_links = driver.find_elements(By.CSS_SELECTOR, "div[role='feed'] a")
        if feed_links:
            feed_links[0].click()
            time.sleep(5)
            return driver.current_url
    except Exception:
        pass

    return driver.current_url


# ─────────────────────────────────────────────
# STEP 2: Geocode via Google Maps (Selenium)
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 2: Geocoding via Google Maps...")
print("=" * 60)

driver = webdriver.Chrome()
driver.get("https://www.google.com/maps")

wait = WebDriverWait(driver, 20)
wait.until(EC.presence_of_element_located((By.NAME, "q")))

for index, row in df.iterrows():
    search_query = f"{row['Name']} {row['Address']} {row['District']} {row['State']} India"

    try:
        search_box = wait.until(EC.element_to_be_clickable((By.NAME, "q")))
        search_box.click()
        search_box.clear()
        search_box.send_keys(search_query)
        search_box.send_keys(Keys.ENTER)

        time.sleep(5)

        current_url = driver.current_url

        # ── Multiple results: click first card ───────────────────────
        if is_search_listing(current_url):
            print(f"  [{index+1}/{len(df)}] Search listing detected — clicking first result...")
            current_url = click_first_result(driver, wait)

        # ── Extract coordinates from final URL ───────────────────────
        df.loc[index, "Maps URL"] = current_url
        lat, lon = extract_coords(current_url)

        if lat and lon:
            df.loc[index, "Latitude"]  = lat
            df.loc[index, "Longitude"] = lon
            print(f"  [{index+1}/{len(df)}] ✓ {row['Name']} ({row['State'].strip()}) → {lat}, {lon}")
        else:
            print(f"  [{index+1}/{len(df)}] ✗ No coords: {row['Name']} ({row['State'].strip()})")

    except Exception as e:
        print(f"  [{index+1}/{len(df)}] Error: {row['Name']} → {e}")

    # Checkpoint save every 50 rows
    if (index + 1) % 50 == 0:
        df.to_csv(OUTPUT_FILE, index=False)
        print(f"  [checkpoint] Saved progress at row {index+1}")

    time.sleep(3)

driver.quit()

# ─────────────────────────────────────────────
# STEP 3: Save final output
# ─────────────────────────────────────────────

OUTPUT_COLUMNS = [
    "Aicte ID",
    "Name",
    "Address",
    "District",
    "State",
    "Institution Type",
    "Women",
    "Minority",
    "Course Details",
    "Faculty Details",
    "Total Intake",
    "Latitude",
    "Longitude",
    "Maps URL"
]

df = df[OUTPUT_COLUMNS]
df.to_csv(OUTPUT_FILE, index=False)

print("\n" + "=" * 60)
print(f"Done! Saved {len(df)} records to {OUTPUT_FILE}")
print("=" * 60)