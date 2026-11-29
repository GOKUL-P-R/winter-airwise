# Winter AirWise — Virtual: PromptWars Challenge 6

A lightweight GenAI-powered urban air-quality assistant for families and communities navigating winter smog and urban air pollution.

## Problem addressed
The Challenge 6 prompt asks for low-emission daily routines, indoor air-quality tips, sustainable alternatives tailored to location and lifestyle, and clear explanations of the direct impact of choices.

## Features
- Context inputs: city/area, household, commute, home type, budget, and outdoor time.
- Gemini-generated structured advice: priority actions, indoor steps, lower-emission alternatives, and context-fit explanations.
- Session conversation history, limited to recent messages.
- Input length and per-session request limits.
- Clear notice that the app does not fetch or measure live AQI.

## Run locally
1. Use Python 3.10+.
2. Install app dependencies: `pip install -r requirements.txt`
3. Set `GEMINI_API_KEY` as an environment variable.
4. Optionally set `GEMINI_MODEL` to a model ID available in your Google AI Studio account.
5. Start: `streamlit run main.py`

## Test
Install development dependencies and run tests:
```bash
pip install -r requirements-dev.txt
pytest -q
```
Tests validate prompt/context helpers and do not call the Gemini API.

## Deploy
Deploy `main.py` from this public GitHub repository using Streamlit Community Cloud. Add these in App settings → Secrets:
```toml
GEMINI_API_KEY = "your_api_key"
GEMINI_MODEL = "your_available_gemini_model_id"
```
Check Google AI Studio or the Gemini API models documentation for model IDs currently available to your account.

## Security and limitations
- API key is read from Streamlit Secrets or an environment variable; it is never displayed or logged by the app.
- System instructions are separate from user content to reduce prompt-injection risk; this is not a guarantee against all prompt injection.
- User question length is limited to 1,000 characters.
- Context fields are bounded in length.
- A maximum of 8 requests is allowed per Streamlit session. This is a basic per-session limit, not robust abuse prevention or account-level billing protection.
- Client is cached with `st.cache_resource`; conversation history is limited to the last few messages.
- Raw provider exception details are not shown.
- The app does not access live AQI, weather, sensors, or automatically detect location. Users should check official local AQI alerts.
- Advice is general information, not medical advice.

## Accessibility
The app uses labeled controls, explanatory help text, readable headings, and short response sections. Use keyboard navigation where available and verify contrast and screen-reader behavior in the deployed app.

## AI tools used
- Google Gemini API: generates context-aware air-quality recommendations using the user-provided lifestyle context.
- Streamlit: web interface and deployment platform.

## 🌐 Live Demo

Try Winter AirWise here:

👉 [Launch Winter AirWise](https://winter-airwise-gokul.streamlit.app/)
