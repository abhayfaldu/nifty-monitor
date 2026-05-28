# NIFTY option chain — top volume monitor

Fetches NSE NIFTY option chain data and shows the top 3 call/put strikes by volume.

- **Hours:** Mon–Fri, 9:00 AM–4:00 PM IST
- **UI:** Streamlit dashboard (mobile-friendly)
- **CLI:** `uv run python app.py`

## Run locally

```bash
uv sync
uv run streamlit run ui.py
```

Open http://localhost:8501

## Deploy free — one link ($0)

See **[DEPLOY.md](./DEPLOY.md)**:

1. **Streamlit Cloud** — easiest, `https://your-app.streamlit.app`
2. **Hugging Face Spaces** — free backup if Streamlit is blocked by NSE

No VPS, domain, or credit card required.
