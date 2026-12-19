import streamlit as st
import requests

st.set_page_config(page_title="MOSS Podcast TTS", layout="centered")
st.title("🎙️ MOSS-TTSD Podcast Dialogue Generator")

# Read API key from Streamlit Secrets
try:
    API_KEY = st.secrets["MOSS_API_KEY"]
except Exception:
    st.error("Add MOSS_API_KEY to Streamlit Secrets.")
    st.stop()

API_URL = "https://api.mosi.cn/v1/audio/speech/speakers"

# --- Voice IDs ---
# Replace these with real voice IDs from your MOSS playground.
# You can also add more voices and let the user pick.
VOICE_IDS = {
    "Male Host (example)": "YOUR_MALE_VOICE_ID",
    "Female Host (example)": "YOUR_FEMALE_VOICE_ID",
}

# --- UI ---
col1, col2 = st.columns(2)
with col1:
    speaker_a_voice = st.selectbox("Speaker A (Male)", list(VOICE_IDS.keys()), index=0)
    speaker_a_text = st.text_area("Speaker A dialogue", height=120)

with col2:
    speaker_b_voice = st.selectbox("Speaker B (Female)", list(VOICE_IDS.keys()), index=1)
    speaker_b_text = st.text_area("Speaker B dialogue", height=120)

# For a podcast, you'll usually have many alternating segments.
# This simplified UI uses one block per speaker; for production, use a JSON script editor.

if st.button("Generate Podcast Audio", type="primary"):
    if not speaker_a_text or not speaker_b_text:
        st.warning("Enter text for both speakers.")
        st.stop()

    payload = {
        "model": "moss-ttsd-1.0",
        "speakers": [
            {"id": "speaker_a", "voice_id": VOICE_IDS[speaker_a_voice]},
            {"id": "speaker_b", "voice_id": VOICE_IDS[speaker_b_voice]},
        ],
        "segments": [
            {"speaker": "speaker_a", "text": speaker_a_text},
            {"speaker": "speaker_b", "text": speaker_b_text},
        ],
        "response_format": "wav",
        "delivery_method": "audio",
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "Platform": "moss-platform",
    }

    with st.spinner("Generating audio... This may take a while for long scripts."):
        resp = requests.post(API_URL, headers=headers, json=payload)

    if resp.status_code != 200:
        st.error(f"API error: {resp.status_code}\n{resp.text}")
        st.stop()

    audio_bytes = resp.content
    st.audio(audio_bytes, format="audio/wav")
    st.download_button(
        "Download WAV",
        data=audio_bytes,
        file_name="podcast.wav",
        mime="audio/wav",
    )
