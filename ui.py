import pandas as pd
import streamlit as st

from app import (
    REFRESH_INTERVAL_SECONDS,
    fetch_snapshot,
    initialize_session,
    log,
)
from market_hours import (
    format_duration,
    is_market_open,
    market_hours_label,
    market_status_message,
    now_market,
    seconds_until_market_open,
)

st.set_page_config(
    page_title="NIFTY Option Chain",
    page_icon="📈",
    layout="wide",
)

CLOSED_UI_POLL_SECONDS = 60


def rows_to_dataframe(rows):
    if not rows:
        return pd.DataFrame(
            columns=["Strike", "Volume", "OI", "Change OI", "LTP"]
        )

    return pd.DataFrame(
        [
            {
                "Strike": row["strike"],
                "Volume": row["volume"],
                "OI": row["oi"],
                "Change OI": row["change_oi"],
                "LTP": row["ltp"],
            }
            for row in rows
        ]
    )


def render_closed_state():
    wait_seconds = seconds_until_market_open()
    refresh_in = min(CLOSED_UI_POLL_SECONDS, max(1, wait_seconds))

    st.markdown(
        f'<meta http-equiv="refresh" content="{refresh_in}">',
        unsafe_allow_html=True,
    )

    st.title("NIFTY Option Chain — Top Volume")
    st.warning("Market is closed")
    st.info(market_status_message())
    st.caption(
        f"Data fetching runs only during {market_hours_label()}. "
        f"This page checks again in {format_duration(refresh_in)}."
    )


def render_open_state():
    st.markdown(
        f'<meta http-equiv="refresh" content="{REFRESH_INTERVAL_SECONDS}">',
        unsafe_allow_html=True,
    )

    if "session_ready" not in st.session_state:
        initialize_session()
        st.session_state.session_ready = True

    st.title("NIFTY Option Chain — Top Volume")
    st.success(market_status_message())
    st.caption(
        f"Auto-refreshes every {REFRESH_INTERVAL_SECONDS} seconds "
        f"during {market_hours_label()}."
    )

    try:
        with st.spinner("Fetching option chain from NSE..."):
            snapshot = fetch_snapshot()

        refreshed_at = snapshot["refreshed_at"].strftime("%H:%M:%S")

        col_spot, col_expiry, col_time = st.columns(3)
        col_spot.metric("Spot price", f"{snapshot['spot_price']:,.2f}")
        col_expiry.metric("Expiry", snapshot["expiry"])
        col_time.metric("Last refresh", refreshed_at)

        call_col, put_col = st.columns(2)

        with call_col:
            st.subheader("Top 3 call volume")
            calls_df = rows_to_dataframe(snapshot["top_calls"])
            if calls_df.empty:
                st.info("No call volume data.")
            else:
                st.dataframe(
                    calls_df,
                    use_container_width=True,
                    hide_index=True,
                )

        with put_col:
            st.subheader("Top 3 put volume")
            puts_df = rows_to_dataframe(snapshot["top_puts"])
            if puts_df.empty:
                st.info("No put volume data.")
            else:
                st.dataframe(
                    puts_df,
                    use_container_width=True,
                    hide_index=True,
                )

        if st.button("Refresh now"):
            st.rerun()

    except Exception as e:
        log(f"UI ERROR: {str(e)}")
        st.error(f"Failed to load data: {e}")
        st.info("Try again in a moment — NSE sessions can be rate-limited.")


# Re-check market hours on every page load / auto-refresh
_ = now_market()

if is_market_open():
    render_open_state()
else:
    if "session_ready" in st.session_state:
        del st.session_state.session_ready
    render_closed_state()
