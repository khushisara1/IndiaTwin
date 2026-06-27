import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ClimaTwin India",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Load custom CSS ──────────────────────────────────────────────────────────
def load_css():
    with open("assets/style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()


# ── Sidebar — Mission Control Panel ─────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛰️ ClimaTwin India")
    st.caption("AI DIGITAL TWIN · v0.1 · ISRO")
    st.divider()

    st.markdown("**DATA FEEDS**")
    # Use custom animated dots via HTML
    st.markdown("""
    <div style="font-size:13px; line-height:2.2; color:#8BA0C0">
        <div><span class="ct-dot-live"></span>IMD Gridded Rainfall</div>
        <div><span class="ct-dot-live"></span>IMD Max / Min Temp</div>
        <div><span class="ct-dot-warn"></span>ERA5 Reanalysis (6h lag)</div>
        <div><span class="ct-dot-err"></span>INSAT MOSDAC SST</div>
        <div><span class="ct-dot-off"></span>Bhuvan Land Use</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("**PILOT REGION**")
    st.markdown("""
    <div style="font-size:12px; color:#8BA0C0; line-height:1.8">
        Western Ghats<br>
        <span style="font-family:'JetBrains Mono',monospace; font-size:11px; color:#00B4D8">
        8°N – 18°N · 73°E – 80°E
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("**MODEL STATUS**")
    st.progress(0.84, text="ConvLSTM confidence: 84%")
    st.progress(0.91, text="TFT skill score: 91%")

    st.divider()
    st.caption("LAST SYNC · 06:30 UTC")
    st.caption("ISRO · IMD · ERA5")


# ── Animated Header Banner ───────────────────────────────────────────────────
components.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=JetBrains+Mono:wght@400&display=swap');
.header {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #080E1E 0%, #0B1E3A 60%, #0B3D91 100%);
    border: 1px solid rgba(0,180,216,0.2);
    border-radius: 12px;
    padding: 20px 28px;
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 4px;
}
.header::after {
    content: "";
    position: absolute;
    top: 0; left: -100%; width: 60%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(0,180,216,0.12), rgba(0,180,216,0.22), rgba(0,180,216,0.12), transparent);
    animation: scanline 2.2s ease-out 0.3s 1 forwards;
    pointer-events: none;
}
@keyframes scanline { 0%{left:-60%} 100%{left:110%} }
.icon { font-size: 38px; }
.title { font-family: 'Space Grotesk', sans-serif; font-size: 22px; font-weight: 700; color: #E8EEF8; margin-bottom: 3px; }
.subtitle { font-family: 'Space Grotesk', sans-serif; font-size: 13px; color: #7EB3E8; font-weight: 400; }
.right { margin-left: auto; text-align: right; }
.tag { font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #00B4D8; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 6px; }
.live { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; color: #2ECC71; font-family: 'JetBrains Mono', monospace; }
.live-dot { width: 7px; height: 7px; border-radius: 50%; background: #2ECC71; animation: blink 2s infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
</style>
<div class="header">
    <div class="icon">🛰️</div>
    <div>
        <div class="title">AI-Powered Digital Twin of India's Climate</div>
        <div class="subtitle">Integrating IMD · INSAT · MOSDAC · ERA5 for national climate intelligence</div>
    </div>
    <div class="right">
        <div class="tag">Atmanirbhar Climate Intelligence</div>
        <div class="live"><span class="live-dot"></span>LIVE · Jun 27 2026 · 06:30 UTC</div>
    </div>
</div>
""", height=100)


# ── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️  Live Map",
    "📈  AI Forecast",
    "🎛️  What-If Simulator",
    "✅  Validation"
])


# ────────────────────────────────────────────────────────────────────────────
# TAB 1 — LIVE MAP
# ────────────────────────────────────────────────────────────────────────────
with tab1:
    # Metric row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Rainfall (24h)", "12.4 mm",  "+3.1 vs normal")
    c2.metric("Max Temperature",    "38.2 °C",  "+2.4°C anomaly")
    c3.metric("Active Alerts",      "3",         "2 rain · 1 heat")
    c4.metric("Model Confidence",   "84%",       "↑ High skill")

    # Section divider
    st.markdown('<div class="ct-divider">LIVE CLIMATE MAP · WESTERN GHATS</div>',
                unsafe_allow_html=True)

    # Map layer selector
    layer = st.radio("Map layer", ["Rainfall", "Max Temp", "Anomaly", "Satellite LST"],
                     horizontal=True, label_visibility="collapsed")

    # ── Folium map (replace with your real data overlay) ──────────────────
    import folium
    import requests
    from streamlit_folium import st_folium

    @st.cache_data(ttl=3600)
    def get_india_geojson():
        url = "https://raw.githubusercontent.com/geohacker/india/master/state/india_state.geojson"
        return requests.get(url).json()

    india_geo = get_india_geojson()

    m = folium.Map(location=[22.5, 82.0], zoom_start=5,
               tiles="CartoDB dark_matter",
               min_zoom=4, max_zoom=10)
    
    m.fit_bounds([[6.5, 68.0], [37.5, 97.5]])

    folium.GeoJson(
        india_geo,
        style_function=lambda f: {
            "fillColor":   "#0B3D91",
            "color":       "#00B4D8",
            "weight":      0.7,
            "fillOpacity": 0.15,
        }
    ).add_to(m)

    # Alert markers
    folium.CircleMarker(
        [11.25, 75.77], radius=16, color="#FF4444",
        fill=True, fill_opacity=0.25, weight=2,
        popup=folium.Popup("<b>Heavy Rain</b><br>Kozhikode · 47 mm/6h", max_width=200)
    ).add_to(m)
    folium.CircleMarker(
        [11.60, 76.08], radius=13, color="#FF6B35",
        fill=True, fill_opacity=0.25, weight=2,
        popup=folium.Popup("<b>Heatwave Watch</b><br>Wayanad · 42°C forecast", max_width=200)
    ).add_to(m)
    folium.CircleMarker(
        [10.80, 76.50], radius=18, color="#FF4444",
        fill=True, fill_opacity=0.20, weight=2,
        popup=folium.Popup("<b>Heavy Rain</b><br>Thrissur · 38 mm/6h", max_width=200)
    ).add_to(m)

    st_folium(m, width=None, height=440, returned_objects=[])

    # Alerts
    st.markdown('<div class="ct-divider">ACTIVE ALERTS</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        st.error("🌧️ **Heavy Rainfall** — Kozhikode. 47 mm expected next 6h. Landslide watch active.")
        st.error("🌧️ **Heavy Rainfall** — Thrissur. 38 mm expected next 6h.")
    with col_b:
        st.warning("🌡️ **Heatwave Watch** — Wayanad. 42°C forecast for tomorrow.")
        st.info("ℹ️ Model last updated 06:30 UTC. Next run at 12:30 UTC.")


# ────────────────────────────────────────────────────────────────────────────
# TAB 2 — AI FORECAST
# ────────────────────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="ct-divider">7-DAY FORECAST · WESTERN GHATS</div>',
                unsafe_allow_html=True)

    days  = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    rain  = [12, 18, 41, 8, 1, 5, 14]
    tmax  = [34, 33, 31, 35, 38, 37, 34]
    tmin  = [28, 27, 26, 28, 29, 28, 27]
    icons = ["🌧️", "🌧️", "⛈️", "🌥️", "☀️", "🌥️", "🌧️"]

    cols = st.columns(7)
    for i, col in enumerate(cols):
        with col:
            today_style = "border:1px solid #00B4D8; border-radius:10px; padding:10px; text-align:center;" if i==0 else "border:1px solid rgba(0,180,216,0.1); border-radius:10px; padding:10px; text-align:center;"
            st.markdown(f"""
            <div style="{today_style} background:#0D1526">
                <div style="font-size:10px;color:#8BA0C0;font-family:'JetBrains Mono',monospace">
                    {'TODAY' if i==0 else days[i]}
                </div>
                <div style="font-size:24px; margin:4px 0">{icons[i]}</div>
                <div style="font-size:15px;font-weight:600;color:#00B4D8;font-family:'Space Grotesk',sans-serif">{rain[i]} mm</div>
                <div style="font-size:11px;color:#8BA0C0">{tmax[i]}° / {tmin[i]}°</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="ct-divider">CONVLSTM RAINFALL FORECAST</div>',
                unsafe_allow_html=True)

    import plotly.graph_objects as go
    upper = [r * 1.15 for r in rain]
    lower = [r * 0.85 for r in rain]

    fig = go.Figure([
        go.Scatter(x=days + days[::-1], y=upper + lower[::-1],
                   fill='toself',
                   fillcolor='rgba(0,180,216,0.08)',
                   line=dict(color='rgba(0,0,0,0)'),
                   name='Confidence band'),
        go.Scatter(x=days, y=rain, mode='lines+markers',
                   line=dict(color='#00B4D8', width=2.5),
                   marker=dict(size=7, color='#00B4D8',
                               line=dict(color='#080E1E', width=2)),
                   name='Forecast (mm)')
    ])
    fig.update_layout(
        height=260,
        plot_bgcolor='#0D1526',
        paper_bgcolor='#0D1526',
        font=dict(family='Inter', color='#8BA0C0', size=12),
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#8BA0C0')),
        xaxis=dict(gridcolor='rgba(0,180,216,0.07)', tickfont=dict(color='#8BA0C0')),
        yaxis=dict(gridcolor='rgba(0,180,216,0.07)', tickfont=dict(color='#8BA0C0'),
                   title=dict(text='mm/day', font=dict(color='#8BA0C0')))
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="ct-divider">DISTRICT CONFIDENCE SCORES</div>',
                unsafe_allow_html=True)
    districts = {"Kozhikode": 0.91, "Wayanad": 0.86, "Palakkad": 0.78, "Thrissur": 0.72}
    for d, c in districts.items():
        st.progress(c, text=f"{d} — {int(c*100)}%")


# ────────────────────────────────────────────────────────────────────────────
# TAB 3 — WHAT-IF SIMULATOR
# ────────────────────────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="ct-divider">SCENARIO CONTROLS</div>',
                unsafe_allow_html=True)
    st.caption("Perturb climate inputs and observe the AI twin's response across impact sectors.")

    col_ctrl, col_impact = st.columns([1, 1.4])

    with col_ctrl:
        temp_delta = st.slider("🌡️  Temperature delta (°C)",    -3.0, 5.0,  0.0,  0.5)
        rain_delta = st.slider("🌧️  Rainfall change (%)",       -50,  50,   0,    5)
        year_proj  = st.slider("📅  Projection horizon",        2025, 2100, 2050, 5)
        st.button("Reset to baseline")

    with col_impact:
        drought = round(20 + temp_delta * 9  - rain_delta * 0.4)
        flood   = round(-5 + rain_delta * 0.5 - temp_delta * 2)
        crop    = round(15 + temp_delta * 5  - rain_delta * 0.3)

        d_cls = "danger" if drought > 15 else "warn" if drought > 0 else "safe"
        f_cls = "danger" if flood > 10   else "warn" if flood > 0  else "safe"
        c_cls = "danger" if crop > 20    else "warn" if crop > 0   else "safe"

        st.markdown(f"""
        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:6px">
            <div class="ct-impact {d_cls}">
                <div class="ct-impact-icon">🏜️</div>
                <div class="ct-impact-label">Drought risk</div>
                <div class="ct-impact-value">{drought:+d}%</div>
                <div class="ct-impact-sub">vs 2024 baseline</div>
            </div>
            <div class="ct-impact {f_cls}">
                <div class="ct-impact-icon">🌊</div>
                <div class="ct-impact-label">Flood probability</div>
                <div class="ct-impact-value">{flood:+d}%</div>
                <div class="ct-impact-sub">major events</div>
            </div>
            <div class="ct-impact {c_cls}">
                <div class="ct-impact-icon">🌾</div>
                <div class="ct-impact-label">Crop stress</div>
                <div class="ct-impact-value">{crop:+d}%</div>
                <div class="ct-impact-sub">area affected</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div style="margin-top:12px; padding:12px 14px; background:#0D1526;
                    border:1px solid rgba(0,180,216,0.15); border-radius:8px;
                    font-size:12px; color:#8BA0C0; font-family:'JetBrains Mono',monospace">
            SCENARIO: Temp {temp_delta:+.1f}°C · Rain {rain_delta:+d}% · Horizon {year_proj}<br>
            <span style="color:#00B4D8">ConvLSTM perturbed inference · indicative only</span>
        </div>
        """, unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# TAB 4 — VALIDATION
# ────────────────────────────────────────────────────────────────────────────
with tab4:
    import pandas as pd, numpy as np
    import plotly.express as px

    st.markdown('<div class="ct-divider">MODEL PERFORMANCE · JUNE 2026 HOLDOUT</div>',
                unsafe_allow_html=True)

    df = pd.DataFrame({
        "Variable":  ["Rainfall", "Max Temp", "Min Temp", "Extreme Rain"],
        "Model":     ["ConvLSTM", "TFT", "TFT", "ConvLSTM"],
        "RMSE":      ["2.84 mm",  "1.12°C", "1.38°C", "6.21 mm"],
        "MAE":       ["1.92 mm",  "0.78°C", "0.94°C", "4.45 mm"],
        "Bias":      ["+0.31",    "−0.14",  "+0.22",  "+1.10"],
        "Corr r":    [0.82, 0.91, 0.88, 0.71],
        "Skill":     ["✅ Good",   "✅ Good", "✅ Good", "⚠️ Fair"],
    })
    st.dataframe(df, use_container_width=True, hide_index=True)

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        st.markdown('<div class="ct-divider">PREDICTED vs OBSERVED · RAINFALL</div>',
                    unsafe_allow_html=True)
        np.random.seed(42)
        obs  = np.random.exponential(10, 80)
        pred = obs * np.random.normal(1, 0.12, 80)
        fig  = px.scatter(x=obs, y=pred,
                          labels={"x": "Observed (mm/day)", "y": "Predicted (mm/day)"},
                          trendline="ols",
                          color_discrete_sequence=["#00B4D8"])
        fig.update_layout(height=300, plot_bgcolor='#0D1526', paper_bgcolor='#0D1526',
                          font=dict(color='#8BA0C0'),
                          margin=dict(l=10, r=10, t=10, b=10),
                          xaxis=dict(gridcolor='rgba(0,180,216,0.07)'),
                          yaxis=dict(gridcolor='rgba(0,180,216,0.07)'))
        st.plotly_chart(fig, use_container_width=True)

    with col_v2:
        st.markdown('<div class="ct-divider">ERROR DISTRIBUTION · TEMPERATURE</div>',
                    unsafe_allow_html=True)
        errors = np.random.normal(0.14, 1.12, 500)
        fig2   = px.histogram(x=errors, nbins=35,
                              labels={"x": "Residual error (°C)"},
                              color_discrete_sequence=["#1557CC"])
        fig2.update_layout(height=300, plot_bgcolor='#0D1526', paper_bgcolor='#0D1526',
                           font=dict(color='#8BA0C0'),
                           margin=dict(l=10, r=10, t=10, b=10),
                           xaxis=dict(gridcolor='rgba(0,180,216,0.07)'),
                           yaxis=dict(gridcolor='rgba(0,180,216,0.07)'),
                           showlegend=False)
        fig2.add_vline(x=0.14, line_color="#FF6B35",
                       annotation_text="bias +0.14°C",
                       annotation_font_color="#FF6B35")
        st.plotly_chart(fig2, use_container_width=True)