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

    # Optional raw JSON preview
    print(json.dumps(data, indent=2)[:3000])

    # -----------------------------------------
    # OPTION CHAIN PROCESSING STARTS HERE
    # -----------------------------------------

    records = data["records"]["data"]

    call_volume_data = []
    put_volume_data = []

    for item in records:

        strike = item["strikePrice"]

        ce = item.get("CE", {})
        pe = item.get("PE", {})

        # CALL DATA
        call_volume_data.append({
            "strike": strike,
            "volume": ce.get("totalTradedVolume", 0),
            "oi": ce.get("openInterest", 0),
            "ltp": ce.get("lastPrice", 0),
        })

        # PUT DATA
        put_volume_data.append({
            "strike": strike,
            "volume": pe.get("totalTradedVolume", 0),
            "oi": pe.get("openInterest", 0),
            "ltp": pe.get("lastPrice", 0),
        })

    # -----------------------------------------
    # SORT BY VOLUME DESCENDING
    # -----------------------------------------

    top_calls = sorted(
        call_volume_data,
        key=lambda x: x["volume"],
        reverse=True
    )[:3]

    top_puts = sorted(
        put_volume_data,
        key=lambda x: x["volume"],
        reverse=True
    )[:3]

    # -----------------------------------------
    # PRINT RESULTS
    # -----------------------------------------

    print("\n")
    print("=" * 50)
    print("TOP 3 CALL VOLUME")
    print("=" * 50)

    for row in top_calls:

        print(
            f"Strike: {row['strike']} | "
            f"Volume: {row['volume']} | "
            f"OI: {row['oi']} | "
            f"LTP: {row['ltp']}"
        )

    print("\n")
    print("=" * 50)
    print("TOP 3 PUT VOLUME")
    print("=" * 50)

    for row in top_puts:

        print(
            f"Strike: {row['strike']} | "
            f"Volume: {row['volume']} | "
            f"OI: {row['oi']} | "
            f"LTP: {row['ltp']}"
        )

except Exception as e:

    print("\nJSON FAILED")

    print(str(e))
