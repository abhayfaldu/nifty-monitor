import pandas as pd
import streamlit as st

from app import (
    REFRESH_INTERVAL_SECONDS,
    fetch_snapshot,
    initialize_session,
    log,
)

st.set_page_config(
    page_title="NIFTY Option Chain",
    page_icon="📈",
    layout="wide",
)

if "session_ready" not in st.session_state:
    initialize_session()
    st.session_state.session_ready = True

st.title("NIFTY Option Chain — Top Volume")
st.caption(
    f"Auto-refreshes every {REFRESH_INTERVAL_SECONDS} seconds "
    "(same interval as the CLI app)."
)

st.markdown(
    f'<meta http-equiv="refresh" content="{REFRESH_INTERVAL_SECONDS}">',
    unsafe_allow_html=True,
)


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
