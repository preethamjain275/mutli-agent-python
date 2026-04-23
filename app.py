"""
ARIA — Industrial AI Copilot
Multi-Agent Self-Healing Factory Assistant
"""

import time
import streamlit as st
import plotly.graph_objects as go
import numpy as np

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ARIA · Industrial AI Copilot",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS — INDUSTRIAL HUD THEME
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&family=Rajdhani:wght@300;400;600;700&display=swap');

/* ── Base ── */
html, body, [class*="css"]  { font-family: 'Rajdhani', sans-serif; }
.stApp {
    background: #050b18;
    background-image:
        radial-gradient(ellipse at 15% 20%, rgba(0,212,255,0.06) 0%, transparent 55%),
        radial-gradient(ellipse at 85% 75%, rgba(255,107,53,0.06) 0%, transparent 55%),
        radial-gradient(ellipse at 50% 50%, rgba(0,255,136,0.02) 0%, transparent 70%);
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width:6px; }
::-webkit-scrollbar-track { background:#0a0f1e; }
::-webkit-scrollbar-thumb { background:#1e3a5f; border-radius:3px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #070e1f !important;
    border-right: 1px solid #0d2137;
}
[data-testid="stSidebar"] * { color: #8ba7c7 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #00d4ff !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 12px !important;
    letter-spacing: 2px;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #0d2137 0%, #0a3050 100%) !important;
    color: #00d4ff !important;
    border: 1px solid #00d4ff !important;
    border-radius: 4px !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 11px !important;
    letter-spacing: 1px !important;
    padding: 8px 16px !important;
    transition: all 0.3s ease !important;
    text-transform: uppercase !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #00d4ff20 0%, #00d4ff30 100%) !important;
    box-shadow: 0 0 20px rgba(0,212,255,0.4) !important;
    transform: translateY(-1px) !important;
}

/* Danger button */
.danger-btn .stButton > button {
    border-color: #ff2d55 !important;
    color: #ff2d55 !important;
}
.danger-btn .stButton > button:hover {
    box-shadow: 0 0 20px rgba(255,45,85,0.4) !important;
}

/* ── Inputs ── */
.stTextInput > div > div > input,
.stTextInput > div > div > input:focus {
    background: #0a1828 !important;
    color: #00d4ff !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 4px !important;
    font-family: 'Share Tech Mono', monospace !important;
}
.stTextInput label { color: #8ba7c7 !important; font-family: 'Rajdhani', sans-serif !important; }

/* ── Chat ── */
[data-testid="stChatInput"] > div {
    background: #0a1828 !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 6px !important;
}
[data-testid="stChatInput"] textarea {
    color: #00d4ff !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 13px !important;
}
[data-testid="stChatMessageContent"] {
    background: #0a1828 !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 6px !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: #0a1828;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 12px 16px;
}
[data-testid="stMetricLabel"] { color: #5a7a99 !important; font-size: 11px !important; letter-spacing: 2px; }
[data-testid="stMetricValue"] { color: #00d4ff !important; font-family: 'Share Tech Mono', monospace !important; }

/* ── Plotly charts ── */
.js-plotly-plot .plotly { border-radius: 8px; }

/* ── Divider ── */
hr { border-color: #0d2137 !important; }

/* ── Markdown headings ── */
h1,h2,h3 { font-family: 'Orbitron', monospace !important; color: #00d4ff !important; }

</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS — CUSTOM HTML BLOCKS
# ─────────────────────────────────────────────────────────────────────────────

def status_banner(status, risk):
    colors = {
        "NORMAL":   ("#00ff88", "#00ff8820", "#00ff8860"),
        "WARNING":  ("#ffb700", "#ffb70020", "#ffb70060"),
        "CRITICAL": ("#ff2d55", "#ff2d5520", "#ff2d5560"),
    }
    c, bg, glow = colors.get(status, colors["NORMAL"])
    pulse_anim = """
    @keyframes pulse {
        0%   { box-shadow: 0 0 10px GLOW; }
        50%  { box-shadow: 0 0 30px GLOW, 0 0 60px GLOW; }
        100% { box-shadow: 0 0 10px GLOW; }
    }
    @keyframes scanline {
        0%   { transform: translateX(-100%); }
        100% { transform: translateX(400%); }
    }
    """.replace("GLOW", glow)

    return f"""
    <style>{pulse_anim}</style>
    <div style="
        background: linear-gradient(135deg, #050b18 0%, {bg} 100%);
        border: 1px solid {c}40;
        border-left: 4px solid {c};
        border-radius: 8px;
        padding: 18px 28px;
        margin-bottom: 20px;
        animation: pulse 2s infinite;
        overflow: hidden;
        position: relative;
    ">
        <div style="
            position:absolute; top:0; left:0; width:60px; height:100%;
            background: linear-gradient(90deg, transparent, {c}20, transparent);
            animation: scanline 3s linear infinite;
        "></div>
        <div style="display:flex; align-items:center; justify-content:space-between;">
            <div>
                <span style="font-family:'Orbitron',monospace; font-size:22px; font-weight:900; color:{c}; letter-spacing:4px;">
                    ARIA
                </span>
                <span style="font-family:'Rajdhani',sans-serif; font-size:14px; color:#5a7a99; margin-left:12px; letter-spacing:2px;">
                    INDUSTRIAL AI COPILOT · MULTI-AGENT SYSTEM
                </span>
            </div>
            <div style="text-align:right;">
                <div style="font-family:'Orbitron',monospace; font-size:11px; color:#5a7a99; letter-spacing:2px;">SYSTEM STATUS</div>
                <div style="font-family:'Orbitron',monospace; font-size:20px; font-weight:700; color:{c}; letter-spacing:3px;">{status}</div>
            </div>
        </div>
    </div>
    """


def sensor_card(label, value, unit, low, high, warn, crit):
    # Choose color
    if isinstance(value, float) or isinstance(value, int):
        if value >= crit or (crit < warn and value <= crit):
            color = "#ff2d55"
        elif value >= warn or (warn < low and value <= warn):
            color = "#ffb700"
        else:
            color = "#00ff88"
    else:
        color = "#00d4ff"

    pct = min(100, max(0, int((float(value) - low) / (high - low) * 100)))
    bar_color = color

    return f"""
    <div style="
        background: #0a1828;
        border: 1px solid #1a2f4a;
        border-top: 3px solid {color};
        border-radius: 8px;
        padding: 14px 16px;
        margin-bottom: 8px;
    ">
        <div style="font-family:'Orbitron',monospace; font-size:9px; color:#5a7a99; letter-spacing:2px; margin-bottom:6px;">{label}</div>
        <div style="font-family:'Share Tech Mono',monospace; font-size:26px; color:{color}; line-height:1;">{value:.1f}<span style="font-size:13px; color:#5a7a99;"> {unit}</span></div>
        <div style="background:#0d2137; border-radius:2px; height:4px; margin-top:10px; overflow:hidden;">
            <div style="background:{bar_color}; width:{pct}%; height:100%; border-radius:2px; transition:width 0.5s ease;"></div>
        </div>
        <div style="display:flex; justify-content:space-between; margin-top:4px;">
            <span style="font-size:9px; color:#2a3a5c;">{low}</span>
            <span style="font-size:9px; color:#2a3a5c;">{high}</span>
        </div>
    </div>
    """


def agent_badge(name, status="active"):
    color = "#00ff88" if status == "active" else "#ffb700"
    return f"""
    <div style="
        display:inline-flex; align-items:center; gap:8px;
        background:#0a1828; border:1px solid {color}40;
        border-radius:4px; padding:6px 12px; margin:4px;
    ">
        <div style="width:8px;height:8px;border-radius:50%;background:{color};
             box-shadow:0 0 8px {color}; animation:pulse_dot 1.5s infinite;"></div>
        <span style="font-family:'Orbitron',monospace; font-size:9px; color:{color}; letter-spacing:1px;">{name}</span>
    </div>
    <style>
    @keyframes pulse_dot {{
        0%,100% {{ opacity:1; }} 50% {{ opacity:0.4; }}
    }}
    </style>
    """


def action_log_html(actions):
    level_colors = {
        "critical": "#ff2d55",
        "warning":  "#ffb700",
        "normal":   "#00ff88",
        "info":     "#00d4ff",
    }
    rows = ""
    for a in actions[::-1]:  # newest first
        c = level_colors.get(a["level"], "#00d4ff")
        rows += f"""
        <div style="display:flex; align-items:center; gap:12px; padding:8px 0;
                    border-bottom:1px solid #0d2137;">
            <span style="font-family:'Share Tech Mono'; font-size:11px; color:#2a4a6a; min-width:60px;">{a['time']}</span>
            <div style="width:6px;height:6px;border-radius:50%;background:{c};flex-shrink:0;"></div>
            <span style="font-family:'Rajdhani'; font-size:13px; color:{c};">{a['msg']}</span>
        </div>
        """
    return f"""
    <div style="background:#070e1f; border:1px solid #1a2f4a; border-radius:8px; padding:16px; max-height:280px; overflow-y:auto;">
        <div style="font-family:'Orbitron',monospace; font-size:10px; color:#5a7a99; letter-spacing:2px; margin-bottom:12px;">
            ⚡ ACTION LOG
        </div>
        {rows if rows else '<div style="color:#2a4a6a; font-size:12px;">No actions yet.</div>'}
    </div>
    """


def explanation_card(text, status):
    bcolor = {"NORMAL": "#00ff88", "WARNING": "#ffb700", "CRITICAL": "#ff2d55"}.get(status, "#00d4ff")
    return f"""
    <div style="
        background: linear-gradient(135deg, #070e1f 0%, #0a1828 100%);
        border: 1px solid {bcolor}30;
        border-left: 3px solid {bcolor};
        border-radius: 8px;
        padding: 20px;
        min-height: 120px;
    ">
        <div style="font-family:'Orbitron',monospace; font-size:10px; color:#5a7a99; letter-spacing:2px; margin-bottom:12px;">
            🧠 ARIA DIAGNOSIS
        </div>
        <div style="font-family:'Rajdhani',sans-serif; font-size:15px; color:#c8dff0; line-height:1.6;">
            {text}
        </div>
    </div>
    """


# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY HELPERS
# ─────────────────────────────────────────────────────────────────────────────

PLOT_LAYOUT = dict(
    paper_bgcolor="#070e1f",
    plot_bgcolor="#070e1f",
    font=dict(family="Share Tech Mono", color="#5a7a99"),
    margin=dict(l=10, r=10, t=36, b=10),
)


def risk_gauge(risk_level):
    color = "#00ff88" if risk_level < 40 else "#ffb700" if risk_level < 75 else "#ff2d55"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_level,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "FAILURE RISK", "font": {"color": "#5a7a99", "size": 11, "family": "Orbitron"}},
        number={"suffix": "%", "font": {"color": color, "size": 48, "family": "Orbitron"}},
        gauge={
            "axis": {
                "range": [0, 100],
                "tickwidth": 1,
                "tickcolor": "#1e3a5f",
                "tickfont": {"size": 10, "color": "#2a4a6a"},
            },
            "bar": {"color": color, "thickness": 0.28},
            "bgcolor": "#0a1828",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40],   "color": "rgba(0,255,136,0.08)"},
                {"range": [40, 75],  "color": "rgba(255,183,0,0.08)"},
                {"range": [75, 100], "color": "rgba(255,45,85,0.08)"},
            ],
            "threshold": {
                "line": {"color": color, "width": 3},
                "thickness": 0.85,
                "value": risk_level,
            },
        },
    ))
    fig.update_layout(**PLOT_LAYOUT, height=260)
    return fig


def timeseries_chart(history):
    n = len(history)
    xs = list(range(n))

    temps  = [h["temperature"] for h in history]
    vibs   = [h["vibration"] * 100 for h in history]   # scale ×100 for visibility
    press  = [h["pressure"] for h in history]
    risks  = [h.get("risk", 0) for h in history]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=xs, y=temps, mode="lines", name="Temp (°C)",
        line=dict(color="#ff6b35", width=2),
        fill="tozeroy", fillcolor="rgba(255,107,53,0.05)",
    ))
    fig.add_trace(go.Scatter(
        x=xs, y=press, mode="lines", name="Pressure (PSI)",
        line=dict(color="#00d4ff", width=2),
        fill="tozeroy", fillcolor="rgba(0,212,255,0.05)",
    ))
    fig.add_trace(go.Scatter(
        x=xs, y=vibs, mode="lines", name="Vibration ×100",
        line=dict(color="#b44fff", width=1.5, dash="dot"),
    ))
    fig.add_trace(go.Scatter(
        x=xs, y=risks, mode="lines", name="Risk %",
        line=dict(color="#ff2d55", width=2),
        yaxis="y2",
    ))

    fig.update_layout(
        **PLOT_LAYOUT,
        height=260,
        title=dict(text="LIVE SENSOR FEED", font=dict(size=11, color="#5a7a99", family="Orbitron"), x=0),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(gridcolor="#0d2137", zeroline=False, title=""),
        yaxis2=dict(
            overlaying="y", side="right",
            range=[0, 100], gridcolor="#0d2137",
            zeroline=False, title="",
            tickfont=dict(color="#ff2d55"),
        ),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, x=0,
            font=dict(size=10), bgcolor="rgba(0,0,0,0)",
        ),
        hovermode="x unified",
    )
    return fig


def feature_importance_chart(importance):
    labels = list(importance.keys())
    values = list(importance.values())
    colors_bar = ["#ff6b35", "#b44fff", "#00d4ff", "#00ff88", "#ffb700"]

    fig = go.Figure(go.Bar(
        x=values, y=labels,
        orientation="h",
        marker=dict(color=colors_bar[:len(labels)],
                    line=dict(color="rgba(0,0,0,0)", width=0)),
        text=[f"{v:.2f}" for v in values],
        textposition="outside",
        textfont=dict(color="#5a7a99", size=10),
    ))
    fig.update_layout(
        **PLOT_LAYOUT,
        height=200,
        title=dict(text="FEATURE IMPORTANCE", font=dict(size=11, color="#5a7a99", family="Orbitron"), x=0),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, max(values)*1.3]),
        yaxis=dict(gridcolor="#0d2137", zeroline=False, tickfont=dict(size=11)),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# MODEL LOADING (cached — trains once)
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="⚙️ Training ML model…")
def load_pipeline():
    from ml_model import train_model
    return train_model()


# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "sensor_history":  [],
        "actions_log":     [],
        "chat_messages":   [],
        "explanation":     "System initialising… Click **▶ Refresh** to start.",
        "prediction":      {"risk_level": 0, "status": "NORMAL",
                            "failure_type": "None", "time_to_failure": "N/A",
                            "feature_importance": {}},
        "sensor_data":     {"temperature": 70.0, "vibration": 0.3,
                            "pressure": 100.0, "rpm": 1500, "current": 10.0,
                            "timestamp": "--:--:--"},
        "live_mode":       False,
        "failure_mode":    False,
        "failure_intensity": 0.5,
        "api_key":         "",
        "cycle_count":     0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()
pipeline = load_pipeline()

from agents import FactoryAgentSystem
agent_system = FactoryAgentSystem(pipeline)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ CONTROLS")
    st.divider()

    st.markdown("**GROQ API KEY** *(optional)*")
    api_key_input = st.text_input(
        "Groq API Key", type="password",
        value=st.session_state.api_key,
        placeholder="gsk_...",
        label_visibility="collapsed",
    )
    if api_key_input != st.session_state.api_key:
        st.session_state.api_key = api_key_input

    st.caption("Free key at groq.com — leave blank for offline mode")
    st.divider()

    st.markdown("**LIVE MODE**")
    live = st.toggle("Auto-refresh (2s)", value=st.session_state.live_mode)
    if live != st.session_state.live_mode:
        st.session_state.live_mode = live

    st.divider()
    st.markdown("**MACHINE STATE**")

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("▶ Normal"):
            st.session_state.failure_mode = False

    with col_b:
        if st.button("🔥 Failure"):
            st.session_state.failure_mode = True

    if st.session_state.failure_mode:
        intensity = st.slider(
            "Failure Intensity", 0.1, 1.0,
            value=st.session_state.failure_intensity, step=0.1,
        )
        st.session_state.failure_intensity = intensity

    st.divider()
    if st.button("▶ Refresh Now"):
        pass  # triggers a rerun which runs the cycle below

    st.divider()
    st.markdown("**AGENT STATUS**")
    for name in ["MonitoringAgent", "PredictionAgent", "DecisionAgent", "ActionAgent"]:
        st.markdown(agent_badge(name), unsafe_allow_html=True)

    st.divider()
    st.markdown(
        '<div style="font-family:Share Tech Mono;font-size:10px;color:#2a4a6a;line-height:1.8;">'
        f'Cycle #{st.session_state.cycle_count}<br>'
        f'History: {len(st.session_state.sensor_history)} pts<br>'
        f'Alerts: {len(st.session_state.actions_log)}<br>'
        '</div>',
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────────────────────────────────────
# RUN AGENT CYCLE on every render (live) or on manual refresh
# ─────────────────────────────────────────────────────────────────────────────
result = agent_system.run_cycle(
    failure_mode=st.session_state.failure_mode,
    failure_intensity=st.session_state.failure_intensity,
    api_key=st.session_state.api_key,
)

sd   = result["sensor_data"]
pred = result["prediction"]
expl = result["explanation"]
acts = result["actions"]

# Update session state
st.session_state.sensor_data  = sd
st.session_state.prediction   = pred
st.session_state.explanation  = expl
st.session_state.actions_log  = (acts + st.session_state.actions_log)[:40]
st.session_state.cycle_count += 1

# Add to history (keep last 40 points)
hist_entry = dict(sd)
hist_entry["risk"] = pred["risk_level"]
st.session_state.sensor_history.append(hist_entry)
if len(st.session_state.sensor_history) > 40:
    st.session_state.sensor_history = st.session_state.sensor_history[-40:]

sd   = st.session_state.sensor_data
pred = st.session_state.prediction


# ─────────────────────────────────────────────────────────────────────────────
# MAIN LAYOUT
# ─────────────────────────────────────────────────────────────────────────────

# ── Header ──
st.markdown(status_banner(pred["status"], pred["risk_level"]), unsafe_allow_html=True)

# ── Sensor cards ──
cols = st.columns(5)
sensor_cfg = [
    ("TEMPERATURE", "temperature", "°C",  50, 120, 85,  95),
    ("VIBRATION",   "vibration",   "mm/s", 0,   2, 0.7, 1.0),
    ("PRESSURE",    "pressure",    "PSI",  50, 130, 85,  75),
    ("RPM",         "rpm",         "rpm", 1200,2000,1650,1750),
    ("CURRENT",     "current",     "A",    5,   25, 13,  16),
]
for i, (label, key, unit, lo, hi, warn, crit) in enumerate(sensor_cfg):
    with cols[i]:
        st.markdown(sensor_card(label, sd[key], unit, lo, hi, warn, crit), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Risk gauge + Time series ──
col1, col2 = st.columns([1, 2])

with col1:
    st.plotly_chart(risk_gauge(pred["risk_level"]), use_container_width=True, config={"displayModeBar": False})

    # Prediction details
    risk = pred["risk_level"]
    rc   = "#00ff88" if risk < 40 else "#ffb700" if risk < 75 else "#ff2d55"
    st.markdown(f"""
    <div style="background:#0a1828; border:1px solid #1a2f4a; border-radius:8px; padding:14px;">
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div>
                <div style="font-family:'Orbitron',monospace;font-size:9px;color:#2a4a6a;letter-spacing:1px;">FAILURE TYPE</div>
                <div style="font-family:'Rajdhani';font-size:13px;color:{rc};margin-top:4px;">{pred['failure_type']}</div>
            </div>
            <div>
                <div style="font-family:'Orbitron',monospace;font-size:9px;color:#2a4a6a;letter-spacing:1px;">TIME TO FAILURE</div>
                <div style="font-family:'Share Tech Mono';font-size:13px;color:{rc};margin-top:4px;">{pred['time_to_failure']}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    if len(st.session_state.sensor_history) > 1:
        st.plotly_chart(timeseries_chart(st.session_state.sensor_history),
                        use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Live chart will appear after first data points…")

    # Feature importance
    if pred.get("feature_importance"):
        st.plotly_chart(feature_importance_chart(pred["feature_importance"]),
                        use_container_width=True, config={"displayModeBar": False})

st.markdown("<br>", unsafe_allow_html=True)

# ── ARIA Explanation + Action Log ──
col3, col4 = st.columns([3, 2])

with col3:
    st.markdown(explanation_card(st.session_state.explanation, pred["status"]),
                unsafe_allow_html=True)

with col4:
    st.markdown(action_log_html(st.session_state.actions_log), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Chat with ARIA ──
st.markdown("""
<div style="font-family:'Orbitron',monospace; font-size:11px; color:#5a7a99; letter-spacing:3px; margin-bottom:12px;">
    💬 CHAT WITH ARIA — Ask anything about your factory
</div>
""", unsafe_allow_html=True)

# Display chat history
for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"],
                         avatar="🏭" if msg["role"] == "assistant" else "👷"):
        st.markdown(f'<div style="font-family:Rajdhani;font-size:14px;color:#c8dff0;">{msg["content"]}</div>',
                    unsafe_allow_html=True)

# Chat input
if prompt := st.chat_input("Ask ARIA: 'Why did machine stop?' · 'What action should I take?' · 'What is the risk?'"):
    # Add user message
    st.session_state.chat_messages.append({"role": "user", "content": prompt})

    with st.chat_message("user", avatar="👷"):
        st.markdown(f'<div style="font-family:Rajdhani;font-size:14px;color:#c8dff0;">{prompt}</div>',
                    unsafe_allow_html=True)

    # Get ARIA response
    with st.chat_message("assistant", avatar="🏭"):
        with st.spinner("ARIA reasoning…"):
            answer = agent_system.decision_agent(
                st.session_state.sensor_data,
                st.session_state.prediction,
                question=prompt,
                api_key=st.session_state.api_key,
            )
        st.markdown(f'<div style="font-family:Rajdhani;font-size:14px;color:#c8dff0;">{answer}</div>',
                    unsafe_allow_html=True)
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})


# ─────────────────────────────────────────────────────────────────────────────
# AUTO-REFRESH LOOP
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.live_mode:
    time.sleep(2)
    st.rerun()
