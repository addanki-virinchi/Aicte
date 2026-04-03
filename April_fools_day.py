import requests
import pandas as pd
import time
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ─────────────────────────────────────────────
# STEP 1: Fetch AICTE college data from API
# ─────────────────────────────────────────────

print("Fetching AICTE data...")

url = "https://facilities.aicte-india.org/dashboard/pages/php/approvedinstituteserver.php"

params = {
    "method": "fetchdata",
    "year": "2025-2026",
    "program": "1",
    "level": "1",
    "institutiontype": "1",
    "Women": "1",
    "Minority": "1",
    "state": "Arunachal Pradesh",
    "course": "1"
}

response = requests.get(url, params=params)
data = response.json()

columns = [
    "Aicte ID",
    "Name",
    "Address",
    "District",
    "Institution Type",
    "Women",
    "Minority",
    "Course Details"
]

df = pd.DataFrame(data, columns=columns)
df["Faculty Details"] = "NA"
df["Latitude"] = None
df["Longitude"] = None
df["Maps URL"] = None

print(f"Fetched {len(df)} colleges.")

# ─────────────────────────────────────────────
# STEP 2: Geocode via Google Maps (Selenium)
# ─────────────────────────────────────────────

driver = webdriver.Chrome()
driver.get("https://www.google.com/maps")

wait = WebDriverWait(driver, 20)

# FIX: The search box uses name="q", NOT id="searchboxinput"
# Waiting for the input field with name="q" inside the maps search form
search_box = wait.until(
    EC.presence_of_element_located((By.NAME, "q"))
)

for index, row in df.iterrows():
    search_query = f"{row['Name']} {row['Address']} {row['District']} India"

    try:
        # Re-locate the search box each iteration to avoid stale element errors
        search_box = wait.until(
            EC.element_to_be_clickable((By.NAME, "q"))
        )

        search_box.click()
        search_box.clear()
        search_box.send_keys(search_query)
        search_box.send_keys(Keys.ENTER)

        time.sleep(5)  # Wait for Maps to load and URL to update

        url_current = driver.current_url
        df.loc[index, "Maps URL"] = url_current

        # Extract coordinates from URL pattern: @lat,lon
        match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url_current)

        if match:
            lat = match.group(1)
            lon = match.group(2)
            df.loc[index, "Latitude"] = lat
            df.loc[index, "Longitude"] = lon
            print(f"[{index+1}/{len(df)}] Found: {row['Name']} → {lat}, {lon}")
        else:
            print(f"[{index+1}/{len(df)}] Coordinates not found in URL: {row['Name']}")

    except Exception as e:
        print(f"[{index+1}/{len(df)}] Error for {row['Name']}: {e}")

    time.sleep(3)  # Polite delay between requests

driver.quit()

# ─────────────────────────────────────────────
# STEP 3: Save final output
# ─────────────────────────────────────────────

output_columns = [
    "Aicte ID",
    "Name",
    "Address",
    "District",
    "Institution Type",
    "Women",
    "Minority",
    "Course Details",
    "Faculty Details",
    "Latitude",
    "Longitude",
    "Maps URL"
]

df = df[output_columns]
df.to_csv("aicte_with_coordinates.csv", index=False)
print("\nCompleted. Saved to aicte_with_coordinates.csv")