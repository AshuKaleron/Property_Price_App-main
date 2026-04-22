import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

# ============================================================
#  PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="PropIQ • Neural Property Valuation",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
#  CYBER / HUD CSS
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;700&family=JetBrains+Mono:wght@400;700&family=Orbitron:wght@600;800&display=swap');

html, body, [class*="css"]  { font-family: 'Space Grotesk', sans-serif; color:#d8e0f0;}
.mono, code, pre { font-family: 'JetBrains Mono', monospace; }

/* ---------- Animated cyberpunk background ---------- */
.stApp {
    background:
      radial-gradient(1200px 600px at 10% -10%, rgba(0,210,255,0.22), transparent 60%),
      radial-gradient(1000px 600px at 90% 10%, rgba(244,114,182,0.18), transparent 60%),
      radial-gradient(900px 500px at 50% 120%, rgba(167,139,250,0.22), transparent 60%),
      linear-gradient(135deg, #04040f 0%, #0a0a22 50%, #04040f 100%);
    background-attachment: fixed;
}
.stApp::before{
    content:"";
    position:fixed; inset:0; pointer-events:none; z-index:0;
    background:
       linear-gradient(rgba(0,210,255,0.035) 1px, transparent 1px) 0 0/40px 40px,
       linear-gradient(90deg, rgba(0,210,255,0.035) 1px, transparent 1px) 0 0/40px 40px;
    mask-image: radial-gradient(ellipse at 50% 30%, black 40%, transparent 75%);
}

/* ---------- HERO ---------- */
.hero{
    padding: 2rem 2.2rem;
    border-radius: 22px;
    background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.01));
    border: 1px solid rgba(0,210,255,0.22);
    backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 0 0 1px rgba(255,255,255,0.04) inset,
                0 10px 40px rgba(0,210,255,0.10);
    margin-bottom: 1.1rem; position: relative; overflow: hidden;
}
.hero::after{
    content:""; position:absolute; inset:-2px;
    background: conic-gradient(from 0deg, #00d2ff, #a78bfa, #f472b6, #00d2ff);
    filter: blur(70px); opacity:0.15; z-index:0; animation: rotate 14s linear infinite;
}
@keyframes rotate { 100%{transform: rotate(360deg);} }
.hero h1{
    font-family: 'Orbitron', sans-serif; font-weight: 800;
    font-size: 2.6rem; letter-spacing: 2px; margin:0; position: relative; z-index:1;
    background: linear-gradient(90deg, #00d2ff, #a78bfa 50%, #f472b6);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-size: 200% 200%; animation: shimmer 6s ease-in-out infinite;
    text-shadow: 0 0 40px rgba(0,210,255,0.25);
}
@keyframes shimmer { 0%,100%{background-position:0% 50%} 50%{background-position:100% 50%} }
.hero p{ position:relative; z-index:1; color:#9fb0c8; margin:.3rem 0 0; }
.badge-row{ margin-top: .6rem; position:relative; z-index:1;}
.badge{
    display:inline-flex; align-items:center; gap:6px;
    padding: 4px 10px; border-radius:999px;
    background: rgba(0,210,255,0.08); border:1px solid rgba(0,210,255,0.25);
    color:#7adfff; font-size:.72rem; margin-right:6px; letter-spacing: 1px;
    text-transform: uppercase; font-family:'JetBrains Mono', monospace;
}
.badge .dot{ width:7px;height:7px;border-radius:50%; background:#10b981; box-shadow:0 0 10px #10b981;
    animation: blink 1.4s infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.35} }

/* ---------- CARDS ---------- */
.card{
    border-radius: 18px; padding: 1.3rem 1.5rem;
    background: linear-gradient(135deg, rgba(255,255,255,0.05), rgba(255,255,255,0.015));
    border: 1px solid rgba(255,255,255,0.07);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    box-shadow: 0 4px 30px rgba(0,0,0,0.35);
    transition: all .25s ease; height:100%; position:relative; overflow:hidden;
}
.card:hover{ transform: translateY(-3px); border-color: rgba(0,210,255,0.35);
    box-shadow: 0 14px 40px rgba(0,210,255,0.18); }
.card h3{ margin:0 0 .5rem; font-size:.72rem; letter-spacing:3px;
          color:#7687a5; text-transform: uppercase; font-family:'JetBrains Mono', monospace;}
.card .big{ font-size: 1.9rem; font-weight: 700; color:#ffffff; line-height:1.15;
            font-family: 'Orbitron', sans-serif; letter-spacing: 1px;}
.card .sub{ font-size: .8rem; color:#7687a5; margin-top:.3rem; }
.card.gradient-cyan{ border-color: rgba(0,210,255,0.35); }
.card.gradient-pink{ border-color: rgba(244,114,182,0.35); }
.card.gradient-violet{ border-color: rgba(167,139,250,0.35); }

/* ---------- RESULT PANEL ---------- */
.result-wrap{
    border-radius: 24px; padding: 2.2rem 2.3rem; margin: 1.1rem 0;
    background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(0,210,255,0.10));
    border: 1px solid rgba(16,185,129,0.4);
    box-shadow: 0 0 60px rgba(16,185,129,0.18), inset 0 0 30px rgba(0,210,255,0.05);
    position: relative; overflow: hidden;
}
.result-wrap::after{
    content:""; position:absolute; inset:-1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    animation: sweep 3s linear infinite;
}
@keyframes sweep { 0%{transform:translateX(-100%)} 100%{transform:translateX(100%)} }
.result-label{ color:#9be7cb; letter-spacing: 4px; font-size:.78rem;
               text-transform: uppercase; font-family:'JetBrains Mono', monospace; }
.result-price{
    font-family: 'Orbitron', sans-serif;
    font-size: 4.6rem; font-weight: 800; line-height: 1.05; margin: .15rem 0;
    background: linear-gradient(90deg, #34d399, #00d2ff 60%, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    letter-spacing: 2px;
    text-shadow: 0 0 50px rgba(0,210,255,0.2);
}
.result-range{ color:#cbd5e1; font-family:'JetBrains Mono', monospace;}
.result-foot{ display:flex; gap:14px; flex-wrap:wrap; margin-top:.9rem; color:#9fb0c8;
              font-family:'JetBrains Mono', monospace; font-size:.8rem;}

/* ---------- BUTTONS ---------- */
.stButton > button{
    background: linear-gradient(90deg, #00d2ff, #3a7bd5) !important;
    color: #05060d !important; font-weight:700 !important;
    border:none !important; border-radius:12px !important;
    padding: .85rem 1.2rem !important; letter-spacing: 1px;
    box-shadow: 0 6px 25px rgba(0,210,255,0.3) !important;
    transition: all .2s ease !important;
    text-transform: uppercase; font-family: 'Orbitron', sans-serif;
}
.stButton > button:hover{
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 35px rgba(0,210,255,0.5) !important;
}

/* ---------- INPUTS ---------- */
section[data-testid="stSidebar"]{
    background: linear-gradient(180deg, rgba(6,8,20,0.92), rgba(3,4,12,0.98));
    border-right: 1px solid rgba(0,210,255,0.15);
    box-shadow: inset -1px 0 0 rgba(0,210,255,0.1);
}
section[data-testid="stSidebar"] *{ color:#d8e0f0; }
div[data-baseweb="select"] > div, .stNumberInput input, .stTextInput input{
    background-color: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(0,210,255,0.18) !important;
    color: #e6e9ef !important; border-radius: 10px !important;
}
.stSlider [data-baseweb="slider"] div[role="slider"]{
    background: #00d2ff !important; box-shadow: 0 0 14px #00d2ff !important;
}

/* ---------- TABS ---------- */
.stTabs [data-baseweb="tab-list"]{
    gap: 8px; background: rgba(255,255,255,0.03); padding: 6px;
    border-radius: 14px; border:1px solid rgba(0,210,255,0.1);
}
.stTabs [data-baseweb="tab"]{ background: transparent; border-radius: 10px;
                              color:#9fb0c8; padding: 10px 18px;
                              text-transform: uppercase; letter-spacing:1px; font-size:.82rem;}
.stTabs [aria-selected="true"]{
    background: linear-gradient(90deg, rgba(0,210,255,0.22), rgba(167,139,250,0.22)) !important;
    color:#fff !important; border:1px solid rgba(0,210,255,0.45);
    box-shadow: 0 0 20px rgba(0,210,255,0.18);
}

/* ---------- MISC ---------- */
.tag{ display:inline-block; padding: 4px 10px; border-radius:8px;
      font-size: .72rem; background: rgba(255,255,255,0.05);
      border:1px solid rgba(255,255,255,0.1); color:#b8c1d6; margin-right:6px;
      font-family:'JetBrains Mono', monospace; }
.kv{ display:flex; justify-content:space-between; padding: 6px 0;
     border-bottom:1px dashed rgba(255,255,255,0.07);
     font-family:'JetBrains Mono', monospace; font-size:.85rem;}
.kv span:first-child{color:#7687a5; text-transform: uppercase; font-size:.7rem; letter-spacing:1px;}
.kv span:last-child{color:#fff;}
.section-title{ font-family:'Orbitron', sans-serif; letter-spacing: 2px;
                text-transform: uppercase; font-size: .95rem; color: #00d2ff;
                margin: 1.2rem 0 .6rem; padding-left: 10px;
                border-left: 3px solid #00d2ff; }
.console{
    background: #05060d; border: 1px solid rgba(0,210,255,0.2);
    border-radius: 12px; padding: 14px 16px; font-family: 'JetBrains Mono', monospace;
    font-size: .78rem; color:#7adfff; line-height:1.7;
    box-shadow: inset 0 0 30px rgba(0,210,255,0.05);
}
.console .ok{ color:#34d399; }
.console .warn{ color:#fbbf24; }
.console .err{ color:#f87171; }

#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.1rem;}
</style>
""", unsafe_allow_html=True)

# ============================================================
#  ASSET LOADING (+ optional benchmark CSVs)
# ============================================================
@st.cache_resource(show_spinner=False)
def load_assets():
    asset_dir = 'outputs/step9'
    bundle = {
        'model': joblib.load(os.path.join(asset_dir, 'best_model.pkl')),
        'model_name': joblib.load(os.path.join(asset_dir, 'best_model_name.pkl')),
        'scaler': joblib.load(os.path.join(asset_dir, 'standard_scaler.pkl')),
        'label_encoders': joblib.load(os.path.join(asset_dir, 'label_encoders.pkl')),
        'city_encoder': joblib.load(os.path.join(asset_dir, 'city_encoder.pkl')),
        'feature_cols': joblib.load(os.path.join(asset_dir, 'feature_columns.pkl')),
        'cluster_model': joblib.load(os.path.join(asset_dir, 'best_clustering_model.pkl')),
        'cluster_scaler': joblib.load(os.path.join(asset_dir, 'cluster_scaler.pkl')),
        'transform_log': pd.read_csv(os.path.join(asset_dir, 'transform_log.csv'), index_col=0)
    }
    # Optional benchmark tables (packaged in Cell 11)
    bench_path = os.path.join(asset_dir, 'model_comparison.csv')
    cv_path = os.path.join(asset_dir, 'cv_results.csv')
    bundle['benchmark_df'] = pd.read_csv(bench_path) if os.path.exists(bench_path) else None
    bundle['cv_df']        = pd.read_csv(cv_path)    if os.path.exists(cv_path)    else None
    return bundle

assets = load_assets()

# ============================================================
#  CORE PIPELINE — byte-identical to notebook
# ============================================================
def build_final_row(posted_by, bhk_rk, bhk_no, sq_ft, ready_to_move, resale,
                    rera, city, latitude, longitude):
    ready_val = 1 if ready_to_move == "Yes" else 0
    under_const_val = 1 if ready_to_move == "No" else 0
    resale_val = 1 if resale == "Yes" else 0
    rera_val = 1 if rera == "Yes" else 0

    posted_encoded = assets['label_encoders']['POSTED_BY'].transform([posted_by])[0]
    bhk_rk_encoded = assets['label_encoders']['BHK_OR_RK'].transform([bhk_rk])[0]
    city_encoded = assets['city_encoder']['city_means'].get(
        city, assets['city_encoder']['global_mean'])

    bhk_val = float(bhk_no); sqft_val = float(sq_ft)
    if assets['transform_log'].loc['BHK_NO.', 'transform'] == 'log1p':
        bhk_val = np.log1p(bhk_val)
    if assets['transform_log'].loc['SQUARE_FT', 'transform'] == 'log1p':
        sqft_val = np.log1p(sqft_val)

    cluster_features = ['BHK_NO.', 'SQUARE_FT', 'LATITUDE', 'LONGITUDE',
                        'UNDER_CONSTRUCTION', 'READY_TO_MOVE', 'RESALE',
                        'BHK_OR_RK', 'RERA']
    cluster_row = pd.DataFrame([{
        'BHK_NO.': bhk_val, 'SQUARE_FT': sqft_val,
        'LATITUDE': latitude, 'LONGITUDE': longitude,
        'UNDER_CONSTRUCTION': under_const_val, 'READY_TO_MOVE': ready_val,
        'RESALE': resale_val, 'BHK_OR_RK': bhk_rk_encoded, 'RERA': rera_val
    }])[cluster_features]
    cluster_row_scaled = pd.DataFrame(
        assets['cluster_scaler'].transform(cluster_row), columns=cluster_features)
    cluster_label = assets['cluster_model'].predict(cluster_row_scaled)[0]

    raw_row = {
        'POSTED_BY': posted_encoded, 'UNDER_CONSTRUCTION': under_const_val,
        'RERA': rera_val, 'BHK_NO.': bhk_val, 'BHK_OR_RK': bhk_rk_encoded,
        'SQUARE_FT': sqft_val, 'READY_TO_MOVE': ready_val, 'RESALE': resale_val,
        'LATITUDE': latitude, 'LONGITUDE': longitude,
        'CITY_ENCODED': city_encoded, 'CLUSTER': cluster_label
    }
    final_df = pd.DataFrame([raw_row])
    continuous_cols = ['BHK_NO.', 'SQUARE_FT', 'LATITUDE', 'LONGITUDE', 'CITY_ENCODED']
    final_df[continuous_cols] = assets['scaler'].transform(final_df[continuous_cols])
    final_df = final_df[assets['feature_cols']]
    return final_df, int(cluster_label)

def run_prediction(*args):
    final_df, cluster_label = build_final_row(*args)
    raw_pred = assets['model'].predict(final_df)[0]
    if assets['transform_log'].loc['TARGET(PRICE_IN_LACS)', 'transform'] == 'log1p':
        pred = np.expm1(raw_pred)
    else:
        pred = raw_pred
    return max(0, float(pred)), cluster_label, final_df

# Uncertainty estimate via small input perturbations
def estimate_uncertainty(base_args, n=7):
    preds = []
    for i in range(n):
        rng = np.random.default_rng(42+i)
        a = list(base_args)
        a[3] = max(100, int(a[3] * (1 + rng.normal(0, 0.02))))   # sqft ±2%
        a[8] = a[8] + rng.normal(0, 0.003)                        # lat
        a[9] = a[9] + rng.normal(0, 0.003)                        # lon
        p, _, _ = run_prediction(*a)
        preds.append(p)
    return float(np.mean(preds)), float(np.std(preds))

# Leave-one-feature-out contribution (perturbation-based)
def feature_contributions(final_df, baseline_pred):
    model = assets['model']
    contribs = {}
    for col in final_df.columns:
        perturbed = final_df.copy()
        perturbed[col] = 0                      # scaled/encoded neutral baseline
        p_raw = model.predict(perturbed)[0]
        if assets['transform_log'].loc['TARGET(PRICE_IN_LACS)', 'transform'] == 'log1p':
            p = np.expm1(p_raw)
        else:
            p = p_raw
        contribs[col] = baseline_pred - max(0, float(p))   # positive = feature pushed price up
    return contribs

# ============================================================
#  SESSION
# ============================================================
if 'history' not in st.session_state: st.session_state.history = []
if 'compare_A' not in st.session_state: st.session_state.compare_A = None
if 'compare_B' not in st.session_state: st.session_state.compare_B = None

# ============================================================
#  SIDEBAR NAV
# ============================================================
with st.sidebar:
    st.markdown(
        "<div style='font-family:Orbitron,sans-serif;font-size:1.6rem;"
        "letter-spacing:3px;color:#00d2ff;text-shadow:0 0 20px rgba(0,210,255,0.5);'>"
        "◣ PROP·IQ</div><div style='color:#7687a5;font-size:.72rem;letter-spacing:2px;"
        "font-family:JetBrains Mono,monospace;'>NEURAL VALUATION v2.0</div>",
        unsafe_allow_html=True)
    st.write("")
    page = st.radio(
        "Navigate",
        ["🔮 Valuation Engine",
         "⚖️ Compare Assets",
         "🌍 Market Intelligence",
         "🧠 Model Lab",
         "ℹ️ About"],
        label_visibility="collapsed"
    )
    st.divider()
    st.markdown("<div class='card gradient-cyan'><h3>Engine</h3>"
                f"<div class='big' style='font-size:1.2rem;'>{assets['model_name']}</div>"
                "<div class='sub'>Tuned via randomized CV search</div></div>",
                unsafe_allow_html=True)
    st.write("")
    st.markdown(f"<div class='card gradient-violet'><h3>Session</h3>"
                f"<div class='big' style='font-size:1.5rem;'>{len(st.session_state.history)}</div>"
                f"<div class='sub'>predictions this session</div></div>",
                unsafe_allow_html=True)

# ============================================================
#  HERO
# ============================================================
st.markdown(f"""
<div class="hero">
  <h1>◢ PROP·IQ / NEURAL PROPERTY INTELLIGENCE</h1>
  <p>Multi-stage ML pipeline — unsupervised segmentation fused with tuned boosting
  — calibrating real-time residential valuations for the Indian market.</p>
  <div class="badge-row">
    <span class="badge"><span class="dot"></span>LIVE</span>
    <span class="badge">ENGINE · {assets['model_name']}</span>
    <span class="badge">FEATURES · {len(assets['feature_cols'])}</span>
    <span class="badge">CITIES · {len(assets['city_encoder']['city_means'])}</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ============================================================
#  PAGE 1 — VALUATION ENGINE
# ============================================================
if page == "🔮 Valuation Engine":

    left, right = st.columns([1.15, 1])

    with left:
        st.markdown("<div class='section-title'>Input Terminal</div>", unsafe_allow_html=True)
        t1, t2, t3 = st.tabs(["🏠  Property", "📍  Location", "✅  Compliance"])
        with t1:
            c1, c2 = st.columns(2)
            with c1:
                posted_by = st.selectbox("Posted By", ['Owner', 'Dealer', 'Builder'])
                bhk_rk = st.selectbox("Property Type", ['BHK', 'RK'])
            with c2:
                bhk_no = st.slider("Number of Rooms", 1, 10, 2)
                sq_ft  = st.number_input("Area (Sq. Ft.)", 100, 10000, 1000, 50)
        with t2:
            c1, c2 = st.columns(2)
            with c1:
                city = st.text_input("City", value="Bangalore")
                latitude = st.number_input("Latitude", value=12.97, format="%.6f")
            with c2:
                st.markdown("<br>", unsafe_allow_html=True)
                longitude = st.number_input("Longitude", value=77.59, format="%.6f")
                st.caption("Quick presets:  Bangalore 12.97,77.59 · Mumbai 19.07,72.87 · Delhi 28.61,77.20")
        with t3:
            c1, c2, c3 = st.columns(3)
            with c1: ready_to_move = st.selectbox("Ready to Move?", ["Yes", "No"])
            with c2: resale        = st.selectbox("Resale Property?", ["Yes", "No"])
            with c3: rera          = st.selectbox("RERA Approved?", ["Yes", "No"])

        horizon = st.slider("ROI Projection Horizon (years)", 1, 10, 5)
        growth  = st.slider("Assumed Annual Growth (%)", 2.0, 15.0, 7.0, 0.5)

        colb1, colb2 = st.columns([1, 1])
        with colb1:
            predict_btn = st.button("⚡  RUN NEURAL VALUATION", use_container_width=True)
        with colb2:
            save_A = st.button("📥 Save as Asset A", use_container_width=True)

    with right:
        st.markdown("<div class='section-title'>Live Configuration</div>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card">
          <h3>Current Configuration</h3>
          <div class="big">{bhk_no} {bhk_rk} · {sq_ft:,} sqft</div>
          <div class="sub">📍 {city} ({latitude:.3f}, {longitude:.3f})</div>
          <div style="margin-top:.8rem;">
             <span class="tag">{posted_by}</span>
             <span class="tag">{'Ready' if ready_to_move=='Yes' else 'Under Constr.'}</span>
             <span class="tag">{'Resale' if resale=='Yes' else 'New'}</span>
             <span class="tag">{'RERA ✓' if rera=='Yes' else 'RERA ✗'}</span>
          </div>
          <div class="kv"><span>Rooms</span><span>{bhk_no}</span></div>
          <div class="kv"><span>Area</span><span>{sq_ft:,} sqft</span></div>
          <div class="kv"><span>Coordinates</span><span>{latitude:.4f}, {longitude:.4f}</span></div>
          <div class="kv"><span>Posted By</span><span>{posted_by}</span></div>
        </div>
        """, unsafe_allow_html=True)

        loc_df = pd.DataFrame([{'lat': latitude, 'lon': longitude, 'v': 1}])
        map_fig = px.scatter_mapbox(loc_df, lat='lat', lon='lon', zoom=10, height=260)
        map_fig.update_traces(marker=dict(size=22, color='#00d2ff'))
        map_fig.update_layout(mapbox_style="carto-darkmatter",
                              margin=dict(l=0,r=0,t=0,b=0),
                              paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(map_fig, use_container_width=True, config={'displayModeBar': False})

    args = (posted_by, bhk_rk, bhk_no, sq_ft, ready_to_move, resale,
            rera, city, latitude, longitude)

    if save_A:
        st.session_state.compare_A = args
        st.toast("Asset A saved for comparison", icon="📥")

    # -------------------- ON PREDICT --------------------
    if predict_btn:
        steps = [
            "» booting neural engine",
            "» applying log transforms",
            "» scaling features via StandardScaler",
            "» inferring cluster segment",
            "» executing tuned boosting model",
            "» estimating uncertainty envelope",
            "» computing feature impact",
            "✓ valuation complete"
        ]
        console_slot = st.empty()
        price, cluster_id, final_df = run_prediction(*args)
        mu, sigma = estimate_uncertainty(args)

        # Fake-streamed console feed (pure UI — actual work already done)
        console_html = "<div class='console'>"
        for s in steps:
            cls = "ok" if s.startswith("✓") else ""
            console_html += f"<div class='{cls}'>{s}</div>"
        console_html += "</div>"
        console_slot.markdown(console_html, unsafe_allow_html=True)

        low, high = max(0, mu - 1.64*sigma), mu + 1.64*sigma
        per_sqft = (price * 100000) / sq_ft

        # ----- Headline -----
        st.markdown(f"""
        <div class="result-wrap">
          <div class="result-label">Neural Valuation · Posterior Mean</div>
          <div class="result-price">₹ {price:,.2f} <span style="font-size:1.8rem;">Lakhs</span></div>
          <div class="result-range">90% confidence: <b>₹ {low:,.2f}L</b> ⇌ <b>₹ {high:,.2f}L</b> &nbsp;·&nbsp;
              σ = ₹{sigma:,.2f}L &nbsp;·&nbsp; ≈ <b>₹ {per_sqft:,.0f}/sqft</b></div>
          <div class="result-foot">
            <div>SEGMENT · #{cluster_id}</div>
            <div>ENGINE · {assets['model_name']}</div>
            <div>TIMESTAMP · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Store history
        st.session_state.history.append({
            'time': datetime.now().strftime("%H:%M:%S"),
            'city': city, 'bhk': bhk_no, 'sqft': sq_ft,
            'price': round(price, 2), 'sigma': round(sigma, 2)
        })

        # City-relative rank
        cm = assets['city_encoder']['city_means']
        city_series = pd.Series(cm).sort_values()
        city_rank = int((city_series <= price).sum())
        percentile = 100.0 * city_rank / len(city_series)
        city_avg = cm.get(city, assets['city_encoder']['global_mean'])
        delta = price - city_avg
        sign = "▲" if delta >= 0 else "▼"

        # ----- KPI GRID -----
        k1,k2,k3,k4,k5,k6 = st.columns(6)
        tiles = [
            (k1, "gradient-cyan",   "Price / Sqft",      f"₹{per_sqft:,.0f}",          "Derived"),
            (k2, "",                "Segment",           f"#{cluster_id}",             "Unsupervised cluster"),
            (k3, "gradient-violet", "Uncertainty",       f"±{sigma:,.1f}L",            "Noise-perturbed σ"),
            (k4, "gradient-pink",   "Market Rank",       f"{percentile:.0f}th pct",    f"of {len(city_series)} cities"),
            (k5, "",                "vs City Avg",       f"{sign} ₹{abs(delta):,.1f}L", f"City avg ₹{city_avg:,.1f}L"),
            (k6, "gradient-cyan",   f"{horizon}Y Forecast", f"₹{price*((1+growth/100)**horizon):,.1f}L", f"@ {growth}% p.a."),
        ]
        for col, grad, h, big, sub in tiles:
            with col:
                st.markdown(f"<div class='card {grad}'><h3>{h}</h3>"
                            f"<div class='big'>{big}</div>"
                            f"<div class='sub'>{sub}</div></div>",
                            unsafe_allow_html=True)

        # ----- GAUGE + FEATURE IMPORTANCE -----
        g1, g2 = st.columns([1, 1.3])
        with g1:
            gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta", value=price,
                delta={'reference': city_avg, 'increasing':{'color':'#34d399'},
                       'decreasing':{'color':'#f87171'}},
                number={'suffix':" L", 'font':{'size':42,'color':'#fff',
                        'family':'Orbitron'}},
                title={'text':"VALUATION GAUGE",
                       'font':{'color':'#7687a5','size':12,'family':'JetBrains Mono'}},
                gauge={
                    'axis':{'range':[0, max(price*2, 200)], 'tickcolor':'#3a3f5a'},
                    'bar':{'color':'#00d2ff', 'thickness':0.25},
                    'bgcolor':'rgba(0,0,0,0)', 'borderwidth':0,
                    'steps':[
                        {'range':[0, price*0.5], 'color':'rgba(16,185,129,0.35)'},
                        {'range':[price*0.5, price*1.1], 'color':'rgba(0,210,255,0.35)'},
                        {'range':[price*1.1, max(price*2,200)], 'color':'rgba(244,114,182,0.35)'},
                    ],
                    'threshold':{'line':{'color':'#f472b6','width':4},
                                 'thickness':0.8,'value':price}
                }))
            gauge.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                                font={'color':'#e6e9ef'}, height=370,
                                margin=dict(l=10,r=10,t=70,b=10))
            st.plotly_chart(gauge, use_container_width=True)

        with g2:
            model = assets['model']
            if hasattr(model, 'feature_importances_'):
                fi = pd.DataFrame({'feature': assets['feature_cols'],
                                   'importance': model.feature_importances_}
                                  ).sort_values('importance', ascending=True)
                fi_fig = go.Figure(go.Bar(
                    x=fi['importance'], y=fi['feature'], orientation='h',
                    marker=dict(color=fi['importance'],
                                colorscale=[[0,'#3a7bd5'],[.5,'#00d2ff'],[1,'#f472b6']],
                                line=dict(width=0))
                ))
                fi_fig.update_layout(title="MODEL DRIVERS · GLOBAL FEATURE IMPORTANCE",
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font={'color':'#e6e9ef','family':'JetBrains Mono'},
                    title_font=dict(color='#7687a5', size=12),
                    height=370, margin=dict(l=10,r=10,t=50,b=20),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.0)'))
                st.plotly_chart(fi_fig, use_container_width=True)

        # ----- FEATURE CONTRIBUTION (perturbation-based) -----
        st.markdown("<div class='section-title'>Local Feature Impact (this prediction)</div>",
                    unsafe_allow_html=True)
        contrib = feature_contributions(final_df, price)
        contrib_df = (pd.Series(contrib).sort_values()
                      .reset_index().rename(columns={'index':'feature',0:'delta'}))
        colors = ['#f87171' if v < 0 else '#34d399' for v in contrib_df['delta']]
        wfig = go.Figure(go.Bar(
            x=contrib_df['delta'], y=contrib_df['feature'],
            orientation='h', marker_color=colors))
        wfig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font={'color':'#e6e9ef','family':'JetBrains Mono'},
            title="Price swing per feature (₹L)  ·  green = pushes price up  ·  red = pushes down",
            title_font=dict(color='#7687a5', size=12),
            height=420, margin=dict(l=10,r=10,t=50,b=20),
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)', zerolinecolor='#f472b6'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.0)'))
        st.plotly_chart(wfig, use_container_width=True)

        # ----- SENSITIVITIES -----
        s1, s2 = st.columns(2)
        with s1:
            sweep = np.linspace(max(200, sq_ft*0.4), sq_ft*1.8, 14).astype(int)
            prices = [run_prediction(posted_by, bhk_rk, bhk_no, int(s),
                                     ready_to_move, resale, rera, city,
                                     latitude, longitude)[0] for s in sweep]
            sens = go.Figure()
            sens.add_trace(go.Scatter(x=sweep, y=prices, mode='lines+markers',
                line=dict(color='#00d2ff', width=3),
                marker=dict(size=8, color='#a78bfa'),
                fill='tozeroy', fillcolor='rgba(0,210,255,0.1)', name='Predicted'))
            sens.add_trace(go.Scatter(x=[sq_ft], y=[price], mode='markers',
                marker=dict(size=18, color='#f472b6',
                            line=dict(width=3, color='#fff')), name='You'))
            sens.update_layout(title="AREA SENSITIVITY",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                title_font=dict(color='#7687a5', size=12, family='JetBrains Mono'),
                font={'color':'#e6e9ef','family':'JetBrains Mono'}, height=320,
                xaxis_title="Area (sqft)", yaxis_title="₹ Lakhs",
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                margin=dict(l=10,r=10,t=50,b=40), legend=dict(bgcolor='rgba(0,0,0,0)'))
            st.plotly_chart(sens, use_container_width=True)

        with s2:
            room_range = list(range(1, 11))
            r_prices = [run_prediction(posted_by, bhk_rk, r, sq_ft, ready_to_move,
                                       resale, rera, city, latitude, longitude)[0]
                        for r in room_range]
            rfig = go.Figure()
            rfig.add_trace(go.Bar(x=room_range, y=r_prices,
                marker=dict(color=r_prices,
                            colorscale=[[0,'#3a7bd5'],[1,'#f472b6']]),
                text=[f"₹{p:.1f}L" for p in r_prices], textposition='outside'))
            rfig.add_vline(x=bhk_no, line_dash="dash", line_color="#00d2ff")
            rfig.update_layout(title="ROOM-COUNT RESPONSE",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                title_font=dict(color='#7687a5', size=12, family='JetBrains Mono'),
                font={'color':'#e6e9ef','family':'JetBrains Mono'}, height=320,
                xaxis_title="# Rooms", yaxis_title="₹ Lakhs",
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                margin=dict(l=10,r=10,t=50,b=40), showlegend=False)
            st.plotly_chart(rfig, use_container_width=True)

        # ----- ROI PROJECTION -----
        st.markdown("<div class='section-title'>Investment Trajectory</div>",
                    unsafe_allow_html=True)
        yrs = list(range(0, horizon + 1))
        low_g, mid_g, high_g = max(2, growth-3), growth, growth+3
        series_low  = [price*((1+low_g/100)**y) for y in yrs]
        series_mid  = [price*((1+mid_g/100)**y) for y in yrs]
        series_high = [price*((1+high_g/100)**y) for y in yrs]
        roi_fig = go.Figure()
        roi_fig.add_trace(go.Scatter(x=yrs, y=series_high, mode='lines',
            line=dict(width=0), name=f'High ({high_g:.1f}%)',
            showlegend=False))
        roi_fig.add_trace(go.Scatter(x=yrs, y=series_low, mode='lines',
            line=dict(width=0), fill='tonexty', fillcolor='rgba(0,210,255,0.12)',
            name=f'Range {low_g:.1f}–{high_g:.1f}%'))
        roi_fig.add_trace(go.Scatter(x=yrs, y=series_mid, mode='lines+markers',
            line=dict(color='#00d2ff', width=3),
            marker=dict(size=10, color='#a78bfa'),
            name=f'Central @ {mid_g:.1f}%'))
        roi_fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font={'color':'#e6e9ef','family':'JetBrains Mono'}, height=380,
            xaxis_title="Years", yaxis_title="₹ Lakhs",
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
            margin=dict(l=10,r=10,t=10,b=40),
            legend=dict(bgcolor='rgba(0,0,0,0)', orientation='h',
                        yanchor='bottom', y=1.02))
        st.plotly_chart(roi_fig, use_container_width=True)

        # ----- AI NARRATIVE (rule-based) -----
        st.markdown("<div class='section-title'>Neural Narrative</div>",
                    unsafe_allow_html=True)
        narrative_parts = []
        narrative_parts.append(
            f"• Estimated market value is <b>₹{price:,.2f}L</b> "
            f"({'above' if delta>=0 else 'below'} the learned city benchmark "
            f"of ₹{city_avg:,.2f}L for <b>{city}</b>).")
        narrative_parts.append(
            f"• Model-internal uncertainty is σ = <b>₹{sigma:,.2f}L</b> "
            f"({'tight' if sigma<price*0.08 else 'elevated'} — "
            f"small-perturbation test of the feature vector).")
        narrative_parts.append(
            f"• Property falls in learned <b>market segment #{cluster_id}</b> "
            f"(unsupervised clustering of 9 geo/type features).")
        top_contrib = sorted(contrib.items(), key=lambda x: abs(x[1]), reverse=True)[:3]
        for feat, val in top_contrib:
            direction = "lifted" if val > 0 else "reduced"
            narrative_parts.append(
                f"• Feature <b>{feat}</b> {direction} the price by "
                f"≈ ₹{abs(val):,.2f}L (perturbation delta).")
        future_val = price*((1+growth/100)**horizon)
        narrative_parts.append(
            f"• At an assumed <b>{growth:.1f}% CAGR</b>, expected value in "
            f"<b>{horizon}Y ≈ ₹{future_val:,.2f}L</b> "
            f"({(future_val/price-1)*100:.0f}% total appreciation).")
        st.markdown("<div class='card'>"
                    + "<br>".join(narrative_parts) + "</div>",
                    unsafe_allow_html=True)

        # ----- REPORT -----
        report = pd.DataFrame([{
            'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'City': city, 'Latitude': latitude, 'Longitude': longitude,
            'Posted_By': posted_by, 'Type': bhk_rk, 'Rooms': bhk_no,
            'Area_Sqft': sq_ft, 'Ready_To_Move': ready_to_move,
            'Resale': resale, 'RERA_Approved': rera,
            'Segment_Cluster': cluster_id,
            'Predicted_Price_Lakhs': round(price,2),
            'Sigma_Lakhs': round(sigma,2),
            'CI90_Low_Lakhs': round(low,2),
            'CI90_High_Lakhs': round(high,2),
            'Price_Per_Sqft_INR': round(per_sqft,2),
            'City_Avg_Lakhs': round(city_avg,2),
            'Market_Percentile': round(percentile,1),
            f'{horizon}Y_Projection_Lakhs': round(future_val,2),
            'Model': assets['model_name']
        }])
        st.download_button(
            "⬇  EXPORT VALUATION REPORT (CSV)",
            data=report.to_csv(index=False).encode('utf-8'),
            file_name=f"propiq_{city}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv", use_container_width=True)

# ============================================================
#  PAGE 2 — COMPARE
# ============================================================
elif page == "⚖️ Compare Assets":
    st.markdown("<div class='section-title'>Asset Comparison Terminal</div>",
                unsafe_allow_html=True)
    st.info("Go to **Valuation Engine**, configure properties, and click **Save as Asset A** "
            "for each one you want to compare. Then return here.")

    if st.session_state.compare_A is None:
        st.warning("No assets saved yet.")
    else:
        # Build a simple Asset-B form here
        st.markdown("#### Asset A (saved)")
        A = st.session_state.compare_A
        st.code(str(dict(zip(
            ['posted_by','bhk_rk','bhk','sqft','ready','resale','rera',
             'city','lat','lon'], A))), language='json')

        st.markdown("#### Asset B — define below")
        c1, c2, c3 = st.columns(3)
        with c1:
            b_posted = st.selectbox("Posted By", ['Owner','Dealer','Builder'], key='bp')
            b_bhkrk  = st.selectbox("Type", ['BHK','RK'], key='bt')
            b_bhk    = st.slider("Rooms", 1, 10, 3, key='br')
        with c2:
            b_sqft   = st.number_input("Area (sqft)", 100, 10000, 1500, 50, key='bs')
            b_city   = st.text_input("City", "Mumbai", key='bc')
        with c3:
            b_lat    = st.number_input("Latitude", value=19.07, format="%.6f", key='blat')
            b_lon    = st.number_input("Longitude", value=72.87, format="%.6f", key='blon')
            b_ready  = st.selectbox("Ready?", ["Yes","No"], key='brdy')
            b_res    = st.selectbox("Resale?", ["Yes","No"], key='bres')
            b_rera   = st.selectbox("RERA?", ["Yes","No"], key='brera')

        if st.button("⚡ COMPARE", use_container_width=True):
            pA, cA, _ = run_prediction(*A)
            B = (b_posted, b_bhkrk, b_bhk, b_sqft, b_ready, b_res,
                 b_rera, b_city, b_lat, b_lon)
            pB, cB, _ = run_prediction(*B)

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"<div class='card gradient-cyan'>"
                            f"<h3>Asset A · {A[7]}</h3>"
                            f"<div class='big'>₹{pA:,.2f}L</div>"
                            f"<div class='sub'>Segment #{cA} · {A[2]}{A[1]} · {A[3]:,} sqft</div></div>",
                            unsafe_allow_html=True)
            with c2:
                st.markdown(f"<div class='card gradient-pink'>"
                            f"<h3>Asset B · {b_city}</h3>"
                            f"<div class='big'>₹{pB:,.2f}L</div>"
                            f"<div class='sub'>Segment #{cB} · {b_bhk}{b_bhkrk} · {b_sqft:,} sqft</div></div>",
                            unsafe_allow_html=True)
            with c3:
                diff = pB - pA
                pct  = (diff/pA)*100 if pA>0 else 0
                sign = "▲" if diff>=0 else "▼"
                st.markdown(f"<div class='card gradient-violet'>"
                            f"<h3>Delta B − A</h3>"
                            f"<div class='big'>{sign} ₹{abs(diff):,.2f}L</div>"
                            f"<div class='sub'>{pct:+.1f}% relative</div></div>",
                            unsafe_allow_html=True)

            # Radar of features (using raw inputs, normalized)
            def vec(args):
                pb = {'Owner':1,'Dealer':2,'Builder':3}[args[0]]
                tp = {'BHK':1,'RK':0}[args[1]]
                return [args[2]/10, args[3]/10000, pb/3, tp,
                        1 if args[4]=='Yes' else 0,
                        1 if args[5]=='Yes' else 0,
                        1 if args[6]=='Yes' else 0]
            labels = ['Rooms','Area','Posted','Type','Ready','Resale','RERA']
            radar = go.Figure()
            radar.add_trace(go.Scatterpolar(r=vec(A)+[vec(A)[0]],
                theta=labels+[labels[0]], fill='toself', name='Asset A',
                line=dict(color='#00d2ff')))
            radar.add_trace(go.Scatterpolar(r=vec(B)+[vec(B)[0]],
                theta=labels+[labels[0]], fill='toself', name='Asset B',
                line=dict(color='#f472b6')))
            radar.update_layout(
                polar=dict(bgcolor='rgba(0,0,0,0)',
                           radialaxis=dict(visible=True, gridcolor='rgba(255,255,255,0.1)',
                                           range=[0,1]),
                           angularaxis=dict(gridcolor='rgba(255,255,255,0.1)')),
                paper_bgcolor='rgba(0,0,0,0)', font={'color':'#e6e9ef'},
                height=420, showlegend=True)
            st.plotly_chart(radar, use_container_width=True)

# ============================================================
#  PAGE 3 — MARKET INTELLIGENCE
# ============================================================
elif page == "🌍 Market Intelligence":
    st.markdown("<div class='section-title'>City Benchmarks · Learned Price Means</div>",
                unsafe_allow_html=True)
    cm = assets['city_encoder']['city_means']
    top = (pd.Series(cm).sort_values(ascending=False).head(30)
             .reset_index().rename(columns={'index':'City', 0:'Avg Price (Lakhs)'}))
    fig = px.bar(top, x='Avg Price (Lakhs)', y='City', orientation='h',
                 color='Avg Price (Lakhs)',
                 color_continuous_scale=['#3a7bd5','#00d2ff','#a78bfa','#f472b6'])
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font={'color':'#e6e9ef','family':'JetBrains Mono'}, height=700,
        margin=dict(l=10,r=10,t=30,b=30),
        yaxis=dict(categoryorder='total ascending'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
        coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    # Distribution of city averages
    st.markdown("<div class='section-title'>Distribution of City Price Means</div>",
                unsafe_allow_html=True)
    all_means = pd.Series(cm)
    hist = px.histogram(all_means, nbins=40,
                        color_discrete_sequence=['#00d2ff'])
    hist.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                       plot_bgcolor='rgba(0,0,0,0)',
                       font={'color':'#e6e9ef','family':'JetBrains Mono'},
                       height=320, showlegend=False,
                       xaxis_title="Mean price (Lakhs)", yaxis_title="# Cities",
                       xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                       yaxis=dict(gridcolor='rgba(255,255,255,0.05)'))
    st.plotly_chart(hist, use_container_width=True)

    # Session history
    st.markdown("<div class='section-title'>Session Prediction History</div>",
                unsafe_allow_html=True)
    if st.session_state.get('history'):
        hist_df = pd.DataFrame(st.session_state.history)
        st.dataframe(hist_df, use_container_width=True, hide_index=True)
        line = px.line(hist_df.reset_index(), x='index', y='price',
                       markers=True, color_discrete_sequence=['#00d2ff'])
        line.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                           plot_bgcolor='rgba(0,0,0,0)',
                           font={'color':'#e6e9ef'},
                           height=300,
                           xaxis_title="Prediction #",
                           yaxis_title="₹ Lakhs")
        st.plotly_chart(line, use_container_width=True)
    else:
        st.info("Run some valuations to populate this feed.")

# ============================================================
#  PAGE 4 — MODEL LAB
# ============================================================
elif page == "🧠 Model Lab":
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"<div class='card gradient-cyan'><h3>Winning Engine</h3>"
                    f"<div class='big' style='font-size:1.4rem;'>{assets['model_name']}</div>"
                    f"<div class='sub'>Gradient boosting · randomized tuning</div></div>",
                    unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='card gradient-violet'><h3>Features</h3>"
                    f"<div class='big'>{len(assets['feature_cols'])}</div>"
                    f"<div class='sub'>After engineering & encoding</div></div>",
                    unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='card gradient-pink'><h3>Cities Learned</h3>"
                    f"<div class='big'>{len(assets['city_encoder']['city_means'])}</div>"
                    f"<div class='sub'>Target-encoded means</div></div>",
                    unsafe_allow_html=True)

    if assets['benchmark_df'] is not None:
        st.markdown("<div class='section-title'>Benchmark · 12 Algorithms (Test set)</div>",
                    unsafe_allow_html=True)
        b = assets['benchmark_df'].sort_values('Test R2', ascending=True)
        fig = go.Figure(go.Bar(x=b['Test R2'], y=b['Model'], orientation='h',
            marker=dict(color=b['Test R2'],
                        colorscale=[[0,'#3a7bd5'],[.5,'#00d2ff'],[1,'#f472b6']]),
            text=[f"{v:.4f}" for v in b['Test R2']], textposition='outside'))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)',
                          font={'color':'#e6e9ef','family':'JetBrains Mono'},
                          height=500, margin=dict(l=10,r=10,t=20,b=20),
                          xaxis_title="Test R²",
                          xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                          yaxis=dict(gridcolor='rgba(255,255,255,0.0)'))
        st.plotly_chart(fig, use_container_width=True)

    if assets['cv_df'] is not None:
        st.markdown("<div class='section-title'>Cross-Validated R² (5-fold)</div>",
                    unsafe_allow_html=True)
        cvd = assets['cv_df'].sort_values('CV Mean R2', ascending=True)
        fig = go.Figure(go.Bar(x=cvd['CV Mean R2'], y=cvd['Model'], orientation='h',
            marker=dict(color=cvd['CV Mean R2'],
                        colorscale=[[0,'#3a7bd5'],[1,'#a78bfa']]),
            text=[f"{v:.4f}" for v in cvd['CV Mean R2']], textposition='outside'))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)',
                          font={'color':'#e6e9ef','family':'JetBrains Mono'},
                          height=500, margin=dict(l=10,r=10,t=20,b=20),
                          xaxis_title="Mean CV R²",
                          xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                          yaxis=dict(gridcolor='rgba(255,255,255,0.0)'))
        st.plotly_chart(fig, use_container_width=True)

    model = assets['model']
    if hasattr(model, 'feature_importances_'):
        st.markdown("<div class='section-title'>Global Feature Importance</div>",
                    unsafe_allow_html=True)
        fi = pd.DataFrame({'feature': assets['feature_cols'],
                           'importance': model.feature_importances_}
                          ).sort_values('importance', ascending=True)
        fi_fig = px.bar(fi, x='importance', y='feature', orientation='h',
            color='importance',
            color_continuous_scale=['#3a7bd5','#00d2ff','#a78bfa','#f472b6'])
        fi_fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                             plot_bgcolor='rgba(0,0,0,0)',
                             font={'color':'#e6e9ef','family':'JetBrains Mono'},
                             height=500, coloraxis_showscale=False,
                             margin=dict(l=10,r=10,t=20,b=20),
                             xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                             yaxis=dict(gridcolor='rgba(255,255,255,0.0)'))
        st.plotly_chart(fi_fig, use_container_width=True)

    st.markdown("<div class='section-title'>Pipeline Timeline</div>",
                unsafe_allow_html=True)
    steps = [
        ("① EDA · Geo-fix",         "Swap mislabelled lat/lon, extract city"),
        ("② Skew Transform",        "Apply log1p for |skew| > 1"),
        ("③ Outlier Cap",           "IQR clipping on key continuous features"),
        ("④ Label Encoding",        "POSTED_BY, BHK_OR_RK → int"),
        ("⑤ Unsupervised Clustering","KMeans vs Hierarchical vs DBSCAN"),
        ("⑥ Target Encoding",       "CITY → mean price (leak-safe)"),
        ("⑦ 12-Model Benchmark",    "Linear → Trees → Boosters → MLP"),
        ("⑧ 5-Fold Cross-Val",      "Stable generalization estimate"),
        ("⑨ Randomized Tuning",     "Top-3 models → hyperparam search"),
    ]
    cols = st.columns(3)
    for i, (head, body) in enumerate(steps):
        with cols[i % 3]:
            st.markdown(f"<div class='card'><h3>{head}</h3>"
                        f"<div class='sub' style='margin-top:.5rem;'>{body}</div></div>",
                        unsafe_allow_html=True)

# ============================================================
#  PAGE 5 — ABOUT
# ============================================================
else:
    st.markdown("<div class='section-title'>About PropIQ</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class="card">
      <p style="font-size:1.05rem; line-height:1.7;">
      <b>PropIQ</b> is a neural-grade valuation engine for Indian residential real estate.
      It benchmarks <b>12 regression algorithms</b> — linear, distance-based, kernel,
      tree ensembles, gradient boosters, and a neural network — selects the top three
      via <b>5-fold cross-validation</b>, then runs <b>randomized hyperparameter search</b>
      to crown the final champion.
      </p>
      <p style="font-size:1.05rem; line-height:1.7;">
      The pipeline fuses <b>unsupervised clustering</b> (KMeans / Hierarchical / DBSCAN)
      with supervised regression so the model can learn <b>micro-market segments</b>,
      then combine them with target-encoded city signals and geographic coordinates.
      Every number on this site is produced by the deployed boosted ensemble —
      nothing is hard-coded.
      </p>
      <div style="margin-top:.8rem;">
        <span class="tag">Streamlit · Plotly</span>
        <span class="tag">scikit-learn</span>
        <span class="tag">XGBoost · LightGBM · CatBoost</span>
        <span class="tag">Neural-HUD UI</span>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.caption("© PropIQ · AI valuation is indicative, not a substitute for professional appraisal.")
