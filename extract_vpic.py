import requests
import json
import time

OUTPUT_FILE = "nhtsa_vehicles.ndjson"
START_YEAR = 1981
END_YEAR = 2025  # You can adjust this as needed
MAX_RECORDS = 5000

def get_makes_for_year(year):
    url = f"https://vpic.nhtsa.dot.gov/api/vehicles/GetMakesForVehicleType/car?format=json"
    resp = requests.get(url)
    if resp.status_code == 200:
        return [make['MakeName'] for make in resp.json()['Results']]
    return []

def get_models_for_make_year(make, year):
    url = f"https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMakeYear/make/{make}/modelyear/{year}?format=json"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        try:
            data = resp.json()
            return data.get('Results', [])
        except Exception as json_err:
            print(f"JSON decode error for {make} {year}: {json_err} | Response: {resp.text[:200]}")
            return []
    except requests.RequestException as req_err:
        print(f"Request error for {make} {year}: {req_err}")
        return []

def main():
    records = []
    for year in range(START_YEAR, END_YEAR + 1):
        makes = get_makes_for_year(year)
        for make in makes:
            models = get_models_for_make_year(make, year)
            for model in models:
                record = {
                    "year": year,
                    "make": make,
                    "model": model.get('Model_Name', '')
                }
                records.append(record)
                
                if len(records) % 100 == 0:
                    print(f"Collected {len(records)} records so far...")

                if len(records) >= MAX_RECORDS:
                    break
            if len(records) >= MAX_RECORDS:
                break
        if len(records) >= MAX_RECORDS:
            break
        time.sleep(0.5)  # Be polite to the API

    # Write to NDJSON file
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    print(f"Saved {len(records)} records to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()