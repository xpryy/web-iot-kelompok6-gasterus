import streamlit as st
from streamlit_autorefresh import st_autorefresh
from pymongo import MongoClient
import pandas as pd
import plotly.graph_objects as go

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="IoT Big Data Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# GLOBAL STYLE
# =====================================================
st.markdown("""
<style>
body {
    background: radial-gradient(circle at top, #0f172a, #020617);
    color: #e5e7eb;
}
.sidebar-title {
    font-size: 22px;
    font-weight: 800;
    margin-bottom: 20px;
}
.hero {
    padding: 40px;
    border-radius: 24px;
    background: linear-gradient(135deg, #0f172a, #020617);
    box-shadow: 0 30px 60px rgba(0,0,0,.6);
    margin-bottom: 30px;
}
.card {
    padding: 26px;
    border-radius: 20px;
    background: linear-gradient(145deg, #111827, #020617);
    box-shadow: 0 20px 40px rgba(0,0,0,.6);
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# SESSION STATE
# =====================================================
if "page" not in st.session_state:
    st.session_state.page = "realtime"

# =====================================================
# SIDEBAR
# =====================================================
with st.sidebar:
    st.markdown("<div class='sidebar-title'>🌍 IoT Big Data</div>", unsafe_allow_html=True)

    if st.button("📡 Realtime Monitoring", use_container_width=True):
        st.session_state.page = "realtime"
    if st.button("🧠 Analisis Kondisi", use_container_width=True):
        st.session_state.page = "analysis"
    if st.button("👥 About Us", use_container_width=True):
        st.session_state.page = "about"

# =====================================================
# DATABASE
# =====================================================
MONGO_URI = "mongodb+srv://irfan:irfan@cluster0.dsf740z.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI)
db = client["iot_db"]
raw_col = db["dht22_logs"]
clean_col = db["dht22_clean"]

# =====================================================
# AUTO REFRESH
# =====================================================
st_autorefresh(interval=3000, key="refresh")

# =====================================================
# HELPERS
# =====================================================
def get_latest_clean():
    d = list(clean_col.find().sort("window_end", -1).limit(1))
    return d[0] if d else None

def get_latest():
    d = list(raw_col.find().sort("created_at", -1).limit(1))
    return d[0] if d else None

def get_realtime(limit=40):
    d = list(raw_col.find().sort("created_at", -1).limit(limit))
    if not d:
        return pd.DataFrame()
    df = pd.DataFrame(d)
    df["created_at"] = pd.to_datetime(df["created_at"])
    return df.sort_values("created_at")

# =====================================================
# PAGE: REALTIME
# =====================================================
if st.session_state.page == "realtime":
    st.markdown("<div class='hero'><h2>📡 Realtime Monitoring</h2></div>", unsafe_allow_html=True)

    df = get_realtime()
    if df.empty:
        st.warning("Belum ada data.")
        st.stop()

    latest = df.iloc[-1]
    c1, c2 = st.columns(2)
    c1.metric("🌡 Temperature", f"{latest['temperature']:.2f} °C")
    c2.metric("💧 Humidity", f"{latest['humidity']:.2f} %")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["created_at"],
        y=df["temperature"],
        name="Temperature"
    ))
    fig.add_trace(go.Scatter(
        x=df["created_at"],
        y=df["humidity"],
        name="Humidity",
        yaxis="y2"
    ))
    fig.update_layout(
        template="plotly_dark",
        yaxis2=dict(overlaying="y", side="right"),
        height=420
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# PAGE: ANALYSIS
# =====================================================
elif st.session_state.page == "analysis":
    st.markdown("<div class='hero'><h2>🧠 Analisis Kondisi Ruangan</h2></div>", unsafe_allow_html=True)

    realtime = get_latest()
    clean = get_latest_clean()

    if not realtime or not clean:
        st.warning("Data belum lengkap.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("🌡 Realtime Temp", f"{realtime['temperature']:.2f} °C")
    c2.metric("💧 Realtime Humidity", f"{realtime['humidity']:.2f} %")
    c3.metric("🏷️ Kondisi (ETL)", clean["condition"])

    st.markdown(f"""
    <div class="card">
        <h3>Analisis Berdasarkan Data Historis (ETL)</h3>
        <p><b>Avg Temperature:</b> {clean['avg_temperature']:.2f} °C</p>
        <p><b>Avg Humidity:</b> {clean['avg_humidity']:.2f} %</p>
        <p><b>Risiko:</b> {clean['risk_level']}</p>
        <p><b>Rekomendasi:</b> {clean['recommendation']}</p>
        <hr>
        <small>
        Analisis ini menggunakan data hasil ETL sebagai dasar pengambilan keputusan,
        sedangkan data realtime digunakan untuk monitoring kondisi saat ini.
        </small>
    </div>
    """, unsafe_allow_html=True)

# =====================================================
# PAGE: ABOUT US (MERGED)
# =====================================================
elif st.session_state.page == "about":
    st.markdown("<div class='hero'><h2>👥 About Us</h2></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>🌍 Project Overview</h3>
        <p>
        IoT Environmental Monitoring System adalah platform monitoring dan analisis
        lingkungan berbasis IoT dan Big Data. Sistem ini mengumpulkan data sensor
        secara realtime, memprosesnya melalui pipeline ETL, dan menyajikannya
        dalam bentuk dashboard interaktif untuk menghasilkan insight.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>🔄 Big Data Pipeline</h3>
        <p>
        Sensor → MongoDB (RAW) → PySpark ETL → MongoDB (CLEAN)
        → Streamlit Dashboard → Insight & Recommendation
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>🎯 Value & Insight</h3>
        <ul>
            <li>Monitoring kondisi lingkungan secara realtime</li>
            <li>Analisis otomatis berbasis data historis</li>
            <li>Mendukung Decision Support System</li>
            <li>Implementasi konsep Big Data 5V</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>📌 Project Information</h3>
        <b>Kelompok 6:</b> Muhammad Irfan Hakim, Henry Teja, Ridho Al Faiz, Muhammad Neshal Zuriel Aula<br>
        <b>Mata Kuliah:</b> Big Data<br>
        <b>Proyek:</b> IoT Environmental Monitoring
    </div>
    """, unsafe_allow_html=True)
