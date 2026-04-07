import pandas as pd
import time
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


df = pd.read_csv("aicte_colleges.csv")

df["Latitude"] = None
df["Longitude"] = None
df["Maps URL"] = None
df["Faculty Details"] = "NA"


driver = webdriver.Chrome()
driver.get("https://www.google.com/maps")


wait = WebDriverWait(driver, 20)

search_box = wait.until(
    EC.presence_of_element_located((By.ID, "searchboxinput"))
)


for index, row in df.iterrows():

    search_query = f"{row['Name']} {row['Address']} {row['District']} India"

    try:

        search_box.clear()
        search_box.send_keys(search_query)
        search_box.send_keys(Keys.ENTER)

        time.sleep(5)

        url = driver.current_url

        df.loc[index, "Maps URL"] = url

        match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)

        if match:
            lat = match.group(1)
            lon = match.group(2)

            df.loc[index, "Latitude"] = lat
            df.loc[index, "Longitude"] = lon

            print("Found:", row["Name"], lat, lon)

        else:
            print("Coordinates not found:", row["Name"])

    except Exception as e:

        print("Error:", row["Name"], e)

    time.sleep(4)


driver.quit()

df.to_csv("aicte_with_maps_coordinates.csv", index=False)

print("Completed.")