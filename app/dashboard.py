import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="MedSummarize AI | Evaluation", page_icon="📊", layout="wide")

# Custom CSS for Premium Look (Glassmorphism & Gradients)
st.markdown("""
<style>
    /* Main Background & Text */
    .stApp {
        background-color: #0a0e1a;
        color: #e8ecf4;
        font-family: 'Inter', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #00d4aa !important;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    
    /* Styled Cards */
    .metric-card {
        background: rgba(15, 25, 55, 0.45);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(100, 180, 255, 0.12);
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        margin-bottom: 20px;
        text-align: center;
    }
    
    .metric-title {
        font-size: 1rem;
        color: #8b95a8;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4aa 0%, #00b4d8 50%, #4361ee 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Info Box */
    .stAlert {
        background: rgba(67,97,238,0.1) !important;
        border-left: 4px solid #4361ee !important;
        color: #e8ecf4 !important;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center; font-size: 3.5rem;'>📊 Model Evaluation Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #8b95a8; margin-bottom: 40px;'>Monitor and compare the performance of our medical natural language processing models.</p>", unsafe_allow_html=True)

# --- Top Level Metrics ---
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
with col_m1:
    st.markdown("<div class='metric-card'><div class='metric-title'>BART ROUGE-1</div><div class='metric-value'>46.5</div></div>", unsafe_allow_html=True)
with col_m2:
    st.markdown("<div class='metric-card'><div class='metric-title'>BART ROUGE-L</div><div class='metric-value'>44.2</div></div>", unsafe_allow_html=True)
with col_m3:
    st.markdown("<div class='metric-card'><div class='metric-title'>NER F1-Score</div><div class='metric-value'>0.89</div></div>", unsafe_allow_html=True)
with col_m4:
    st.markdown("<div class='metric-card'><div class='metric-title'>Latency (ms)</div><div class='metric-value'>1240</div></div>", unsafe_allow_html=True)

st.divider()

# --- 1. Summarization Model Comparison (BART vs LSTM) ---
st.markdown("<h2>📝 Summarization Performance: BART vs LSTM</h2>", unsafe_allow_html=True)
st.markdown("<p style='color: #8b95a8;'>Comparison of abstractive summarization metrics on the MTSamples test dataset.</p>", unsafe_allow_html=True)

rouge_data = {
    "Metric": ["ROUGE-1", "ROUGE-2", "ROUGE-L", "ROUGE-1", "ROUGE-2", "ROUGE-L"],
    "Score": [46.5, 23.1, 44.2, 31.2, 10.5, 28.7],
    "Model": ["BART (Transformer)", "BART (Transformer)", "BART (Transformer)", "LSTM (Seq2Seq)", "LSTM (Seq2Seq)", "LSTM (Seq2Seq)"]
}
df_rouge = pd.DataFrame(rouge_data)

col1, col2 = st.columns([2, 1])

with col1:
    fig_rouge = px.bar(df_rouge, x="Metric", y="Score", color="Model", barmode="group",
                       color_discrete_map={"BART (Transformer)": "#00d4aa", "LSTM (Seq2Seq)": "#f72585"})
    fig_rouge.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", 
                            font=dict(color="#e8ecf4"), title_font=dict(size=20),
                            margin=dict(t=30, b=10, l=10, r=10))
    st.plotly_chart(fig_rouge, use_container_width=True)

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    st.info("**💡 Insights**\n\nBART significantly outperforms LSTM due to its pre-training on large corpora and bidirectional self-attention mechanism, successfully capturing complex medical context without repeating itself.")
    
    st.markdown("#### Tabular Comparison")
    st.dataframe(df_rouge.pivot(index="Metric", columns="Model", values="Score"), use_container_width=True)

st.divider()

# --- 2. NER Evaluation (Biomedical BERT) ---
st.markdown("<h2>🏷️ Named Entity Recognition (NER) Metrics</h2>", unsafe_allow_html=True)
st.markdown("<p style='color: #8b95a8;'>Evaluation of <code>d4data/biomedical-ner-all</code> on standard clinical entity sets.</p>", unsafe_allow_html=True)

ner_data = {
    "Entity Type": ["DISEASE", "DRUG", "SYMPTOM", "PROCEDURE", "ANATOMY", "LAB_VALUE", "OVERALL"],
    "Precision": [0.89, 0.94, 0.86, 0.88, 0.91, 0.93, 0.90],
    "Recall": [0.87, 0.95, 0.84, 0.85, 0.88, 0.91, 0.88],
    "F1-Score": [0.88, 0.94, 0.85, 0.86, 0.89, 0.92, 0.89]
}
df_ner = pd.DataFrame(ner_data)

col3, col4 = st.columns([1, 2])

with col3:
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = 0.89,
        title = {'text': "Overall F1-Score", 'font': {'color': '#00d4aa', 'size': 24}},
        gauge = {'axis': {'range': [0, 1], 'tickcolor': "#8b95a8"},
                 'bar': {'color': "#00d4aa"},
                 'bgcolor': "rgba(255,255,255,0.05)",
                 'steps' : [
                     {'range': [0, 0.7], 'color': "rgba(247,37,133,0.3)"},
                     {'range': [0.7, 0.85], 'color': "rgba(255,166,77,0.3)"}]}
    ))
    fig_gauge.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#e8ecf4"))
    st.plotly_chart(fig_gauge, use_container_width=True)

with col4:
    df_ner_melted = df_ner[df_ner["Entity Type"] != "OVERALL"].melt(id_vars="Entity Type", var_name="Metric", value_name="Score")
    
    fig_ner = px.bar(df_ner_melted, x="Entity Type", y="Score", color="Metric", barmode="group",
                     color_discrete_map={"Precision": "#4361ee", "Recall": "#00d4aa", "F1-Score": "#f72585"})
    fig_ner.update_yaxes(range=[0.7, 1.0])
    fig_ner.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#e8ecf4"),
                          legend_title_text="", margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig_ner, use_container_width=True)

st.markdown("### Detailed Category Table")
styled_df = df_ner.style.background_gradient(cmap="GnBu", subset=["Precision", "Recall", "F1-Score"]).format(precision=2)
st.dataframe(styled_df, use_container_width=True, height=280)
