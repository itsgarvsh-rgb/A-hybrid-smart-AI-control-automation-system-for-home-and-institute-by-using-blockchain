import streamlit as st
from model import predict_usage, detect_anomaly
from blockchain import log_to_blockchain
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# ---------------- SESSION INIT ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "logs" not in st.session_state:
    st.session_state.logs = []

USERNAME = "admin"
PASSWORD = "1234"

# ---------------- LOGIN PAGE ----------------
if not st.session_state.logged_in:

    st.title("🔐 Smart Home Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == USERNAME and password == PASSWORD:
            st.session_state.logged_in = True
            st.success("Login Successful!")
        else:
            st.error("Invalid Credentials")

    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.title("⚙️ Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Logs"])

# Logout
if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.session_state.logs = []
    st.rerun()

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.title("🏠 Smart Home Automation Dashboard")

    hour = st.slider("Select Hour", 0, 23)

    pred = predict_usage(hour)
    status = detect_anomaly(hour)

    # KPI Cards
    col1, col2 = st.columns(2)

    with col1:
        st.metric("📊 Predicted Usage", f"{pred:.2f}")

    with col2:
        st.metric("🚨 Status", status)

    # Anomaly Detection + Blockchain
    if status == "Anomaly":
        st.error("🚨 Unusual Activity Detected!")

        message = f"Anomaly detected at hour {hour}"
        tx = log_to_blockchain(message)

        st.session_state.logs.append(f"{message} | TX: {tx}")
        st.write(f"🔐 Blockchain TX: {tx}")

    else:
        st.success("✅ Normal Activity")

    # Automation Suggestion
    st.subheader("⚡ Automation Suggestion")

    if pred < 0.5:
        st.warning("💡 Suggestion: Turn OFF Devices")
    else:
        st.success("💡 Suggestion: Keep Devices ON")

    # ---------------- PREDICTION GRAPH ----------------
    st.subheader("📈 Usage Prediction")

    hours = list(range(24))
    usage = [predict_usage(h) for h in hours]

    plt.figure()
    plt.plot(hours, usage)
    plt.xlabel("Hour")
    plt.ylabel("Usage")
    st.pyplot(plt)

    # ---------------- ANOMALY GRAPH ----------------
    st.subheader("📊 Anomaly Detection")

    anomaly_values = [1 if detect_anomaly(h) == "Anomaly" else 0 for h in hours]

    plt.figure()
    plt.plot(hours, anomaly_values, marker='o')
    plt.fill_between(hours, anomaly_values, alpha=0.2)
    plt.xlabel("Hour")
    plt.ylabel("Anomaly")
    st.pyplot(plt)

# ---------------- LOGS PAGE ----------------
elif page == "Logs":

    st.title("📜 Blockchain Logs")

    if st.session_state.logs:

        for log in st.session_state.logs:
            st.write(log)

        log_text = "\n".join(st.session_state.logs)

        # TXT DOWNLOAD
        st.download_button(
            "📥 Download Logs (TXT)",
            data=log_text,
            file_name="logs.txt"
        )

        # ---------------- PDF GENERATION ----------------
        if st.button("📄 Generate PDF Report"):

            doc = SimpleDocTemplate("report.pdf")
            styles = getSampleStyleSheet()

            content = []
            content.append(Paragraph("Smart Home Automation Report", styles["Title"]))

            for log in st.session_state.logs:
                content.append(Paragraph(log, styles["Normal"]))

            doc.build(content)

            with open("report.pdf", "rb") as f:
                st.download_button(
                    "⬇️ Download PDF",
                    f,
                    file_name="report.pdf"
                )

    else:
        st.info("No logs available")