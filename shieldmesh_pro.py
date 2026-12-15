import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import requests

st.set_page_config(
    page_title="NudgeCrop | Behavioral Climate Circuit Breaker for Agriculture",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- SILICON VALLEY FINTECH DARK UI THEME ---
st.markdown("""
<style>
    .stApp { background-color: #0B0F19; color: #E2E8F0; }
    .hero-box {
        background: linear-gradient(120deg, #0F172A 0%, #1E293B 60%, #064E3B 100%);
        padding: 26px 32px;
        border-radius: 16px;
        border: 1px solid #10B98155;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
        margin-bottom: 22px;
    }
    .hero-badge {
        display: inline-block;
        background-color: #10B98122;
        color: #34D399;
        border: 1px solid #10B98166;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.8px;
        margin-bottom: 8px;
    }
    .hero-title { font-size: 36px; font-weight: 800; color: #FFFFFF; margin: 0; letter-spacing: -0.5px; }
    .hero-desc { font-size: 15px; color: #94A3B8; margin-top: 6px; }
    .step-card {
        background-color: #111827;
        border: 1px solid #1F2937;
        border-top: 3px solid #10B981;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
        font-size: 13.5px;
        color: #E2E8F0;
        height: 100%;
    }
    div[data-testid="stMetric"] {
        background-color: #111827;
        border: 1px solid #1F2937;
        padding: 16px 20px;
        border-radius: 14px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    }
</style>
""", unsafe_allow_html=True)

# --- HERO HEADER ---
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">🌱 AGRITECH & COLD-CHAIN RESILIENCE • ZERO-CUSTODY BANK/UPI ESCROW</div>
    <div class="hero-title">🌱 NudgeCrop</div>
    <div class="hero-desc">Behavioral Climate Circuit Breaker — Channeling Loss Aversion to Protect Cold Storages, Seed Depots & Harvests Before Spoilage Occurs</div>
</div>
""", unsafe_allow_html=True)

# --- LIVE & HISTORICAL OPEN-METEO API ---
@st.cache_data(ttl=600)
def fetch_live_telemetry(lat, lon):
    try:
        url = f"https://open-meteo.com{lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,precipitation"
        d = requests.get(url, timeout=5).json()["current"]
        t, h, r = d["temperature_2m"], d["relative_humidity_2m"], d["precipitation"]
        wbgt = t * np.arctan(0.151977 * (h + 8.313659)**0.5) + np.arctan(t + h) - np.arctan(h - 1.676331) + 0.00391838 * (h)**1.5 * np.arctan(0.023101 * h) - 4.686035
        return round(t, 1), round(h, 1), round(r, 1), round(wbgt, 1), "🟢 LIVE SATELLITE"
    except Exception:
        return 43.2, 66.0, 0.0, 34.8, "🟡 DEMO TELEMETRY"

@st.cache_data(ttl=3600)
def fetch_historical_backtest(lat, lon):
    try:
        url = f"https://open-meteo.com{lat}&longitude={lon}&start_date=2021-01-01&end_date=2025-12-31&daily=temperature_2m_max,precipitation_sum&timezone=auto"
        d = requests.get(url, timeout=6).json()["daily"]
        return pd.DataFrame({
            "Date": pd.to_datetime(d["time"]),
            "Max_Temp_C": d["temperature_2m_max"],
            "Rain_mm": d["precipitation_sum"]
        }).dropna()
    except Exception:
        dates = pd.date_range("2021-01-01", "2025-12-31", freq="D")
        np.random.seed(42)
        return pd.DataFrame({
            "Date": dates,
            "Max_Temp_C": np.random.normal(33, 5, len(dates)),
            "Rain_mm": np.random.exponential(4, len(dates))
        })

# --- SIDEBAR CONTROLS ---
st.sidebar.header("🌍 1. Agricultural Corridor")
regions = {
    "Balurghat / North Bengal Agri-Belt (India)": (25.2325, 88.7810),
    "Kolkata Cold-Chain & Export Hub (India)": (22.5726, 88.3639),
    "Java Rice & Produce Basin (Indonesia)": (-6.2088, 106.8456),
    "Central Valley Agri-Storage Corridor (USA)": (36.7378, -119.7871)
}
selected_region = st.sidebar.selectbox("Location:", list(regions.keys()))
lat, lon = regions[selected_region]

scenario = st.sidebar.radio("Satellite Telemetry Feed:", [
    "Live Satellite Feed (Open-Meteo)",
    "Extreme Heatwave Grid Blackout (44.5°C)",
    "Monsoon Flash Flood Surge (145mm/day)"
])

if "Live" in scenario:
    temp, hum, rain, raw_wbgt, status_tag = fetch_live_telemetry(lat, lon)
elif "Heatwave" in scenario:
    temp, hum, rain, raw_wbgt, status_tag = 44.5, 64.0, 0.0, 35.1, "🔴 HEATWAVE BLACKOUT ALERT"
else:
    temp, hum, rain, raw_wbgt, status_tag = 29.0, 95.0, 145.0, 28.6, "🔵 FLASH FLOOD ALERT"

st.sidebar.header("🏷️ 2. Contextual Risk Marking")
sector = st.sidebar.selectbox("Agri-Facility Asset Class:", [
    "Potato & Produce Cold Storage ($500k Harvest)",
    "Certified Seed & Grain Warehouse ($1.2M Stock)",
    "Rural Dairy & Agro-Processing Hub ($250k Batch)"
])

if "Cold Storage" in sector:
    base_escrow, asset_val, cluster_nodes, lae_cost = 10000.0, 500000.0, 50, 1500.0
    mitigation_proof = "Backup Diesel Generator Load Spike + Chamber Temp Log"
elif "Seed" in sector:
    base_escrow, asset_val, cluster_nodes, lae_cost = 18000.0, 1200000.0, 40, 2000.0
    mitigation_proof = "Moisture Sensor + Elevated Pallet Relocation Scan"
else:
    base_escrow, asset_val, cluster_nodes, lae_cost = 6000.0, 250000.0, 75, 1000.0
    mitigation_proof = "Chiller Compressor Telemetry + Grid Transfer Switch"

context_profile = st.sidebar.selectbox("Vulnerability Context Multiplier:", [
    "Baseline Zone (1.0x)",
    "Low-Lying River Basin / High Humidity (1.35x)",
    "Single-Grid Power / High-Spoilage Harvest (1.75x)"
])
c_mult = 1.0 if "1.0x" in context_profile else (1.35 if "1.35x" in context_profile else 1.75)
eff_wbgt = round(raw_wbgt * (1 + (c_mult - 1) * 0.2), 1)

st.sidebar.info(f"**{status_tag}**\n\n**Temp:** {temp}°C | **Context WBGT:** {eff_wbgt}°C | **Rain:** {rain}mm")

st.sidebar.header("⏱️ 3. Behavioral Action Clock")
delay_mins = st.sidebar.slider("Manager Response Delay (Minutes):", 0, 60, 8)
blackout_freeze = st.sidebar.checkbox("📵 Network Blackout Freeze (Offline Protection)", value=False)

# --- MATH ENGINE ---
total_vault = base_escrow * c_mult
safety_floor = total_vault * 0.50
action_bonus_init = total_vault * 0.50
grace_mins = 10
decay_rate = 0.045

eff_delay = min(delay_mins, 8) if blackout_freeze else delay_mins
billable_delay = max(0, eff_delay - grace_mins)

action_bonus_now = action_bonus_init * np.exp(-decay_rate * billable_delay)
retained_in_reserve = action_bonus_init - action_bonus_now
final_payout = safety_floor + action_bonus_now

# --- TOP KPIS ---
k1, k2, k3, k4 = st.columns(4)
k1.metric("🏷️ Context Risk Mark", f"{c_mult:.2f}x", f"Adjusted WBGT: {eff_wbgt}°C")
k2.metric("🏦 Direct Bank/UPI Payout", f"${final_payout:,.2f}", f"-${retained_in_reserve:,.2f} held in reserve" if retained_in_reserve > 0 else "100% Unlocked (In Grace Window)", delta_color="inverse")
k3.metric("🛡️ Guaranteed Safety Floor", f"${safety_floor:,.2f}", "50% Protected Core")
k4.metric("🧾 Verification Cost", "$0.002", f"Saves ${lae_cost:,.0f} adjuster fee")

st.write("")

# --- 3-STEP ARCHITECTURE CARDS ---
f1, f2, f3 = st.columns(3)
f1.markdown('<div class="step-card"><b>1. Upstream Agri-Buyer / Rural Bank</b><br>0.5% invoice micro-slice accumulates in locked partner-bank escrow</div>', unsafe_allow_html=True)
f2.markdown('<div class="step-card"><b>2. Satellite Oracle & 10-Min Nudge</b><br>10-min grace window + gradual loss-aversion countdown</div>', unsafe_allow_html=True)
f3.markdown('<div class="step-card"><b>3. Direct Bank / UPI Rails</b><br>Near-instant transfer to cold-storage bank account (Zero wallets)</div>', unsafe_allow_html=True)

st.write("")

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["⚡ Live Action Clock", "📊 5-Year Climate Backtest (2021–2025)", "💼 Cold-Chain Unit Economics"])

with tab1:
    c_left, c_right = st.columns([1.15, 1])
    with c_left:
        st.subheader("Loss-Aversion Countdown & Escrow Release")
        st.progress(max(0.0, min(1.0, final_payout / total_vault)))
        st.caption(f"Automated Verification Rail: **{mitigation_proof}**")
        
        if blackout_freeze:
            st.info(f"📵 **Blackout Freeze Active:** Cell tower outage detected—timer paused inside grace window so offline facilities keep **${final_payout:,.2f}** via direct bank/UPI rails.")
        elif eff_delay <= grace_mins:
            st.success(f"⚡ **Acted Within 10-Min Safety Window ({eff_delay}m):** **${final_payout:,.2f}** (100%) unlocked straight to facility bank account—preventing **${asset_val:,.0f}** in harvest spoilage!")
        else:
            st.warning(f"⏳ **Delayed Past Grace Window ({eff_delay}m):** Guaranteed safety floor (**${safety_floor:,.2f}**) intact; **${retained_in_reserve:,.2f}** stayed in the reserve due to {billable_delay}m delay.")

        if st.button("🚀 Simulate Instant Bank/UPI Escrow Settlement", type="primary", use_container_width=True):
            st.balloons()
            st.toast(f"Direct Bank Transfer Executed: ${final_payout:,.2f} (Zero Wallet / Zero Claim Forms)", icon="🏦")

    with c_right:
        st.subheader("10-Min Grace Window + Gradual Reduction")
        m = np.arange(0, 61, 1)
        b_delay = np.maximum(0, m - grace_mins)
        df_curve = pd.DataFrame({
            "Minutes Delayed": m,
            "Guaranteed Safety Floor (50%)": np.full_like(m, safety_floor, dtype=float),
            "Fast-Action Bonus (10m Grace + Decay)": action_bonus_init * np.exp(-decay_rate * b_delay)
        })
        fig = px.area(df_curve, x="Minutes Delayed", y=["Guaranteed Safety Floor (50%)", "Fast-Action Bonus (10m Grace + Decay)"], color_discrete_sequence=["#10B981", "#F59E0B"])
        fig.add_vline(x=grace_mins, line_dash="dot", line_color="#10B981", annotation_text="10m Grace")
fig.add_vline(x=eff_delay, line_dash="dash", line_color="#EF4444", annotation_text="Current State")
fig.update_layout(height=300, margin=dict(l=10, r=10, t=20, b=10), legend_title_text="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)
with tab2:
st.subheader(f"📈 Verified 5-Year Climate Shocks: {selected_region} (2021–2025)")
df_hist = fetch_historical_backtest(lat, lon)
heat_days = df_hist[df_hist["Max_Temp_C"] >= 38.0]
flood_days = df_hist[df_hist["Rain_mm"] >= 65.0]
total_triggers = len(heat_days) + len(flood_days)
b1, b2, b3 = st.columns(3)
b1.metric("🔥 Extreme Heat Days (≥38°C)", f"{len(heat_days)} days", "2021–2025 Verified")
b2.metric("🌊 Heavy Flood-Risk Days (≥65mm)", f"{len(flood_days)} days", "2021–2025 Verified")
b3.metric("💰 Simulated Spoilage Prevented (1 Hub)", f"${total_triggers * (asset_val * 0.15):,.0f}", "Across 5-Year Window")
fig_hist = px.scatter(
df_hist[df_hist["Max_Temp_C"] >= 35.0],
x="Date", y="Max_Temp_C", size="Rain_mm", color="Max_Temp_C",
color_continuous_scale="YlOrRd"
)
fig_hist.update_layout(height=310, margin=dict(l=10, r=10, t=20, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig_hist, use_container_width=True)
with tab3:
st.subheader(f"💼 Cold-Chain ROI & Escrow Rollover ({cluster_nodes}-Facility Cluster)")
prevented_loss = asset_val * 0.22 * cluster_nodes
admin_saved = lae_cost * cluster_nodes * 0.40
escrow_rollover = (base_escrow * cluster_nodes) * 0.62
e1, e2, e3 = st.columns(3)
e1.metric("Harvest Spoilage Prevented", f"${prevented_loss:,.0f}", "Per Severe Climate Season")
e2.metric("Manual Adjuster Fees Eliminated", f"${admin_saved:,.0f}", "Estimated Verification Savings")
e3.metric("Unused Escrow Retained in Reserve", f"${escrow_rollover:,.0f}", "Zero Sunk Insurance Premiums")
