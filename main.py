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


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Winter AirWise",
    page_icon="🌫️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# ACCESSIBLE DESIGN AND CSS
# ==================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #f3f7fc;
    color: #173557;
    font-size: 16px;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Main text */
[data-testid="stMain"] {
    color: #173557;
}

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: #102b4e !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li {
    color: #334b65;
    line-height: 1.6;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #10233f;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

[data-testid="stSidebar"] input {
    background-color: #ffffff !important;
    color: #173557 !important;
}

/* Hero section */
.hero {
    background: linear-gradient(
        120deg,
        #dceeff,
        #f7fbff
    );
    border: 1px solid #b8d3ed;
    border-radius: 22px;
    padding: 28px;
    margin-bottom: 22px;
}

.hero h1 {
    color: #102b4e !important;
    font-size: 2.3rem;
    margin-bottom: 10px;
}

.hero p {
    color: #334b65 !important;
    font-size: 1.08rem;
}

/* Dashboard cards */
.dashboard-card {
    background-color: #ffffff;
    border: 1px solid #c6d8e9;
    border-radius: 18px;
    padding: 22px;
    min-height: 145px;
    margin-bottom: 16px;
    color: #173557 !important;
}

.dashboard-card h3 {
    color: #173557 !important;
    font-size: 1.15rem;
}

.dashboard-card p {
    color: #334b65 !important;
    font-size: 1rem;
    line-height: 1.6;
}

.dashboard-card div {
    color: #173557 !important;
}

/* AQI information */
.aqi-label {
    color: #334b65 !important;
    font-size: 0.95rem;
    font-weight: 600;
}

.aqi-value {
    color: #075985 !important;
    font-size: 1.8rem;
    font-weight: 700;
    margin-top: 8px;
}

/* Streamlit input labels */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p {
    color: #173557 !important;
    font-weight: 600;
}

/* Text inputs */
[data-testid="stTextInput"] input,
[data-testid="stChatInput"] textarea {
    background-color: #ffffff !important;
    color: #173557 !important;
    border: 1px solid #647b92 !important;
}

/* Select boxes */
[data-testid="stSelectbox"] {
    color: #173557 !important;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background-color: #ffffff !important;
    color: #173557 !important;
}

/* Placeholder text */
input::placeholder,
textarea::placeholder {
    color: #52677e !important;
    opacity: 1 !important;
}

/* Buttons */
.stButton button {
    background-color: #075985;
    color: #ffffff !important;
    border: 2px solid #075985;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #064568;
    border-color: #064568;
    color: #ffffff !important;
}

/* Keyboard focus */
*:focus-visible {
    outline: 3px solid #f59e0b !important;
    outline-offset: 3px !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #ffffff;
    border: 1px solid #c6d8e9;
    border-radius: 12px;
    color: #173557 !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #173557 !important;
    line-height: 1.65;
}

/* Chat input */
[data-testid="stChatInput"] {
    background-color: #ffffff;
}

/* Links */
[data-testid="stMain"] a {
    color: #075985 !important;
    text-decoration: underline;
    text-underline-offset: 3px;
}

/* Dividers */
hr {
    border-color: #c6d8e9 !important;
}

/* Mobile layout */
@media (max-width: 600px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 18px;
    }

    .hero h1 {
        font-size: 1.7rem;
    }

    .dashboard-card {
        padding: 16px;
    }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        scroll-behavior: auto !important;
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR - USER PREFERENCES
# ==================================================

with st.sidebar:

    st.title("🌫️ Winter AirWise")

    st.caption("Breathe better. Live healthier.")

    st.divider()

    st.header("Your lifestyle")

    location = st.text_input(
        "City or area",
        placeholder="e.g. Palakkad, Kerala",
        help="Enter your city or area for personalized suggestions.",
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

    st.caption(
        "Your answers help personalize the AI suggestions."
    )


# ==================================================
# GEMINI API SETTINGS
# ==================================================

def read_setting(name, default=""):
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = default

    return value or os.getenv(name, default)


api_key = read_setting("GEMINI_API_KEY")

model_name = read_setting(
    "GEMINI_MODEL",
    "gemini-3.5",
)


if not api_key:

    st.error(
        "Gemini API key is not configured."
    )

    st.info(
        "Add GEMINI_API_KEY in "
        "Streamlit Community Cloud → App settings → Secrets."
    )

    st.stop()


@st.cache_resource
def get_client(key):
    return genai.Client(api_key=key)


client = get_client(api_key)


# ==================================================
# CHAT SESSION STATE
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "request_count" not in st.session_state:
    st.session_state.request_count = 0


# ==================================================
# PERSONALIZED CONTEXT
# ==================================================

context = build_context(
    location=location,
    household=household,
    commute=commute,
    home=home,
    budget=budget,
    outdoors=outdoors,
)


# ==================================================
# MAIN DASHBOARD HEADER
# ==================================================

st.markdown("""
<section class="hero" aria-label="Winter AirWise introduction">

    <h1>🌫️ Winter AirWise</h1>

    <p>
        Your AI assistant for healthier routines,
        cleaner choices, and safer winter living.
    </p>

</section>
""", unsafe_allow_html=True)


# ==================================================
# OVERVIEW CARDS
# ==================================================

st.subheader("Explore Winter AirWise")

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown("""
    <section class="dashboard-card"
        aria-label="Air quality information">

        <h3>🌫️ Air Quality</h3>

        <div class="aqi-label">
            Current status
        </div>

        <div class="aqi-value">
            Not connected
        </div>

        <p>
            Check your official local AQI source
            for current air-quality readings.
        </p>

    </section>
    """, unsafe_allow_html=True)


with col2:

    st.markdown("""
    <section class="dashboard-card"
        aria-label="Indoor air guidance">

        <h3>🏠 Indoor Air</h3>

        <p>
            Explore practical ways to improve
            air quality in your home.
        </p>

    </section>
    """, unsafe_allow_html=True)


with col3:

    st.markdown("""
    <section class="dashboard-card"
        aria-label="Sustainable choices">

        <h3>🌱 Greener Choices</h3>

        <p>
            Find lower-emission options
            for your everyday activities.
        </p>

    </section>
    """, unsafe_allow_html=True)


# ==================================================
# PERSONALIZED GUIDANCE
# ==================================================

st.subheader("Your personalized air-quality guide")

left, right = st.columns([1.15, 1])

with left:

    st.markdown("""
    <section class="dashboard-card"
        aria-label="Daily recommendations">

        <h3>💡 Daily Recommendations</h3>

        <p>
            Ask Gemini for practical suggestions
            based on your location, commute,
            household, and budget.
        </p>

        <p>
            Get ideas for indoor air,
            travel alternatives, and healthier routines.
        </p>

    </section>
    """, unsafe_allow_html=True)


with right:

    st.markdown("""
    <section class="dashboard-card"
        aria-label="Health and safety guidance">

        <h3>❤️ Health & Safety</h3>

        <p>
            Follow official local air-quality alerts.
            Consider reducing strenuous outdoor
            activity when pollution levels are high.
        </p>

        <p>
            Winter AirWise provides general
            information, not medical advice.
        </p>

    </section>
    """, unsafe_allow_html=True)


# ==================================================
# ASK WINTER AIRWISE - GEMINI CHAT
# ==================================================

st.divider()

st.subheader("💬 Ask Winter AirWise")

st.write(
    "Ask a question about winter smog, your commute, "
    "indoor air quality, or sustainable daily choices."
)

st.caption(
    f"Maximum question length: {MAX_INPUT_LENGTH} characters."
)


# Display previous messages

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])


# Chat input

question = st.chat_input(
    "Type your question here...",
    max_chars=MAX_INPUT_LENGTH,
)


if question:

    question = limit_text(
        question,
        MAX_INPUT_LENGTH
    ).strip()


    if not question:

        st.warning(
            "Please enter a question before submitting."
        )


    elif st.session_state.request_count >= 8:

        st.warning(
            "You have reached the 8-request session limit. "
            "Please start a fresh session later."
        )


    else:

        # Save user message

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )


        with st.chat_message("user"):

            st.markdown(question)


        with st.chat_message("assistant"):

            with st.spinner(
                "Winter AirWise is preparing your guidance..."
            ):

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
                            "system_instruction": (
                                build_system_instruction()
                            ),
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
                        "Please check the API configuration "
                        "or try again later."
                    )


                st.markdown(answer)


        # Save assistant response

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
            }
        )

        st.session_state.request_count += 1


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.subheader("Session information")

count_col, clear_col = st.columns([2, 1])

with count_col:

    st.caption(
        f"AI requests used this session: "
        f"{st.session_state.request_count}/8"
    )


with clear_col:

    if st.button(
        "Clear conversation",
        help="Remove the messages from this conversation.",
        use_container_width=True,
    ):

        st.session_state.messages = []

        st.rerun()


st.divider()

st.caption(
    "Winter AirWise does not measure air quality "
    "or fetch live AQI data. "
    "Check official local sources for current conditions."
)

st.caption(
    "AI-generated suggestions are general information "
    "and should not replace professional medical advice."
)
