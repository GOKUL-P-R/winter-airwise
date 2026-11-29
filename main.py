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

st.set_page_config(page_title="Winter AirWise", page_icon="🌫️", layout="centered")
st.title("🌫️ Winter AirWise")
st.caption("A context-aware assistant for safer, lower-emission choices during winter smog.")

with st.sidebar:
    st.header("Your location & lifestyle")
    location = st.text_input(
        "City or area",
        help="Enter your city or neighbourhood. The app does not automatically detect your location.",
        placeholder="e.g. Palakkad, Kerala",
    )
    household = st.selectbox(
        "Who are you planning for?",
        ["Individual", "Family with children", "Older adults", "Community / neighbourhood"],
        help="Choose who the recommendations should consider.",
    )
    commute = st.selectbox(
        "Usual daily travel",
        ["Walk / cycle", "Public transport", "Two-wheeler", "Car", "Mixed / other"],
        help="Used to suggest practical lower-emission travel alternatives.",
    )
    home = st.selectbox(
        "Home environment",
        ["Apartment", "Independent house", "Shared / hostel", "Other"],
        help="Helps tailor indoor air-quality suggestions.",
    )
    budget = st.selectbox(
        "Budget for changes",
        ["₹0 / no-cost only", "Low cost", "Flexible"],
        help="The assistant should not recommend spending beyond this choice.",
    )
    outdoors = st.selectbox(
        "Time spent outdoors",
        ["Mostly indoors", "Under 1 hour", "1–3 hours", "More than 3 hours"],
        help="Helps prioritize exposure-reduction routines.",
    )
    st.info("Advice uses the details you provide. It does not measure air quality or automatically fetch live AQI.")

def read_setting(name, default=""):
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return value or os.getenv(name, default)

api_key = read_setting("GEMINI_API_KEY")
model_name = read_setting("GEMINI_MODEL", "gemini-2.5-flash")

if not api_key:
    st.warning("Gemini API key is not configured yet.")
    st.markdown(
        "Add `GEMINI_API_KEY` in Streamlit Community Cloud → App settings → Secrets, "
        "or set it as an environment variable when running locally."
    )
    st.markdown("[Get an API key in Google AI Studio](https://aistudio.google.com/api-keys)")
    st.stop()

@st.cache_resource
def get_client(key):
    return genai.Client(api_key=key)

client = get_client(api_key)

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

st.subheader("Ask about your daily air-quality choices")
st.write("Get a practical priority plan, indoor air tips, lower-emission alternatives, and why each choice matters.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input(
    f"Ask about winter smog or your routine (max {MAX_INPUT_LENGTH} characters)",
    max_chars=MAX_INPUT_LENGTH,
)

if question:
    question = limit_text(question, MAX_INPUT_LENGTH).strip()
    if not question:
        st.warning("Please enter a question.")
    elif st.session_state.request_count >= 8:
        st.warning("This session has reached its 8-request limit. Please return later or start a fresh session.")
    else:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Creating a plan for your context..."):
                try:
                    history = prepare_history(st.session_state.messages[:-1], max_messages=6)
                    response = client.models.generate_content(
                        model=model_name,
                        contents=history + [{"role": "user", "parts": [{"text": f"{context}\n\nUser question:\n{question}"}]}],
                        config={
                            "system_instruction": build_system_instruction(),
                            "temperature": 0.4,
                        },
                    )
                    answer = response.text or "I couldn't create a response. Please try asking in a different way."
                except Exception:
                    answer = "Sorry, I couldn't reach the AI service. Please check the app's API key, model setting, or try again later."
                st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.session_state.request_count += 1

col1, col2 = st.columns(2)
with col1:
    st.metric("Requests used this session", f"{st.session_state.request_count}/8")
with col2:
    if st.button("Clear chat", help="Clears the conversation but does not reset the request limit."):
        st.session_state.messages = []
        st.rerun()

st.divider()
st.caption("Safety: This is general guidance, not a live AQI monitor or medical advice. Check official local AQI alerts for current conditions.")
