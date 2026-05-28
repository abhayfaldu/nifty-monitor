# Deploy for free — one link, $0

These options cost **nothing**: no VPS bill, no domain, no credit card (only a free GitHub account).

| Option | Cost | Your link | Sign-up |
|--------|------|-----------|---------|
| **1. Streamlit Cloud** (start here) | $0 | `https://your-app.streamlit.app` | GitHub only |
| **2. Hugging Face Spaces** (backup) | $0 | `https://huggingface.co/spaces/you/name` | GitHub or email |

Both give a single HTTPS link you can open on your phone.

---

## Before you deploy

1. **Push this project to a public GitHub repo** (both hosts need it for the free tier).

```bash
git add .
git commit -m "NIFTY monitor"
git remote add origin https://github.com/YOUR_USER/nifty-monitor.git
git push -u origin main
```

2. Repo must include: `ui.py`, `app.py`, `market_hours.py`, `requirements.txt`.

---

## Option 1 — Streamlit Community Cloud (recommended)

**Cost:** $0 forever for public apps. **No credit card.**

1. Open **[share.streamlit.io](https://share.streamlit.io)** and sign in with **GitHub**.
2. Click **New app**.
3. Fill in:
   - **Repository:** `YOUR_USER/nifty-monitor`
   - **Branch:** `main`
   - **Main file path:** `ui.py`
4. Click **Deploy** (takes 2–5 minutes).
5. Copy your app URL, e.g. `https://nifty-monitor.streamlit.app` — that is your **one link**.

### After deploy

- Bookmark the link on your phone.
- App only fetches data **Mon–Fri, 9:00 AM–4:00 PM IST** (built into the code).
- Outside those hours you see the “Market closed” screen (no extra cost).

### If data fails (“Failed to load data”)

NSE sometimes **blocks datacenter IPs**. Free cloud hosts share those IPs, so this can happen on Streamlit Cloud.

Try **Option 2** (Hugging Face). If both fail, the only $0 workaround is running on **your own computer** while it is on (see “Plan C” below).

---

## Option 2 — Hugging Face Spaces (free backup)

**Cost:** $0 on the free CPU tier. **No credit card.**

1. Open **[huggingface.co/new-space](https://huggingface.co/new-space)**.
2. Settings:
   - **Space name:** e.g. `nifty-monitor`
   - **License:** MIT (or any)
   - **Space SDK:** **Streamlit**
   - **Hardware:** **CPU basic** (free)
   - **Visibility:** Public (required for free hosting)
3. Choose **Create Space from this repo** and connect your GitHub repo,  
   **or** upload `ui.py`, `app.py`, `market_hours.py`, `requirements.txt` in the Space files tab.
4. If creating manually, add this at the **top** of the Space `README.md` (Hugging Face uses it as config):

```yaml
---
title: NIFTY Top Volume
emoji: 📈
colorFrom: blue
colorTo: green
sdk: streamlit
app_file: ui.py
---
```

5. Wait for the build. Your link:  
   `https://huggingface.co/spaces/YOUR_USERNAME/nifty-monitor`

Free Spaces may **sleep** when idle; the first open after sleep can take ~30–60 seconds to wake up.

---

## Plan C — $0 on your Mac (if cloud is blocked by NSE)

No hosting bill, but your Mac must be on and awake during market hours.

```bash
uv run streamlit run ui.py --server.address 0.0.0.0 --server.port 8501
```

**Same Wi‑Fi (phone):** `http://YOUR_MAC_IP:8501`  
(e.g. System Settings → Network → your IP)

**One public link without paying:** use a free tunnel (still $0):

- [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/) — free, no card for basic use
- [ngrok](https://ngrok.com) — free tier with a random URL each time unless you sign up

This is not “deployed to the cloud”; it is your laptop exposing the app.

---

## What we are **not** using (paid)

These were in an earlier draft but **cost money** (VPS, domain, etc.), so they are skipped for your “free only” requirement:

- DigitalOcean / AWS / Hetzner VPS
- Paid domains
- nginx on a rented server

The files under `deploy/` are kept for later if you ever want a paid setup; you can ignore them for now.

---

## Troubleshooting

| Problem | What to do |
|---------|------------|
| Deploy build fails | Check `requirements.txt` exists and `ui.py` is the entry file |
| “Failed to load data” on cloud | NSE blocked the host — try Hugging Face, or Plan C on your Mac |
| Closed page on Saturday | Expected — weekends are disabled in code |
| Streamlit app is private | Free tier needs a **public** GitHub repo + public app |

---

## Local dev (not deployed)

```bash
uv sync
uv run streamlit run ui.py
```

Open http://localhost:8501
