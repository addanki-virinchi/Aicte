import requests
import pandas as pd
import time
from geopy.geocoders import Nominatim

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

geolocator = Nominatim(user_agent="aicte_locator")

latitudes = []
longitudes = []

for index, row in df.iterrows():

    # Use simplified address
    address = f"{row['Name']}, {row['District']}, Arunachal Pradesh, India"

    try:
        location = geolocator.geocode(address, timeout=10)

        if location:
            latitudes.append(location.latitude)
            longitudes.append(location.longitude)
            print("Found:", row["Name"])
        else:
            latitudes.append(None)
            longitudes.append(None)
            print("Not Found:", row["Name"])

    except:
        latitudes.append(None)
        longitudes.append(None)

    time.sleep(1)

df["Latitude"] = latitudes
df["Longitude"] = longitudes

df.to_csv("aicte_with_coordinates.csv", index=False)

print("Done")