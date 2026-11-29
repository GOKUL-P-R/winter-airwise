
import os
import streamlit as st
from google import genai
from prompt import (
    build_context,
    build_system_instruction,
    limit_text,
    prepare_history,
    MAX_INPUT_LENGTH,
)

st.set_page_config(
    page_title="Winter AirWise",
    page_icon="🌫️",
    layout="wide",
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: #f3f7fc;
}
[data-testid="stSidebar"] {
    background: #10233f;
}
[data-testid="stSidebar"] * {
    color: #ffffff;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}
.hero {
    background: linear-gradient(120deg, #dceeff, #f7fbff);
    border: 1px solid #d7e8f8;
    border-radius: 22px;
    padding: 28px;
    margin-bottom: 20px;
}
.hero h1 {
    color: #102b4e;
    font-size: 2.2rem;
    margin-bottom: 8px;
}
.hero p {
    color: #52677e;
    font-size: 1rem;
}
.dashboard-card {
    background: white;
    border: 1px solid #e1eaf4;
    border-radius: 18px;
    padding: 22px;
    min-height: 145px;
    margin-bottom: 16px;
}
.dashboard-card h3 {
    color: #173557;
    font-size: 1.1rem;
    margin-bottom: 10px;
}
.dashboard-card p {
    color: #53677e;
    font-size: 0.95rem;
}
.aqi-label {
    color: #60758c;
    font-size: 0.9rem;
}
.aqi-value {
    color: #1c6b9c;
    font-size: 2rem;
    font-weight: 700;
}
.section-title {
    color: #173557;
    font-size: 1.45rem;
    font-weight: 700;
    margin-top: 12px;
}
.small-note {
    color: #71849a;
    font-size: 0.85rem;
}

/* Fix text visibility on dashboard cards */
.dashboard-card,
.dashboard-card * {
    color: #173557 !important;
}

/* Hero banner text */
.hero,
.hero * {
    color: #102b4e !important;
}

/* Dashboard headings */
.section-title {
    color: #173557 !important;
}

/* General text inside dashboard */
[data-testid="stMain"] .stMarkdown p {
    color: #334b65;
}

/* Input labels and select boxes */
[data-testid="stWidgetLabel"] {
    color: #173557 !important;
}

/* Chat input text */
[data-testid="stChatInput"] textarea {
    color: #173557 !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    color: #173557 !important;
}

</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("## 🌫️ Winter AirWise")
    st.caption("Breathe better. Live healthier.")
    st.divider()

    st.markdown("### Your lifestyle")

    location = st.text_input(
        "City or area",
        placeholder="e.g. Palakkad, Kerala",
    )

    household = st.selectbox(
        "Who are you planning for?",
        [
            "Individual",
            "Family with children",
            "Older adults",
            "Community / neighbourhood",
        ],
    )

    commute = st.selectbox(
        "Usual daily travel",
        [
            "Walk / cycle",
            "Public transport",
            "Two-wheeler",
            "Car",
            "Mixed / other",
        ],
    )

    home = st.selectbox(
        "Home environment",
        [
            "Apartment",
            "Independent house",
            "Shared / hostel",
            "Other",
        ],
    )

    budget = st.selectbox(
        "Budget for changes",
        [
            "₹0 / no-cost only",
            "Low cost",
            "Flexible",
        ],
    )

    outdoors = st.selectbox(
        "Time spent outdoors",
        [
            "Mostly indoors",
            "Under 1 hour",
            "1–3 hours",
            "More than 3 hours",
        ],
    )

    st.divider()
    st.caption("Your answers help personalize the AI suggestions.")

# ---------------- API SETTINGS ----------------

def read_setting(name, default=""):
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return value or os.getenv(name, default)

api_key = read_setting("GEMINI_API_KEY")
model_name = read_setting("GEMINI_MODEL", "gemini-3.5")

if not api_key:
    st.warning("Gemini API key is not configured.")
    st.info(
        "Add GEMINI_API_KEY in Streamlit Community Cloud "
        "→ App settings → Secrets."
    )
    st.stop()

@st.cache_resource
def get_client(key):
    return genai.Client(api_key=key)

client = get_client(api_key)

# ---------------- CHAT STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "request_count" not in st.session_state:
    st.session_state.request_count = 0

context = build_context(
    location=location,
    household=household,
    commute=commute,
    home=home,
    budget=budget,
    outdoors=outdoors,
)

# ---------------- DASHBOARD HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🌫️ Winter AirWise</h1>
    <p>
        Your AI assistant for healthier routines,
        cleaner choices, and safer winter living.
    </p>
</div>
""", unsafe_allow_html=True)

# ---------------- OVERVIEW CARDS ----------------

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="dashboard-card">
        <div class="aqi-label">AIR QUALITY</div>
        <div class="aqi-value">Not connected</div>
        <p>Check your local official AQI source for current readings.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="dashboard-card">
        <h3>🏠 Indoor Air</h3>
        <p>Explore practical ways to improve air quality at home.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="dashboard-card">
        <h3>🌱 Greener Choices</h3>
        <p>Find lower-emission options for your daily routine.</p>
    </div>
    """, unsafe_allow_html=True)

# ---------------- PERSONALIZED SECTION ----------------

st.markdown(
    '<div class="section-title">Your personalized air-quality guide</div>',
    unsafe_allow_html=True,
)

left, right = st.columns([1.15, 1])

with left:
    st.markdown("""
    <div class="dashboard-card">
        <h3>💡 Daily recommendations</h3>
        <p>
            Ask Gemini for practical suggestions based on your
            location, commute, household, and budget.
        </p>
        <p>
            Recommendations can include indoor air tips,
            travel alternatives, and healthier routines.
        </p>
    </div>
    """, unsafe_allow_html=True)

with right:
    st.markdown("""
    <div class="dashboard-card">
        <h3>❤️ Health & safety</h3>
        <p>
            Follow official local air-quality alerts.
            Consider reducing strenuous outdoor activity
            when pollution levels are high.
        </p>
        <p>
            Winter AirWise provides general information,
            not medical advice.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ---------------- ASK GEMINI ----------------

st.markdown(
    '<div class="section-title">💬 Ask Winter AirWise</div>',
    unsafe_allow_html=True,
)

st.write(
    "Type a question about winter smog, your commute, "
    "indoor air quality, or sustainable daily choices."
)

# Display previous conversation
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input(
    f"Ask your question here (max {MAX_INPUT_LENGTH} characters)",
    max_chars=MAX_INPUT_LENGTH,
)

if question:
    question = limit_text(question, MAX_INPUT_LENGTH).strip()

    if not question:
        st.warning("Please enter a question.")

    elif st.session_state.request_count >= 8:
        st.warning(
            "This session has reached its 8-request limit. "
            "Please return later or start a fresh session."
        )

    else:
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Winter AirWise is preparing your guidance..."):
                try:
                    history = prepare_history(
                        st.session_state.messages[:-1],
                        max_messages=6,
                    )

                    response = client.models.generate_content(
                        model=model_name,
                        contents=history + [
                            {
                                "role": "user",
                                "parts": [
                                    {
                                        "text": (
                                            f"{context}\n\n"
                                            f"User question:\n{question}"
                                        )
                                    }
                                ],
                            }
                        ],
                        config={
                            "system_instruction": build_system_instruction(),
                            "temperature": 0.4,
                        },
                    )

                    answer = response.text or (
                        "I couldn't create a response. "
                        "Please try asking in a different way."
                    )

                except Exception:
                    answer = (
                        "Sorry, I couldn't reach the AI service. "
                        "Please check the API key or model setting, "
                        "or try again later."
                    )

                st.markdown(answer)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

        st.session_state.request_count += 1

# ---------------- FOOTER ----------------

st.divider()

count_col, clear_col = st.columns([2, 1])

with count_col:
    st.caption(
        f"AI requests used this session: "
        f"{st.session_state.request_count}/8"
    )

with clear_col:
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

st.caption(
    "Winter AirWise does not measure air quality or fetch live AQI. "
    "Check official local sources for current conditions."
)
