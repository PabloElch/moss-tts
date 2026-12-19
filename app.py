import time
import requests
import streamlit as st

st.set_page_config(page_title="MOSS-TTSD Podcast Generator", layout="centered")
st.title("🎙️ MOSS-TTSD Podcast Dialogue Generator")
st.caption("Multi-speaker dialogue powered by the official MOSS-TTSD API")

# --- Load API Key ---
try:
    API_KEY = st.secrets["MOSS_API_KEY"]
except Exception:
    st.error("Missing `MOSS_API_KEY` in Streamlit Secrets.")
    st.stop()

BASE_URL = "https://api.mosi.cn"
AUTH_HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Platform": "moss-platform",
}


# --- Fetch Voices (single page + retry; avoids offset:750 502 crash) ---
@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_voices_raw(api_key: str, limit: int = 100) -> list[dict]:
    """
    Fetch only the first page of voices.
    Deep pagination (offset:750+) was causing 502 Bad Gateway.
    Raising inside the cached function ensures failures are never cached.
    """
    resp = requests.get(
        f"{BASE_URL}/v1/audio/voices",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Platform": "moss-platform",
        },
        params={"limit": limit},
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()
    return payload.get("data", [])


def fetch_voices(api_key: str, max_retries: int = 3) -> list[dict]:
    last_err = None
    for attempt in range(max_retries):
        try:
            return _fetch_voices_raw(api_key)
        except requests.RequestException as e:
            last_err = e
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # 1s, 2s, 4s
    raise last_err


def voice_label(v: dict) -> str:
    vid = v.get("id", "")
    name = v.get("name") or v.get("display_name") or vid
    gender = v.get("gender") or v.get("sex") or ""
    return f"{name} ({gender}) — {vid}" if gender else f"{name} — {vid}"


# --- Voice Loading UI with Manual Fallback ---
voices = []
voice_error = None

with st.spinner("Loading voices from your MOSS account..."):
    try:
        voices = fetch_voices(API_KEY)
    except requests.RequestException as e:
        voice_error = str(e)

if voice_error:
    st.warning(f"Could not fetch voices automatically: {voice_error}")
    st.info("You can retry or manually paste a Voice ID below to continue.")
    if st.button("Clear Voice Cache & Retry"):
        _fetch_voices_raw.clear()
        st.rerun()

voice_options = {}
if voices:
    for v in voices:
        if v.get("id"):
            voice_options[voice_label(v)] = v["id"]

# --- Speaker Setup ---
st.subheader("1. Choose Voices")

use_manual = (len(voice_options) == 0) or st.checkbox("Enter Voice IDs manually", value=False)

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Speaker A**")
    if use_manual:
        voice_a_id = st.text_input("Speaker A Voice ID", key="manual_a")
    else:
        a_label = st.selectbox("Voice for A", list(voice_options.keys()), index=0)
        voice_a_id = voice_options[a_label]

with col2:
    st.markdown("**Speaker B**")
    if use_manual:
        voice_b_id = st.text_input("Speaker B Voice ID", key="manual_b")
    else:
        default_b = 1 if len(voice_options) > 1 else 0
        b_label = st.selectbox("Voice for B", list(voice_options.keys()), index=default_b)
        voice_b_id = voice_options[b_label]

# --- Dialogue Script Input ---
st.subheader("2. Podcast Script")
st.caption("Prefix each line with `A:` or `B:` (multi-turn supported).")

default_script = (
    "A: Welcome back to the podcast! Today we're building an AI generated show.\n"
    "B: [laugh] I'm excited. It only took us three years of planning!\n"
    "A: Better late than never. Let's dive right in.\n"
    "B: [sigh] Please keep the dad jokes to a minimum this time."
)

script_text = st.text_area(
    "Dialogue Script",
    value=default_script,
    height=240,
)

# --- Parse Script ---
def parse_script(raw: str):
    segments = []
    current_speaker = "speaker_a"
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        upper = line.upper()
        if upper.startswith("SPEAKER A:") or upper.startswith("A:"):
            current_speaker = "speaker_a"
            text = line.split(":", 1)[1].strip()
        elif upper.startswith("SPEAKER B:") or upper.startswith("B:"):
            current_speaker = "speaker_b"
            text = line.split(":", 1)[1].strip()
        else:
            text = line

        if text:
            if segments and segments[-1]["speaker"] == current_speaker:
                segments[-1]["text"] += " " + text
            else:
                segments.append({"speaker": current_speaker, "text": text})
    return segments


# --- Generate ---
st.subheader("3. Generate")

model_choice = st.selectbox(
    "MOSS Model",
    ["moss-ttsd-1.0"],
    index=0,
)

if st.button("Generate Podcast Audio", type="primary"):
    if not voice_a_id or not voice_b_id:
        st.error("Both Speaker A and Speaker B need a Voice ID.")
        st.stop()

    segments = parse_script(script_text)
    if not segments:
        st.error("No dialogue segments found in the script.")
        st.stop()

    total_chars = sum(len(s["text"]) for s in segments)
    st.caption(f"Parsed {len(segments)} dialogue turns, {total_chars:,} characters total.")

    if total_chars > 45000:
        st.warning(
            "This script is very long. The API supports up to ~40 minutes per call; "
            "consider splitting the episode into two parts if generation times out."
        )

    payload = {
        "model": model_choice,
        "speakers": [
            {"id": "speaker_a", "voice_id": voice_a_id},
            {"id": "speaker_b", "voice_id": voice_b_id},
        ],
        "segments": segments,
        "response_format": "wav",
        "delivery_method": "audio",
    }

    with st.spinner("Generating audio... long scripts may take several minutes."):
        try:
            resp = requests.post(
                f"{BASE_URL}/v1/audio/speech/speakers",
                headers=AUTH_HEADERS,
                json=payload,
                timeout=900,
            )
            if resp.status_code != 200:
                st.error(
                    f"API error {resp.status_code}:\n\n{resp.text}\n\n"
                    "If this mentions an incompatible voice, try a different Voice ID."
                )
                st.stop()

            audio_bytes = resp.content
            st.success("Audio generated successfully!")
            st.audio(audio_bytes, format="audio/wav")
            st.download_button(
                "Download Podcast WAV",
                data=audio_bytes,
                file_name="podcast_dialogue.wav",
                mime="audio/wav",
            )
        except requests.RequestException as e:
            st.error(f"Request failed: {e}")
