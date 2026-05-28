import requests
import time
from datetime import datetime

from market_hours import (
    is_market_open,
    market_hours_label,
    market_status_message,
    sleep_until_market_open,
)

BASE_URL = "https://www.nseindia.com"

BASE_API_URL = (
    "https://www.nseindia.com/api/option-chain-v3"
    "?type=Indices&symbol=NIFTY"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:150.0) "
        "Gecko/20100101 Firefox/150.0"
    ),
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain",
    "Connection": "keep-alive",
}

EXPIRIES = [
    "12-May-2026",
    "19-May-2026",
    "26-May-2026",
    "02-Jun-2026",
]

# CHANGE THIS AS NEEDED
REFRESH_INTERVAL_SECONDS = 3 * 60

session = requests.Session()

def log(message):

    current_time = datetime.now().strftime("%H:%M:%S")

    print(f"[{current_time}] {message}", flush=True)

def get_working_expiry():

    for expiry in EXPIRIES:

        log(f"Trying expiry: {expiry}")

        api_url = (
            "https://www.nseindia.com/api/option-chain-v3"
            f"?type=Indices&symbol=NIFTY&expiry={expiry}"
        )

        try:

            response = session.get(
                api_url,
                headers=HEADERS,
                timeout=30
            )

            data = response.json()

            if (
                "records" in data and
                data["records"].get("data")
            ):

                log(f"Working expiry found: {expiry}")

                return expiry, data

        except Exception as e:

            log(f"Failed expiry {expiry}: {str(e)}")

    raise Exception("No working expiry found")

def initialize_session():

    log("Initializing NSE session...")

    try:

        response = session.get(
            BASE_URL,
            headers=HEADERS,
            timeout=30
        )

        log(f"Home page status: {response.status_code}")

    except Exception as e:

        log(f"Session init failed: {str(e)}")


def fetch_json(url):

    response = session.get(
        url,
        headers=HEADERS,
        timeout=30
    )

    log(f"API status: {response.status_code}")

    return response.json()


def get_nearest_expiry():

    log("Fetching available expiry dates...")

    data = fetch_json(BASE_API_URL)

    if "records" not in data:

        raise Exception(
            f"Invalid response while fetching expiries: {data}"
        )

    expiry_dates = data["records"].get("expiryDates", [])

    if not expiry_dates:

        raise Exception("No expiry dates found")

    nearest_expiry = expiry_dates[0]

    log(f"Nearest expiry: {nearest_expiry}")

    return nearest_expiry


def build_expiry_url(expiry):

    return (
        f"{BASE_API_URL}"
        f"&expiry={expiry}"
    )


def fetch_option_chain_data():

    nearest_expiry = get_nearest_expiry()

    api_url = build_expiry_url(nearest_expiry)

    log(f"Fetching option chain for expiry: {nearest_expiry}")

    data = fetch_json(api_url)

    return data


def extract_volume_data(records):

    call_volume_data = []
    put_volume_data = []

    for item in records:

        strike = item.get("strikePrice", 0)

        ce = item.get("CE", {})
        pe = item.get("PE", {})

        call_volume_data.append({
            "strike": strike,
            "volume": ce.get("totalTradedVolume", 0),
            "oi": ce.get("openInterest", 0),
            "ltp": ce.get("lastPrice", 0),
            "change_oi": ce.get("changeinOpenInterest", 0),
        })

        put_volume_data.append({
            "strike": strike,
            "volume": pe.get("totalTradedVolume", 0),
            "oi": pe.get("openInterest", 0),
            "ltp": pe.get("lastPrice", 0),
            "change_oi": pe.get("changeinOpenInterest", 0),
        })

    return call_volume_data, put_volume_data


def get_top_3_by_volume(data):

    filtered = [
        item for item in data
        if item["volume"] > 0
    ]

    return sorted(
        filtered,
        key=lambda x: x["volume"],
        reverse=True
    )[:3]


def print_section_title(title):

    print("\n" + "=" * 80)

    print(title)

    print("=" * 80)


def print_rows(rows):

    if not rows:

        print("NO DATA")

        return

    for row in rows:

        print(
            f"Strike: {row['strike']} | "
            f"Volume: {row['volume']} | "
            f"OI: {row['oi']} | "
            f"Change OI: {row['change_oi']} | "
            f"LTP: {row['ltp']}"
        )


def display_results(
    top_calls,
    top_puts,
    spot_price,
    expiry
):

    print("\n\n")
    print("#" * 80)

    print(
        f"REFRESH TIME: "
        f"{datetime.now().strftime('%H:%M:%S')}"
    )

    print("#" * 80)

    print_section_title(
        f"NIFTY OPTION CHAIN | "
        f"SPOT PRICE: {spot_price} | "
        f"EXPIRY: {expiry}"
    )

    print_section_title("TOP 3 CALL VOLUME")

    print_rows(top_calls)

    print_section_title("TOP 3 PUT VOLUME")

    print_rows(top_puts)


def fetch_snapshot():

    expiry, data = get_working_expiry()

    records = data["records"]["data"]

    spot_price = data["records"].get(
        "underlyingValue",
        0
    )

    call_volume_data, put_volume_data = extract_volume_data(records)

    return {
        "expiry": expiry,
        "spot_price": spot_price,
        "top_calls": get_top_3_by_volume(call_volume_data),
        "top_puts": get_top_3_by_volume(put_volume_data),
        "refreshed_at": datetime.now(),
    }


def process_option_chain():

    snapshot = fetch_snapshot()

    display_results(
        top_calls=snapshot["top_calls"],
        top_puts=snapshot["top_puts"],
        spot_price=snapshot["spot_price"],
        expiry=snapshot["expiry"],
    )


def countdown(seconds):

    while seconds > 0:

        if not is_market_open():

            log("Market closed — stopping countdown until next session.")

            return

        mins, secs = divmod(seconds, 60)

        timer = f"{mins:02d}:{secs:02d}"

        print(
            f"\rNext refresh in: {timer}",
            end="",
            flush=True
        )

        time.sleep(1)

        seconds -= 1

    print()


def main():

    log(
        f"Scheduler active: refresh only during "
        f"{market_hours_label()}."
    )

    while True:

        if not is_market_open():

            sleep_until_market_open(log_fn=log)

            log("Market open — starting session.")

            initialize_session()

            continue

        try:

            process_option_chain()

        except Exception as e:

            log(f"ERROR: {str(e)}")

        if not is_market_open():

            log("Market session ended for today.")

            continue

        countdown(REFRESH_INTERVAL_SECONDS)


if __name__ == "__main__":

    main()
