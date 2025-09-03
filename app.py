# app.py
import streamlit as st
import time
import requests

BACKEND_URL = "http://localhost:8000"  # 👈 change to your backend host/port

st.set_page_config(
    page_title="Hospital Incident Assistant",
    page_icon="🩺",
    layout="wide",
)

# ---------- THEME HEADER ----------
st.markdown(
    """
    <div style="background: radial-gradient(1200px 400px at 10% -20%, #9AE6B4 0%, transparent 60%),
                         radial-gradient(800px 300px at 90% -10%, #90CDF4 0%, transparent 60%); padding: 20px; border-radius: 24px; border:1px solid #e7e7e7;">
      <h1 style="margin:0; font-size: 32px;">🏥 Hospital Incident Assistant</h1>
      <p style="margin:6px 0 0; font-size:14px; opacity:.9;">Raise, triage, and solve incidents with JCI/HA guidance.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.subheader("Quick Stats")
    try:
        r = requests.get(f"{BACKEND_URL}/tickets")
        tickets = r.json() if r.status_code == 200 else []
        st.metric("Open Tickets", sum(1 for t in tickets if t.get("status") == "Open"))
        st.metric("Total Tickets", len(tickets))
    except Exception as e:
        st.warning("⚠️ Backend not reachable")
        tickets = []
    st.divider()
    st.caption("⚙️ Connected to backend API")

# ---------- TABS ----------
tab1, tab2 = st.tabs(["📝 Raise Incident", "🤖 Chatbot (Solve/Triage)"])

# === TAB 1: Incident Submission ===
with tab1:
    st.markdown("### Submit a New Incident")
    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input("Your Name", placeholder="e.g., Dr. Sharma")
        department = st.text_input("Department", placeholder="e.g., ICU")
        priority = st.select_slider(
            "Priority",
            options=["Low", "Medium", "High", "Critical"],
            value="Medium"
        )

    with col2:
        issue_type = st.selectbox(
            "Issue Type (JCI/HA)",
            options=[
                "Patient Safety", "Medication", "Infection Control", "Facility Safety",
                "Clinical Governance", "Data Privacy", "Emergency", "Staffing",
                "Equipment", "Cleanliness", "Medical Records", "Waste Management",
                "Pharmacy", "Other"
            ],
            index=13,  # Default "Other"
        )
        description = st.text_area("Describe the issue", height=130)

    if st.button("🚀 Submit Incident", type="primary", use_container_width=True):
        if not (name and department and description):
            st.error("Please fill name, department and description.")
        else:
            payload = {
                "name": name,
                "department": department,
                "issue_type": issue_type,
                "description": description,
                "priority": priority,
            }
            try:
                r = requests.post(f"{BACKEND_URL}/tickets", json=payload)
                if r.status_code == 200:
                    ticket_id = r.json().get("ticket_id", "N/A")
                    st.success(f"✅ Ticket created: {ticket_id}")
                else:
                    st.error(f"❌ Failed to create ticket: {r.text}")
            except Exception as e:
                st.error(f"⚠️ Could not connect to backend: {e}")

            with st.expander("View latest tickets"):
                st.dataframe(tickets)

# === TAB 2: Chatbot ===
with tab2:
    st.markdown("### Ask the Incident Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display history
    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar=("🧑" if m["role"] == "user" else "🤖")):
            st.markdown(m["content"])

    user_query = st.chat_input(
        "Ask about JCI/HA policy, triage steps, or type 'raise incident'..."
    )

    if user_query:
        # Show user msg
        st.session_state.messages.append({"role": "user", "content": user_query})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(user_query)

        # Send to backend
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Thinking..."):
                try:
                    r = requests.post(f"{BACKEND_URL}/chat", json={"query": user_query})
                    if r.status_code == 200:
                        answer = r.json().get("answer", "(no response)")
                    else:
                        answer = f"❌ Backend error: {r.text}"
                except Exception as e:
                    answer = f"⚠️ Could not connect to backend: {e}"

                time.sleep(0.2)
                st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})

    st.caption("💡 Connected to backend API for real responses.")
