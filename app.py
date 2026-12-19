import streamlit as st
import requests

st.set_page_config(page_title="MOSS Podcast TTS", layout="centered")
st.title("🎙️ MOSS-TTSD Podcast Dialogue Generator")

try:
    API_KEY = st.secrets["MOSS_API_KEY"]
except Exception:
    st.error("Add MOSS_API_KEY to Streamlit Secrets.")
    st.stop()

BASE_URL = "https://api.mosi.cn"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Platform": "moss-platform",
}

@st.cache_data(ttl=3600)
def fetch_voices(api_key: str) -> list[dict]:
    """Fetch all voices for the account, paging with the 'after' cursor."""
    voices = []
    cursor = None
    while True:
        params = {"limit": 150}
        if cursor:
            params["after"] = cursor
        resp = requests.get(
            f"{BASE_URL}/v1/audio/voices",
            headers={"Authorization": f"Bearer {api_key}", "Platform": "moss-platform"},
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        payload = resp.json()
        voices.extend(payload.get("data", []))
        if not payload.get("has_more"):
            break
        cursor = payload.get("next_cursor")
        if not cursor:
            break
    return voices

# --- Load voices ---
with st.spinner("Loading voices from your MOSS account..."):
    try:
        voices = fetch_voices(API_KEY)
    except Exception as e:
        st.error(f"Could not fetch voices: {e}")
        st.stop()

if not voices:
    st.warning("No voices returned. Check your MOSS account or API key.")
    st.stop()

# Build labels. The schema has data[].id; use a name field if present.
voice_options = {
    f"{v.get('name', 'Unnamed')} — {v['id']}": v["id"]
    for v in voices
}

# --- UI ---
col1, col2 = st.columns(2)
with col1:
    st.subheader("🎤 Speaker A")
    a_label = st.selectbox("Voice", list(voice_options.keys()), index=0)
    a_text = st.text_area("Dialogue", height=120)

with col2:
    st.subheader("🎤 Speaker B")
    b_label = st.selectbox("Voice", list(voice_options.keys()), index=min(1, len(voice_options) - 1))
    b_text = st.text_area("Dialogue", height=120)

if st.button("Generate Podcast Audio", type="primary"):
    if not a_text or not b_text:
        st.warning("Enter text for both speakers.")
        st.stop()

    payload = {
        "model": "moss-ttsd-1.0",
        "speakers": [
            {"id": "speaker_a", "voice_id": voice_options[a_label]},
            {"id": "speaker_b", "voice_id": voice_options[b_label]},
        ],
        "segments": [
            {"speaker": "speaker_a", "text": a_text},
            {"speaker": "speaker_b", "text": b_text},
        ],
        "response_format": "wav",
        "delivery_method": "audio",
    }

    with st.spinner("Generating audio..."):
        resp = requests.post(
            f"{BASE_URL}/v1/audio/speech/speakers",
            headers=HEADERS,
            json=payload,
            timeout=600,
        )

    if resp.status_code != 200:
        st.error(
            f"API error {resp.status_code}: {resp.text}\n\n"
            "If this mentions an incompatible voice, try selecting a different voice."
        )
        st.stop()

    st.audio(resp.content, format="audio/wav")
    st.download_button(
        "Download WAV",
        data=resp.content,
        file_name="podcast.wav",
        mime="audio/wav",
    )
