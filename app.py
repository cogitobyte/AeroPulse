import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import streamlit as st
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import time
import plotly.graph_objects as go

# --- Page Configuration (Wide Canvas Enforcement) ---
st.set_page_config(
    page_title="Atmospheric Synthesis Core",
    page_icon="🌪️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Enhanced CSS for Spacious Dashboard Aesthetics ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #e0e0e0; }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3.5em;
        background: linear-gradient(90deg, #4facfe, #00f2fe);
        color: white;
        font-weight: bold;
        border: none;
        transition: 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(79, 172, 254, 0.4);
        color: #0e1117;
    }
    
    /* UI Typography */
    .visual-header {
        font-size: 0.8rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        font-weight: bold;
        margin-bottom: 20px;
        z-index: 20;
        position: relative;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5);
    }

    /* City Pillar Badge Grid */
    .pillar-label {
        font-size: 0.65rem;
        color: #d0d0d0;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
        text-align: center;
        font-weight: 600;
        z-index: 20;
        position: relative;
    }
    .status-pill {
        padding: 10px 5px;
        border-radius: 12px;
        text-align: center;
        font-weight: bold;
        font-size: 0.7rem;
        color: white;
        text-transform: uppercase;
        z-index: 20;
        position: relative;
        border: 1px solid rgba(255,255,255,0.15);
        box-shadow: 0 4px 15px rgba(0,0,0,0.5);
    }
    .pill-green { background-color: #2e7d32; }
    .pill-amber { background-color: #ef6c00; }
    .pill-red { background-color: #c62828; }

    /* Neural Aura Card Base */
    .aura-card {
        padding: 30px;
        border-radius: 24px;
        border: 1px solid #30363d;
        text-align: center;
        margin-bottom: 20px;
        min-height: 480px;
        position: relative;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        align-items: center;
        transition: all 1s ease;
    }

    /* Particle Layer */
    .particle-layer {
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        z-index: 5;
        pointer-events: none;
    }
    .particle {
        position: absolute;
        border-radius: 50%;
        opacity: 0.7;
    }

    /* Animation Physics Engine */
    @keyframes horizon-sweep {
        0% { transform: translateX(-100px); opacity: 0; }
        10% { opacity: 0.8; }
        90% { opacity: 0.8; }
        100% { transform: translateX(600px); opacity: 0; }
    }
    @keyframes haze-swirl {
        0% { transform: translate(0, 0) scale(1); }
        33% { transform: translate(40px, -20px) scale(1.1); }
        66% { transform: translate(-20px, 30px) scale(0.9); }
        100% { transform: translate(0, 0) scale(1); }
    }
    @keyframes inversion-vibrate {
        0% { transform: translate(0, 0); }
        25% { transform: translate(2px, -2px); }
        50% { transform: translate(-2px, 2px); }
        75% { transform: translate(1px, -1px); }
        100% { transform: translate(0, 450px); opacity: 0; }
    }

    /* High-Fidelity Atmospheric Gradients */
    .sky-clean { background: linear-gradient(180deg, #3a7bd5 0%, #3a6073 100%); border-color: #4facfe; box-shadow: 0 0 30px rgba(79, 172, 254, 0.4); }
    .sky-haze { background: linear-gradient(180deg, #b5af9b 0%, #2c3e50 100%); border-color: #fbc02d; box-shadow: 0 0 30px rgba(251, 192, 45, 0.3); }
    .sky-severe { background: linear-gradient(180deg, #141414 0%, #282522 100%); border-color: #b71c1c; box-shadow: 0 0 40px rgba(183, 28, 28, 0.4); }

    .status-banner {
        padding: 15px;
        border-radius: 12px;
        margin-top: 15px;
        font-weight: bold;
        text-align: center;
        font-size: 1rem;
        box-shadow: 0 4px 10px rgba(0,0,0,0.3);
    }
    .banner-green { background: #1b5e20; color: #c8e6c9; }
    .banner-yellow { background: #fbc02d; color: #212121; }
    .banner-red { background: #b71c1c; color: #ffcdd2; }
    </style>
    """, unsafe_allow_html=True)

# --- Asset Management System (High-Performance Deferred Load) ---
@st.cache_resource
def load_multi_model_registry():
    """Load model registry and pre-processing artifacts for the core team portfolio."""
    try:
        import tensorflow as tf
    except ImportError:
        tf = None
    registry = {}
    scaler = None
    artifacts_dir = Path("artifacts")
    scaler_path = artifacts_dir / "best_scaler.pkl"
    if scaler_path.exists():
        scaler = joblib.load(scaler_path)
    model_files = {
        "ANN (Baseline)": "ann_model.h5",
        "LSTM (Temporal)": "lstm_model.h5",
        "Bi-LSTM (Advanced Bidirectional)": "bilstm_model.h5"
    }
    if tf is not None:
        for name, file in model_files.items():
            path = artifacts_dir / file
            if path.exists():
                try:
                    registry[name] = tf.keras.models.load_model(path, compile=False)
                except Exception as e:
                    st.error(f"Failed to initialize {name}: {e}")
            else:
                st.warning(f"Artifact missing: {file}")
    return registry, scaler

registry, scaler = load_multi_model_registry()

# --- Unified Application State ---
if 'last_inference' not in st.session_state:
    st.session_state.last_inference = None

# --- Main Page Branding & Global Selection ---
st.title("🌪️ Atmospheric Synthesis Core")
st.markdown("---")

# Spanning Model Selection positioned above Tabs
m_col1, m_col2 = st.columns([4, 1])
with m_col1:
    selected_model = st.selectbox(
        "Inference Architecture",
        options=["All Models (Ensemble Consensus)"] + list(registry.keys()),
        help="Select a specific neural architecture or an ensemble consensus average."
    )
with m_col2:
    st.write(" ") # Padding for alignment
    if st.button("🔄 Refresh System"):
        st.cache_resource.clear()
        st.session_state.last_inference = None
        st.rerun()

tab1, tab2 = st.tabs(["🚀 Real-time Prediction", "📊 Model Comparison"])

# --- TAB 1: Real-time Prediction (Balanced 3-Column Work Grid) ---
with tab1:
    col1, col2, col3 = st.columns([1, 1.3, 1.3], gap="large")
    
    # COLUMN 1: Environmental Telemetry Inputs
    with col1:
        st.subheader("📡 Telemetry")
        pm10 = st.slider("PM10 (ug/m³)", 0.0, 500.0, 55.0)
        no2 = st.slider("NO2 (ug/m³)", 0.0, 200.0, 35.0)
        so2 = st.slider("SO2 (ug/m³)", 0.0, 150.0, 12.0)
        ws = st.slider("Wind Speed (m/s)", 0.0, 15.0, 2.8)
        month = st.selectbox("Season/Month", range(1, 13), index=5)
        hour = st.selectbox("Time of Day (24h)", range(24), index=12)
        predict_btn = st.button("RUN NEURAL INFERENCE")

    # PREDICTION EXECUTION BLOCK
    if predict_btn:
        if not registry or scaler is None:
            st.error("Neural artifacts missing.")
        else:
            with st.spinner("Analyzing atmospheric fidelity..."):
                p_int = pm10 * 100.0
                d_int = pm10 / (ws + 0.1)
                raw_feat = np.array([[pm10, no2, so2, ws, month, hour, p_int, d_int]])
                scaled_tab = scaler.transform(raw_feat)
                scaled_seq = np.repeat(scaled_tab[:, np.newaxis, :], 10, axis=1)
                
                preds = {}
                for name, model in registry.items():
                    if "ANN" in name:
                        p = model.predict(scaled_tab, verbose=0)[0][0]
                    else:
                        p = model.predict(scaled_seq, verbose=0)[0][0]
                    preds[name] = float(p)
                
                target_val = float(np.mean(list(preds.values()))) if selected_model == "All Models (Ensemble Consensus)" else preds.get(selected_model, 0.0)
                st.session_state.last_inference = {'target_val': target_val, 'predictions_map': preds}
                st.rerun()

    # COLUMN 2: Atmospheric Visual Simulation
    with col2:
        if st.session_state.last_inference:
            inf = st.session_state.last_inference
            target_val = inf['target_val']
            
            if target_val < 60.0:
                sky_class, pill_class, header = "sky-clean", "pill-green", "🌤️ HORIZON INTEGRITY: HIGH VISIBILITY"
                badges = ["[SAFE]", "[OPTIMAL]", "[100% CAPACITY]"]
                p_conf = (15, "rgba(255, 255, 255, 0.8)", "horizon-sweep", "2s")
            elif target_val <= 120.0:
                sky_class, pill_class, header = "sky-haze", "pill-amber", "🌫️ HORIZON INTEGRITY: PHOTOCHEMICAL SUSPENSION"
                badges = ["[ALERT]", "[MODERATE]", "[85% EFFICIENCY]"]
                p_conf = (35, "rgba(251, 192, 45, 0.6)", "haze-swirl", "8s")
            else:
                sky_class, pill_class, header = "sky-severe", "pill-red", "🚨 HORIZON INTEGRITY: SEVERE INVERSION STAGMANCY"
                badges = ["[CRITICAL]", "[DIVERTED]", "[THROTTLED]"]
                p_conf = (75, "rgba(100, 10, 10, 0.9)", "inversion-vibrate", "10s")

            p_html = ""
            for i in range(p_conf[0]):
                t, l, s, d = np.random.randint(0,450), np.random.randint(0,550), np.random.randint(3,7), np.random.uniform(0,5)
                p_html += f'<div class="particle" style="top:{t}px; left:{l}px; width:{s}px; height:{s}px; background:{p_conf[1]}; animation: {p_conf[2]} {p_conf[3]} infinite ease-in-out; animation-delay: -{d}s;"></div>'

            st.markdown(f'<div class="aura-card {sky_class}"><div class="particle-layer">{p_html}</div><div class="visual-header">{header}</div>', unsafe_allow_html=True)
            
            # City Pillars Grid
            b_col1, b_col2, b_col3 = st.columns(3)
            with b_col1:
                st.markdown('<div class="pillar-label">🏥 Civic</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="status-pill {pill_class}">{badges[0]}</div>', unsafe_allow_html=True)
            with b_col2:
                st.markdown('<div class="pillar-label">🚦 Traffic</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="status-pill {pill_class}">{badges[1]}</div>', unsafe_allow_html=True)
            with b_col3:
                st.markdown('<div class="pillar-label">🏭 Grid</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="status-pill {pill_class}">{badges[2]}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="aura-card" style="justify-content: center;"><div style="color: #30363d; font-style: italic;">Awaiting Neural Data...</div></div>', unsafe_allow_html=True)

    # COLUMN 3: Analytics & Safety Monitoring
    with col3:
        if st.session_state.last_inference:
            target_val = st.session_state.last_inference['target_val']
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = target_val,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Predicted PM2.5 (ug/m³)", 'font': {'size': 16, 'color': '#d0d0d0'}},
                gauge = {
                    'axis': {'range': [None, 300], 'tickwidth': 1, 'tickcolor': "#8b949e"},
                    'bar': {'color': "#4facfe"},
                    'bgcolor': "rgba(0,0,0,0.2)",
                    'borderwidth': 2,
                    'bordercolor': "#30363d",
                    'steps': [
                        {'range': [0, 60], 'color': '#2e7d32'},
                        {'range': [60, 120], 'color': '#ef6c00'},
                        {'range': [120, 300], 'color': '#c62828'}
                    ],
                    'threshold': {'line': {'color': "white", 'width': 4}, 'thickness': 0.75, 'value': target_val}
                }
            ))
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "#e0e0e0", 'family': "Arial"}, height=220, margin=dict(l=30, r=30, t=50, b=0)
            )
            st.plotly_chart(fig, use_container_width=True)
            
            if target_val < 60:
                st.markdown('<div class="status-banner banner-green">🍃 Pristine Air Quality — Safe for all outdoor activities.</div>', unsafe_allow_html=True)
            elif target_val <= 120:
                st.markdown('<div class="status-banner banner-yellow">😷 Moderate Pollution Load — Sensitive groups should minimize exertion.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-banner banner-red">🚨 Hazardous Condition — Everyone should minimize outdoor exposure.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="aura-card" style="justify-content: center; min-height: 220px; border: none; background: transparent;"><div style="color: #30363d; font-style: italic;">Inference Results Pending...</div></div>', unsafe_allow_html=True)

# --- TAB 2: Model Comparison ---
with tab2:
    st.subheader("📈 Multi-Architecture Benchmark")
    if st.session_state.last_inference:
        pmap = st.session_state.last_inference['predictions_map']
        mean_val = np.mean(list(pmap.values()))
        
        # 1. Performance Table
        comp_df = pd.DataFrame({
            "Neural Architecture": list(pmap.keys()),
            "Predicted PM2.5 (ug/m³)": [f"{v:.2f}" for v in pmap.values()],
            "Delta from Mean": [f"{abs(v - mean_val):.2f}" for v in pmap.values()]
        })
        st.table(comp_df)
        
        # Split data visualization layout into 2 clean side-by-side columns
        g_col1, g_col2 = st.columns(2, gap="large")
        
        models = list(pmap.keys())
        predictions = [float(v) for v in pmap.values()]
        deltas = [abs(v - mean_val) for v in pmap.values()]
        
        categorical_colors = ['#00f2fe', '#7f00ff', '#ff007f']
        
        # GRAPH 1: Absolute Magnitude Comparison
        with g_col1:
            st.markdown("##### 📊 Prediction Magnitude")
            fig_bar = go.Figure(data=[
                go.Bar(
                    x=models,
                    y=predictions,
                    text=[f"{v:.2f}" for v in predictions],
                    textposition='auto',
                    marker=dict(color=categorical_colors, line=dict(color="#1f2937", width=1)),
                    width=0.4
                )
            ])
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font={'color': "#e0e0e0", 'family': "Arial"},
                yaxis_title="Predicted PM2.5 (ug/m³)",
                height=340, margin=dict(l=40, r=40, t=10, b=40),
                yaxis=dict(gridcolor="#22272e", zerolinecolor="#22272e", showgrid=True),
                xaxis=dict(showgrid=False)
            )
            st.plotly_chart(fig_bar, use_container_width=True)
            
        # GRAPH 2: Variance Analytics (Consensus Deviation Profile)
        with g_col2:
            st.markdown("##### 📉 Ensemble Consensus Variance")
            fig_delta = go.Figure(data=[
                go.Bar(
                    y=models, # Swapped axes for a sleek horizontal divergence layout
                    x=deltas,
                    text=[f"±{v:.2f}" for v in deltas],
                    textposition='auto',
                    orientation='h',
                    marker=dict(
                        color=categorical_colors, 
                        opacity=0.3, # Softer translucent opacity to show it's a structural delta parameter
                        line=dict(color=categorical_colors, width=1.5)
                    ),
                    width=0.4
                )
            ])
            fig_delta.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font={'color': "#e0e0e0", 'family': "Arial"},
                xaxis_title="Delta Variation (|x - μ|)",
                height=340, margin=dict(l=40, r=40, t=10, b=40),
                xaxis=dict(gridcolor="#22272e", zerolinecolor="#22272e", showgrid=True),
                yaxis=dict(showgrid=False, autorange="reversed") # Keeps model ordering perfectly uniform with the table
            )
            st.plotly_chart(fig_delta, use_container_width=True)
            
    else:
        st.warning("Please run a prediction on Tab 1 to generate comparison data.")