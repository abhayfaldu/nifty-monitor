import requests
import json

BASE_URL = "https://www.nseindia.com"

API_URL = "https://www.nseindia.com/api/option-chain-v3?type=Indices&symbol=NIFTY&expiry=12-May-2026"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/136.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain",
    "Connection": "keep-alive",
}

session = requests.Session()

print("Getting cookies...")

home = session.get(
    BASE_URL,
    headers=headers,
    timeout=30
)

print("Home status:", home.status_code)

print("Calling API...")

response = session.get(
    API_URL,
    headers=headers,
    timeout=30
)

print("API status:", response.status_code)

print("\nRAW TEXT:\n")

print(response.text[:2000])

try:

    data = response.json()

    print("\nJSON SUCCESS\n")

    print(json.dumps(data, indent=2)[:5000])

except Exception as e:

    print("\nJSON FAILED")

    print(str(e))
