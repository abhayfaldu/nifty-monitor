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
    layout="centered",
    initial_sidebar_state="collapsed",
)

CLOSED_UI_POLL_SECONDS = 60

MOBILE_CSS = """
<style>
    /* Stack metric and table columns on phones */
    @media (max-width: 768px) {
        div[data-testid="stHorizontalBlock"] {
            flex-direction: column !important;
            gap: 0.5rem;
        }
        div[data-testid="stHorizontalBlock"] > div {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }
        [data-testid="stMetric"] {
            padding: 0.25rem 0;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.35rem !important;
        }
        h1 {
            font-size: 1.45rem !important;
            line-height: 1.25 !important;
        }
        h3 {
            font-size: 1.05rem !important;
        }
        .stDataFrame {
            overflow-x: auto;
        }
        div[data-testid="stDataFrame"] > div {
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
        }
    }
    /* Comfortable tap target */
    div.stButton > button {
        width: 100%;
        min-height: 2.75rem;
    }
</style>
"""


def inject_mobile_styles():
    st.markdown(MOBILE_CSS, unsafe_allow_html=True)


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


def render_metrics(spot_price, expiry, refreshed_at):
    col_spot, col_expiry, col_time = st.columns(3)
    col_spot.metric("Spot", f"{spot_price:,.2f}")
    col_expiry.metric("Expiry", expiry)
    col_time.metric("Updated", refreshed_at)


def render_volume_tables(top_calls, top_puts):
    call_col, put_col = st.columns(2)

    with call_col:
        st.subheader("Top 3 calls")
        calls_df = rows_to_dataframe(top_calls)
        if calls_df.empty:
            st.info("No call volume data.")
        else:
            st.dataframe(
                calls_df,
                use_container_width=True,
                hide_index=True,
            )

    with put_col:
        st.subheader("Top 3 puts")
        puts_df = rows_to_dataframe(top_puts)
        if puts_df.empty:
            st.info("No put volume data.")
        else:
            st.dataframe(
                puts_df,
                use_container_width=True,
                hide_index=True,
            )


def render_closed_state():
    wait_seconds = seconds_until_market_open()
    refresh_in = min(CLOSED_UI_POLL_SECONDS, max(1, wait_seconds))

    st.markdown(
        f'<meta http-equiv="refresh" content="{refresh_in}">',
        unsafe_allow_html=True,
    )

    st.title("NIFTY Top Volume")
    st.warning("Market is closed")
    st.info(market_status_message())
    st.caption(
        f"Live data only {market_hours_label()}. "
        f"Checking again in {format_duration(refresh_in)}."
    )


def render_open_state():
    st.markdown(
        f'<meta http-equiv="refresh" content="{REFRESH_INTERVAL_SECONDS}">',
        unsafe_allow_html=True,
    )

    if "session_ready" not in st.session_state:
        initialize_session()
        st.session_state.session_ready = True

    st.title("NIFTY Top Volume")
    st.success(market_status_message())
    st.caption(
        f"Refreshes every {REFRESH_INTERVAL_SECONDS // 60} min "
        f"({market_hours_label()})."
    )

    try:
        with st.spinner("Fetching from NSE…"):
            snapshot = fetch_snapshot()

        refreshed_at = snapshot["refreshed_at"].strftime("%H:%M:%S")
        render_metrics(
            snapshot["spot_price"],
            snapshot["expiry"],
            refreshed_at,
        )
        st.divider()
        render_volume_tables(
            snapshot["top_calls"],
            snapshot["top_puts"],
        )

        if st.button("Refresh now", use_container_width=True):
            st.rerun()

    except Exception as e:
        log(f"UI ERROR: {str(e)}")
        st.error(f"Failed to load data: {e}")
        st.info("Try again shortly — NSE may rate-limit or block some hosts.")


inject_mobile_styles()

_ = now_market()

if is_market_open():
    render_open_state()
else:
    if "session_ready" in st.session_state:
        del st.session_state.session_ready
    render_closed_state()
