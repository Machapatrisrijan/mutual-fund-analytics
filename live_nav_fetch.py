import os
import requests
import pandas as pd

# Ensure raw data directory exists
RAW_DATA_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# Scheme codes specified in the task
SCHEMES = {
    "125497": "HDFC_Top_100_Direct",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip",
}

BASE_URL = "https://api.mfapi.in/mf/{}"


def fetch_and_save_nav(scheme_code: str, scheme_name: str):
    url = BASE_URL.format(scheme_code)
    print(f"Fetching data for {scheme_name} ({scheme_code})...")
    
    try:
        response = requests.get(url, timeout=45)
        response.raise_for_status()
        payload = response.json()
        
        if payload.get("status") != "SUCCESS" or "data" not in payload:
            print(f"  [Warning] Unexpected response format for {scheme_code}")
            return

        meta = payload.get("meta", {})
        nav_records = payload.get("data", [])

        # Convert NAV history list to DataFrame
        df = pd.DataFrame(nav_records)
        
        # Add metadata columns for easier downstream joins
        df["scheme_code"] = meta.get("scheme_code", scheme_code)
        df["scheme_name"] = meta.get("scheme_name", scheme_name)
        df["fund_house"] = meta.get("fund_house", "")
        df["scheme_type"] = meta.get("scheme_type", "")
        df["scheme_category"] = meta.get("scheme_category", "")

        # Save to data/raw/
        output_path = os.path.join(RAW_DATA_DIR, f"live_nav_{scheme_code}_{scheme_name}.csv")
        df.to_csv(output_path, index=False)
        print(f"  [Saved] {len(df)} rows -> {output_path}")

    except requests.exceptions.RequestException as e:
        print(f"  [Error] Failed to fetch {scheme_code}: {e}")


if __name__ == "__main__":
    for code, name in SCHEMES.items():
        fetch_and_save_nav(code, name)
    print("\nLive NAV fetch complete.")
