import time
import requests
import streamlit as st

# ==============================================================================
# PAGE CONFIG
# ==============================================================================
st.set_page_config(
    page_title="MOSS Studio — Podcast Dialogue Generator",
    page_icon="🎙️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CUSTOM SAAS CSS
# ==============================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 15% 10%, rgba(99, 102, 241, 0.16), transparent 35%),
            radial-gradient(circle at 85% 15%, rgba(236, 72, 153, 0.12), transparent 35%),
            radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.08), transparent 40%),
            #070A12;
        color: #F8FAFC;
    }

    header {
        background: transparent !important;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    .block-container {
        max-width: 960px;
        padding-top: 2.2rem;
        padding-bottom: 4rem;
        animation: fadeInUp 0.55s cubic-bezier(0.16, 1, 0.3, 1);
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Hero Header */
    .hero-box {
        background: linear-gradient(135deg, rgba(17, 24, 39, 0.85) 0%, rgba(15, 23, 42, 0.65) 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 22px;
        padding: 28px 32px;
        margin-bottom: 24px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
        position: relative;
        overflow: hidden;
    }

    .hero-box::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6366F1, #A855F7, #EC4899);
    }

    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 0.76rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: #C7D2FE;
        background: rgba(99, 102, 241, 0.14);
        border: 1px solid rgba(99, 102, 241, 0.35);
        padding: 6px 12px;
        border-radius: 999px;
        margin-bottom: 14px;
    }

    .pulse-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #34D399;
        box-shadow: 0 0 10px #34D399;
        animation: pulse 1.8s infinite;
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.45; transform: scale(0.85); }
    }

    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0 0 8px 0;
        color: #FFFFFF;
    }

    .grad-text {
        background: linear-gradient(135deg, #818CF8 0%, #C084FC 50%, #F472B6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-sub {
        color: #94A3B8;
        font-size: 0.96rem;
        margin: 0;
        line-height: 1.5;
    }

    /* Glass Containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(15, 23, 42, 0.62) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 18px !important;
        padding: 20px 22px !important;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.28) !important;
        backdrop-filter: blur(14px);
        transition: border-color 0.25s ease, transform 0.25s ease;
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(129, 140, 248, 0.28) !important;
    }

    /* Section Titles */
    .sec-label {
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: #818CF8;
        margin-bottom: 4px;
    }

    .sec-title {
        font-size: 1.18rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0 0 14px 0;
    }

    /* Host Badges */
    .host-tag {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 5px 11px;
        border-radius: 999px;
        margin-bottom: 8px;
    }

    .host-male {
        background: rgba(56, 189, 248, 0.12);
        color: #7DD3FC;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }

    .host-female {
        background: rgba(244, 114, 182, 0.12);
        color: #F9A8D4;
        border: 1px solid rgba(244, 114, 182, 0.3);
    }

    /* Inputs & Selectboxes */
    div[data-baseweb="select"] > div {
        background-color: #0B1120 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 12px !important;
        min-height: 46px !important;
        color: #F8FAFC !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    div[data-baseweb="select"] > div:hover {
        border-color: rgba(129, 140, 248, 0.55) !important;
    }

    .stTextArea textarea {
        background-color: #0B1120 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 14px !important;
        color: #F1F5F9 !important;
        font-size: 0.96rem !important;
        line-height: 1.65 !important;
        padding: 14px !important;
    }

    .stTextArea textarea:focus {
        border-color: #818CF8 !important;
        box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.18) !important;
    }

    /* Primary Generate Button */
    button[kind="primary"] {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #EC4899 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        font-size: 0.98rem !important;
        letter-spacing: 0.01em;
        box-shadow: 0 10px 25px rgba(99, 102, 241, 0.35) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
        width: 100%;
    }

    button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 14px 30px rgba(139, 92, 246, 0.48) !important;
        filter: brightness(1.06);
    }

    /* Secondary / Quick Tag Buttons */
    button[kind="secondary"] {
        background: rgba(30, 41, 59, 0.85) !important;
        color: #CBD5E1 !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 10px !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        padding: 6px 12px !important;
        transition: all 0.18s ease !important;
    }

    button[kind="secondary"]:hover {
        border-color: #818CF8 !important;
        color: #FFFFFF !important;
        background: rgba(99, 102, 241, 0.2) !important;
    }

    /* Download Button */
    .stDownloadButton button {
        background: rgba(16, 185, 129, 0.15) !important;
        color: #6EE7B7 !important;
        border: 1px solid rgba(16, 185, 129, 0.4) !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 10px 18px !important;
        width: 100%;
        transition: all 0.2s ease !important;
    }

    .stDownloadButton button:hover {
        background: rgba(16, 185, 129, 0.25) !important;
        border-color: #34D399 !important;
        transform: translateY(-1px);
    }

    audio {
        width: 100%;
        border-radius: 12px;
        margin-top: 6px;
        margin-bottom: 8px;
    }

    .stat-bar {
        display: flex;
        gap: 16px;
        flex-wrap: wrap;
        font-size: 0.84rem;
        color: #94A3B8;
        margin: 10px 0 14px 0;
        padding: 10px 14px;
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
    }

    .stat-bar strong {
        color: #E2E8F0;
    }

    .raw-caption {
        font-size: 0.75rem;
        color: #64748B;
        margin-top: -6px;
        margin-bottom: 8px;
        font-family: monospace;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# API SETUP & HEADERS
# ==============================================================================
BASE_URL = "https://api.mosi.cn"

try:
    API_KEY = st.secrets["MOSS_API_KEY"]
except Exception:
    st.error("Missing `MOSS_API_KEY` in Streamlit Secrets. Add it in App Settings → Secrets.")
    st.stop()

AUTH_HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Platform": "moss-platform",
}

# ==============================================================================
# FRIENDLY PERSONA NAMES (maps cryptic UUIDs / E1 / 11 to human names)
# ==============================================================================
MALE_NAMES = [
    "Alex", "Leo", "Daniel", "Marcus", "Ethan", "Noah", "Lucas", "Julian",
    "Adrian", "Victor", "Sam", "Oliver", "Ryan", "Nathan", "Caleb", "Liam",
    "Owen", "Miles", "Hugo", "Felix",
]
MALE_STYLES = [
    "Warm Male Host", "Deep Male Host", "Energetic Male Host", "Calm Male Host",
    "Conversational Male", "Studio Male Narrator",
]
FEMALE_NAMES = [
    "Emma", "Sophia", "Mia", "Olivia", "Ava", "Chloe", "Maya", "Hannah",
    "Leah", "Nora", "Lily", "Zoe", "Clara", "Elena", "Grace", "Aria",
    "Stella", "Violet", "Luna", "Ivy",
]
FEMALE_STYLES = [
    "Warm Female Host", "Bright Female Host", "Calm Female Host", "Studio Female Host",
    "Conversational Female", "Expressive Female Narrator",
]


def detect_gender(v: dict) -> str:
    """Infer gender if API provides it; otherwise alternate by index later."""
    raw = " ".join(
        str(v.get(k, "")).lower()
        for k in ("gender", "sex", "name", "display_name", "category")
    )
    if any(token in raw for token in ("female", "woman", "girl", "f1", " f")):
        return "female"
    if any(token in raw for token in ("male", "man", "boy", "m1", " m")):
        return "male"
    return ""


def build_friendly_voice_map(voices: list[dict]) -> list[dict]:
    """
    Preserve API order (so index 0 and 1 remain known-working TTSD voices),
    but assign memorable human names and gender badges.
    """
    mapped = []
    male_idx = 0
    female_idx = 0

    for i, v in enumerate(voices):
        vid = v.get("id")
        if not vid:
            continue

        raw_name = str(v.get("name") or v.get("display_name") or "").strip()
        detected = detect_gender(v)

        # Default alternation: index 0 -> Male (Host A), index 1 -> Female (Host B)
        gender = detected or ("male" if i % 2 == 0 else "female")

        if gender == "male":
            base = MALE_NAMES[male_idx % len(MALE_NAMES)]
            style = MALE_STYLES[male_idx % len(MALE_STYLES)]
            suffix = f" {male_idx // len(MALE_NAMES) + 1}" if male_idx >= len(MALE_NAMES) else ""
            persona = f"{base}{suffix}"
            male_idx += 1
            label = f"🎙️ {persona} — {style}"
        else:
            base = FEMALE_NAMES[female_idx % len(FEMALE_NAMES)]
            style = FEMALE_STYLES[female_idx % len(FEMALE_STYLES)]
            suffix = f" {female_idx // len(FEMALE_NAMES) + 1}" if female_idx >= len(FEMALE_NAMES) else ""
            persona = f"{base}{suffix}"
            female_idx += 1
            label = f"🎙️ {persona} — {style}"

        mapped.append(
            {
                "label": label,
                "persona": persona,
                "gender": gender,
                "voice_id": vid,
                "raw_name": raw_name,
            }
        )
    return mapped


# ==============================================================================
# FETCH VOICES (single page + retry; avoids deep cursor 502)
# ==============================================================================
@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_voices_raw(api_key: str, limit: int = 100) -> list[dict]:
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
    return resp.json().get("data", [])


def fetch_voices(api_key: str, max_retries: int = 3) -> list[dict]:
    last_err = None
    for attempt in range(max_retries):
        try:
            return _fetch_voices_raw(api_key)
        except requests.RequestException as e:
            last_err = e
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    raise last_err


# ==============================================================================
# HERO HEADER
# ==============================================================================
st.markdown(
    """
    <div class="hero-box">
        <div class="status-pill"><span class="pulse-dot"></span> MOSS-TTSD v1.0 · Neural Dialogue Studio</div>
        <h1 class="hero-title">Podcast <span class="grad-text">Dialogue Engine</span></h1>
        <p class="hero-sub">Generate natural multi-speaker podcast audio with distinct host personas, emotion tags, and long-form turn-taking.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# LOAD VOICES
# ==============================================================================
voices_raw = []
voice_error = None

with st.spinner("Connecting to MOSS voice library..."):
    try:
        voices_raw = fetch_voices(API_KEY)
    except requests.RequestException as e:
        voice_error = str(e)

friendly_voices = build_friendly_voice_map(voices_raw)

# ==============================================================================
# STEP 1: CAST & VOICES
# ==============================================================================
with st.container(border=True):
    st.markdown('<div class="sec-label">Step 01</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title">Cast & Host Personas</div>', unsafe_allow_html=True)

    if voice_error:
        st.warning(f"Could not fetch voices automatically: {voice_error}")
        if st.button("Retry Voice Fetch"):
            _fetch_voices_raw.clear()
            st.rerun()

    manual_mode = st.checkbox(
        "Advanced: Enter raw Voice IDs manually",
        value=(len(friendly_voices) == 0),
    )

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<span class="host-tag host-male">● Host A · Male Voice</span>', unsafe_allow_html=True)
        if manual_mode:
            voice_a_id = st.text_input("Speaker A Voice ID", key="manual_a", placeholder="Paste voice UUID...")
            persona_a = "Custom A"
        else:
            labels = [v["label"] for v in friendly_voices]
            default_a = 0
            selected_a_label = st.selectbox("Voice for Speaker A", labels, index=default_a, key="voice_select_a")
            selected_a = next(v for v in friendly_voices if v["label"] == selected_a_label)
            voice_a_id = selected_a["voice_id"]
            persona_a = selected_a["persona"]
            raw_a = selected_a["raw_name"]
            st.markdown(
                f'<div class="raw-caption">Persona: {persona_a} · Code: {raw_a or "default"} · ID: {voice_a_id[:8]}…</div>',
                unsafe_allow_html=True,
            )

    with col_b:
        st.markdown('<span class="host-tag host-female">● Host B · Female Voice</span>', unsafe_allow_html=True)
        if manual_mode:
            voice_b_id = st.text_input("Speaker B Voice ID", key="manual_b", placeholder="Paste voice UUID...")
            persona_b = "Custom B"
        else:
            labels = [v["label"] for v in friendly_voices]
            default_b = 1 if len(labels) > 1 else 0
            selected_b_label = st.selectbox("Voice for Speaker B", labels, index=default_b, key="voice_select_b")
            selected_b = next(v for v in friendly_voices if v["label"] == selected_b_label)
            voice_b_id = selected_b["voice_id"]
            persona_b = selected_b["persona"]
            raw_b = selected_b["raw_name"]
            st.markdown(
                f'<div class="raw-caption">Persona: {persona_b} · Code: {raw_b or "default"} · ID: {voice_b_id[:8]}…</div>',
                unsafe_allow_html=True,
            )

# ==============================================================================
# STEP 2: SCRIPT EDITOR
# ==============================================================================
if "script_text" not in st.session_state:
    st.session_state["script_text"] = (
        "A: Welcome back to the show! Today we're building an AI-generated podcast studio.\n"
        "B: [laugh] I'm genuinely excited. It only took us three years of planning!\n"
        "A: Better late than never. Let's dive right into the workflow.\n"
        "B: [sigh] Please keep the dad jokes to a minimum this time."
    )


def insert_tag(tag: str):
    st.session_state["script_text"] = st.session_state["script_text"].rstrip() + f" {tag} "


with st.container(border=True):
    st.markdown('<div class="sec-label">Step 02</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title">Podcast Script</div>', unsafe_allow_html=True)
    st.caption("Start each line with `A:` or `B:`. Insert emotion/vocal cues anywhere in the line.")

    tag_cols = st.columns(5)
    quick_tags = ["[laugh]", "[sigh]", "[cheerful]", "[whisper]", "[gasp]"]
    for col, tag in zip(tag_cols, quick_tags):
        with col:
            st.button(tag, key=f"tag_{tag}", on_click=insert_tag, args=(tag,), use_container_width=True)

    script_text = st.text_area(
        "Dialogue Script",
        key="script_text",
        height=230,
        label_visibility="collapsed",
    )


# ==============================================================================
# PARSER & ESTIMATOR
# ==============================================================================
def parse_script(raw: str) -> list[dict]:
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


parsed_segments = parse_script(script_text)
total_chars = sum(len(s["text"]) for s in parsed_segments)
est_seconds = int(total_chars / 13.5) if total_chars else 0
est_min, est_sec = divmod(est_seconds, 60)

st.markdown(
    f"""
    <div class="stat-bar">
        <span>Dialogue Turns: <strong>{len(parsed_segments)}</strong></span>
        <span>Characters: <strong>{total_chars:,}</strong></span>
        <span>Estimated Runtime: <strong>~{est_min}m {est_sec:02d}s</strong></span>
        <span>Cast: <strong>{persona_a} &amp; {persona_b}</strong></span>
    </div>
    """,
    unsafe_allow_html=True,
)

if total_chars > 45000:
    st.warning(
        "Script exceeds ~45,000 characters (~40 minutes). Split into two episodes/parts to avoid single-call limits."
    )

# ==============================================================================
# STEP 3: GENERATE
# ==============================================================================
with st.container(border=True):
    st.markdown('<div class="sec-label">Step 03</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title">Render Studio Audio</div>', unsafe_allow_html=True)

    model_choice = st.selectbox("MOSS Model", ["moss-ttsd-1.0"], index=0)

    generate_clicked = st.button("✨ Generate Podcast Audio", type="primary")

    if generate_clicked:
        if not voice_a_id or not voice_b_id:
            st.error("Both Speaker A and Speaker B need a valid Voice ID.")
            st.stop()
        if not parsed_segments:
            st.error("No dialogue segments found. Use `A:` and `B:` prefixes.")
            st.stop()

        payload = {
            "model": model_choice,
            "speakers": [
                {"id": "speaker_a", "voice_id": voice_a_id},
                {"id": "speaker_b", "voice_id": voice_b_id},
            ],
            "segments": parsed_segments,
            "response_format": "wav",
            "delivery_method": "audio",
        }

        with st.spinner(f"Rendering dialogue with {persona_a} & {persona_b}... long scripts may take a few minutes."):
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
                        "If a voice is incompatible with TTSD, try another persona."
                    )
                else:
                    st.session_state["rendered_audio"] = resp.content
                    st.session_state["rendered_meta"] = {
                        "persona_a": persona_a,
                        "persona_b": persona_b,
                        "turns": len(parsed_segments),
                        "chars": total_chars,
                    }
            except requests.RequestException as e:
                st.error(f"Request failed: {e}")

# ==============================================================================
# OUTPUT PLAYER (Persists across reruns)
# ==============================================================================
if "rendered_audio" in st.session_state:
    meta = st.session_state.get("rendered_meta", {})
    with st.container(border=True):
        st.markdown('<div class="sec-label">Output</div>', unsafe_allow_html=True)
        st.markdown('<div class="sec-title">🎧 Mastered Podcast Preview</div>', unsafe_allow_html=True)
        st.success(
            f"Audio generated successfully · Hosts: {meta.get('persona_a', 'A')} & {meta.get('persona_b', 'B')} · "
            f"{meta.get('turns', 0)} turns ({meta.get('chars', 0):,} chars)"
        )
        st.audio(st.session_state["rendered_audio"], format="audio/wav")
        st.download_button(
            "⬇️ Download Podcast WAV",
            data=st.session_state["rendered_audio"],
            file_name="podcast_dialogue.wav",
            mime="audio/wav",
        )
