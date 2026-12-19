import os
import io
import base64
import copy
import html
import json
import uuid
import tempfile
from datetime import datetime

import requests
import streamlit as st
from faster_whisper import WhisperModel
from gtts import gTTS

APP_NAME = "CareBridge"

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title=f"{APP_NAME} | Healthcare Translation Hub",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. INTERFACE DESIGN
# =========================================================
# Cards are built with st.container(key="...") and styled through the
# generated ".st-key-<key>" class. This is what actually wraps widgets
# (a "<div>" opened in one st.markdown call cannot wrap later widgets).

st.markdown("""
<style>
/* ---------- Page shell ---------- */
.stApp { background:#F4F6F9; color:#172033; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1650px; padding-top:3.4rem; padding-bottom:2.5rem; }
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
[data-testid="stMain"] h4 { color:#172033; letter-spacing:-0.2px; }
[data-testid="stMain"] [data-testid="stCaptionContainer"] { color:#788395; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] { background:#191E2A !important; }
section[data-testid="stSidebar"] * { color:#DCE4F0; }
section[data-testid="stSidebar"] hr { border-color:#2B3245; margin:14px 0; }
section[data-testid="stSidebar"] div[role="radiogroup"] { gap:4px; }
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    width:100%; padding:11px 14px; border-radius:10px;
    border-left:3px solid transparent; cursor:pointer;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display:none; }
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background:#232938; }
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background:#262C3B; border-left-color:#D9273D;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label p { font-size:15px; }
.brand { display:flex; align-items:center; gap:14px; padding:4px 2px 6px; }
.brand-mark {
    width:52px; height:52px; border-radius:14px; background:#D9273D;
    border:3px solid #FFB000; color:#fff !important; display:flex;
    align-items:center; justify-content:center; font-size:26px; font-weight:800; flex-shrink:0;
}
.brand-name { font-size:23px; font-weight:750; color:#fff !important; line-height:1.1; }
.brand-caption { font-size:13px; color:#AAB5C7 !important; margin-top:3px; }
.side-heading {
    font-size:11px; letter-spacing:1.2px; font-weight:700; color:#8895AB !important;
    margin:6px 0 8px; display:flex; justify-content:space-between;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] {
    background:#232938; border:1px solid #2F3647; color:#DCE4F0;
    justify-content:flex-start; text-align:left; border-radius:10px;
    min-height:40px; font-weight:500; padding:0.4rem 0.8rem;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover {
    background:#2C3345; border-color:#D9273D; color:#fff;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] p {
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-size:13px;
}
.side-empty { color:#8895AB !important; font-size:13px; padding:4px 2px 10px; }

/* ---------- Cards ---------- */
[class*="st-key-card_"] {
    background:#FFFFFF; border:1px solid #E4E8EF; border-radius:20px;
    padding:24px; box-shadow:0 3px 12px rgba(20,30,50,.035);
}
[class*="st-key-panel_"] {
    background:#F5F6FA; border:1px solid #E5E8EF; border-radius:17px; padding:18px 18px 20px;
}
.section-title-row { display:flex; align-items:center; gap:14px; }
.section-title-row h2 { font-size:21px; color:#172033; margin:0 0 4px; padding:0; }
.section-title-row p { color:#788395; margin:0; font-size:14px; }
.heart-icon {
    width:44px; height:44px; border-radius:12px; background:#D9273D; color:#fff;
    display:flex; align-items:center; justify-content:center; font-size:22px; flex-shrink:0;
}
.panel-title { font-size:19px; font-weight:700; color:#172033; margin:0; }
.panel-lang { font-size:14px; color:#788395; margin:2px 0 6px; }
.card-title { font-size:17px; font-weight:750; color:#172033; letter-spacing:.2px; margin:0; }
.card-sub { font-size:13.5px; color:#788395; margin:3px 0 12px; }
.page-heading { font-size:27px; font-weight:750; color:#172033; margin:0 0 18px; }
.muted { color:#788395; }

/* ---------- Waveform + badges ---------- */
.wave-row { display:flex; align-items:center; justify-content:space-between; margin:6px 0 14px; }
.wave { display:flex; align-items:center; gap:4px; height:42px; }
.wave span { display:block; width:4px; background:#98A5B8; border-radius:5px; }
.mic-symbol {
    background:#FFB000; color:#172033; border-radius:50%; width:46px; height:46px;
    display:flex; align-items:center; justify-content:center; font-size:20px;
    box-shadow:0 4px 10px #ffb00040;
}
.top-badge {
    border-radius:28px; padding:10px 14px; font-size:13px; font-weight:650;
    text-align:center; white-space:nowrap;
}
.badge-red { background:#FFE2E5; color:#D9273D; }
.badge-yellow { background:#FFF1C6; color:#A76600; }
.badge-green { background:#DDF5E7; color:#18834A; }
.profile-badge {
    width:46px; height:46px; border:3px solid #FFB000; border-radius:50%;
    background:#191E2A; color:#FFB000; display:flex; align-items:center;
    justify-content:center; font-weight:800; margin-left:auto;
}
.tag { border-radius:25px; padding:6px 11px; font-size:11px; font-weight:750; white-space:nowrap; }
.tag-red { background:#D9273D; color:#fff; }
.tag-yellow { background:#FFB000; color:#172033; }
.tag-green { background:#18834A; color:#fff; }

/* ---------- Output box + status rows ---------- */
.out-box {
    background:#fff; border:1px solid #DCE3EC; border-radius:12px; padding:14px 16px;
    min-height:150px; font-size:15px; line-height:1.6; color:#172033; overflow-wrap:anywhere;
}
.out-box.empty { color:#8A94A6; }
.status-row {
    display:flex; justify-content:space-between; align-items:center;
    margin-top:12px; color:#788395; font-size:14px;
}
.status-row b { font-size:14px; }
.st-ready { color:#18834A; } .st-review { color:#B7791F; } .st-wait { color:#8A94A6; }
.notice { color:#788395; font-size:12px; line-height:1.65; padding-top:10px; }

/* ---------- Glossary rows ---------- */
.clinical-detail {
    display:flex; align-items:center; justify-content:space-between; gap:12px;
    padding:15px 0; border-bottom:1px solid #E4E8EF;
}
.clinical-detail:last-child { border-bottom:none; }
.clinical-detail b { font-size:15px; color:#172033; }
.clinical-detail p { font-size:14px; color:#788395; margin:4px 0 0; overflow-wrap:anywhere; }

/* ---------- Widgets ---------- */
div[data-testid="stTextArea"] textarea {
    background:#fff !important; border:1px solid #DCE3EC; border-radius:12px !important;
    color:#172033 !important; -webkit-text-fill-color:#172033 !important;
    font-size:15px; line-height:1.6;
}
div[data-testid="stAudioInput"] { padding:2px 0 6px; }
[data-testid="stMain"] button[data-testid="stBaseButton-primary"] {
    background:#D9273D; color:#fff; border:0; border-radius:12px; font-weight:650; min-height:44px;
}
[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:hover { background:#B91E32; color:#fff; }
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
    background:#fff; color:#172033; border:1px solid #DCE3EC; border-radius:12px;
    font-weight:600; min-height:44px;
}
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover { border-color:#D9273D; color:#D9273D; }
div[data-testid="stDownloadButton"] button { background:#D9273D; color:#fff; border:0; border-radius:12px; }
button[data-baseweb="tab"] { font-weight:650; font-size:15px; }
div[data-baseweb="tab-highlight"] { background-color:#D9273D !important; }
button[data-baseweb="tab"][aria-selected="true"] { color:#D9273D; }
div[data-testid="stMetric"] {
    background:#fff; border:1px solid #E4E8EF; border-radius:16px; padding:16px 18px;
}
@media (max-width:1000px) {
    [class*="st-key-card_"] { padding:16px; }
    .top-badge { font-size:11px; padding:8px; }
}

/* ---------- Readability on any Streamlit theme (fixes white-on-white text) ---------- */
[data-testid="stMain"] { color:#172033; }
[data-testid="stMain"] label p, [data-testid="stWidgetLabel"] p { color:#172033; }
div[data-testid="stMetric"] * { color:#172033 !important; }
div[data-testid="stMetric"] [data-testid="stMetricLabel"] * { color:#788395 !important; font-weight:600; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] * { font-size:34px; font-weight:750; }
button[data-baseweb="tab"] p { color:#172033; }
button[data-baseweb="tab"][aria-selected="true"] p { color:#D9273D; }
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] p { color:#172033; }
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover p { color:#D9273D; }
[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p { color:#fff; }
[data-testid="stMain"] div[data-baseweb="select"] > div {
    background:#fff; border:1px solid #DCE3EC; border-radius:12px; min-height:48px;
}
[data-testid="stMain"] div[data-baseweb="select"] * { color:#172033 !important; }
[data-testid="stMain"] div[data-baseweb="select"] svg { fill:#172033; }
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li { background:#fff !important; color:#172033 !important; }
div[data-baseweb="popover"] li:hover { background:#F4F6F9 !important; }
[data-testid="stMain"] div[data-baseweb="input"] > div { background:#fff; border:1px solid #DCE3EC; border-radius:12px; }
[data-testid="stMain"] div[data-baseweb="input"] input { color:#172033 !important; -webkit-text-fill-color:#172033 !important; }
button[data-testid="stBaseButton-pillsActive"], button[data-testid="stBaseButton-segmented_controlActive"] { background:#D9273D !important; }
button[data-testid="stBaseButton-segmented_controlActive"] p { color:#fff !important; }
section[data-testid="stSidebar"] div[data-testid="stRadio"] > div,
section[data-testid="stSidebar"] div[role="radiogroup"] { width:100%; }
section[data-testid="stSidebar"] div[role="radiogroup"] label { display:flex; }

/* ---------- Brand logo ---------- */
.brand-logo {
    background:#fff; border-radius:14px; width:66px; height:52px; flex-shrink:0;
    display:flex; align-items:center; justify-content:center; box-shadow:0 2px 8px rgba(0,0,0,.25);
}
.brand-logo img { width:54px; height:auto; display:block; }
.brand-name { font-size:21px !important; }
.logo-img { width:100%; max-width:270px; height:auto; display:block; margin:0 0 8px; }
[class*="st-key-card_hero"] { min-height:440px; }

/* ---------- Photo cards ---------- */
.photo-card {
    position:relative; border-radius:20px; overflow:hidden; display:flex; align-items:flex-end;
    background-size:cover, cover, cover; background-position:center, center, center;
    background-repeat:no-repeat; box-shadow:0 6px 20px rgba(20,30,50,.12);
}
.photo-caption { padding:18px 20px; display:flex; flex-direction:column; gap:4px; width:100%; }
.photo-caption b { font-size:18px; color:#fff; font-weight:700; line-height:1.25; }
.photo-caption span { font-size:13.5px; color:#E6F3F5; line-height:1.5; }
.step { display:flex; gap:14px; align-items:flex-start; padding:12px 0; border-bottom:1px solid #E4E8EF; }
.step:last-child { border-bottom:none; }
.step-num {
    width:30px; height:30px; border-radius:50%; background:#D9273D; color:#fff; font-weight:750;
    display:flex; align-items:center; justify-content:center; flex-shrink:0; font-size:14px;
}
.step b { color:#172033; } .step p { margin:2px 0 0; color:#788395; font-size:14px; }

/* ---------- Dictionary rows ---------- */
.term-head, .term-row { display:grid; grid-template-columns:1fr 36px 1fr; gap:10px; align-items:center; }
.term-head { padding:0 18px 8px; font-size:12px; letter-spacing:1px; font-weight:700; color:#788395; }
.term-row {
    background:#fff; border:1px solid #E4E8EF; border-radius:14px; padding:13px 18px; margin-bottom:8px;
}
.term-row:hover { border-color:#1B8C9C; box-shadow:0 3px 10px rgba(27,140,156,.10); }
.term-cell { font-size:16px; font-weight:600; color:#172033; overflow-wrap:anywhere; }
.term-cell small { display:block; font-weight:400; font-size:12px; color:#8A94A6; margin-top:2px; }
.term-arrow { text-align:center; color:#1B8C9C; font-weight:700; }
.term-count { color:#788395; font-size:13px; margin:2px 0 10px; }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. SETTINGS / HELPERS
# =========================================================

def get_setting(name, default=""):
    """Read settings from Streamlit secrets or environment variables."""
    try:
        if name in st.secrets:
            return st.secrets[name]
        if name.startswith("OPENROUTER_") and "openrouter" in st.secrets:
            nested_name = name.replace("OPENROUTER_", "").lower()
            key = "api_key" if nested_name == "api_key" else "model"
            return st.secrets["openrouter"].get(key, default)
    except Exception:
        pass
    return os.environ.get(name, default)


def esc(value):
    """Escape text before placing it inside HTML."""
    return html.escape(str(value if value is not None else ""))


# ---------- Logo + photo assets ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


@st.cache_data(show_spinner=False)
def file_to_data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    with open(path, "rb") as handle:
        return f"data:{MIME.get(ext, 'image/png')};base64," + base64.b64encode(handle.read()).decode()


def asset_uri(filename):
    path = os.path.join(ASSET_DIR, filename)
    return file_to_data_uri(path) if os.path.exists(path) else ""


# Free-to-use Pexels photos. To use your own picture for a slot, save it as
# assets/photos/<slot>.jpg (or .png/.webp). A local file always wins over the URL.
PEXELS = "https://images.pexels.com/photos/{0}/pexels-photo-{0}.jpeg?auto=compress&cs=tinysrgb&dpr=1&w={1}"
PHOTO_URLS = {
    "hero": PEXELS.format(4266944, 1260),      # healthcare professional and patient discussing treatment
    "doctor": PEXELS.format(4266930, 900),     # doctor and patient consultation
    "tablet": PEXELS.format(4266943, 900),     # doctor consulting a patient using a tablet
    "comfort": PEXELS.format(6129446, 900),    # doctor comforting a patient in a medical office
    "waiting": PEXELS.format(6129116, 900),    # clinic waiting room, patients speaking with a doctor
    "scrubs": PEXELS.format(4266934, 900),     # doctor in scrubs consulting a patient with a tablet
}


def photo_src(slot):
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        path = os.path.join(ASSET_DIR, "photos", slot + ext)
        if os.path.exists(path):
            return file_to_data_uri(path)
    return PHOTO_URLS.get(slot, "")


def photo_card(slot, title="", text="", height=260):
    """A rounded photo with a caption. If the image cannot load, the teal gradient layer shows instead."""
    url = esc(photo_src(slot))
    caption = ""
    if title:
        caption = f"<div class='photo-caption'><b>{esc(title)}</b>" + (f"<span>{esc(text)}</span>" if text else "") + "</div>"
    style = (f"min-height:{height}px;background-image:linear-gradient(180deg,rgba(8,40,52,0) 38%,rgba(8,40,52,.82) 100%),"
             f"url('{url}'),linear-gradient(135deg,#1B8C9C,#5FBF9A)")
    return f'<div class="photo-card" style="{style}">{caption}</div>'


languages = {
    "English": "en",
    "Spanish": "es",
    "Arabic": "ar",
    "French": "fr",
    "Hindi": "hi",
    "Urdu": "ur",
    "Malayalam": "ml",
    "Tamil": "ta",
    "German": "de",
    "Portuguese": "pt",
}
RTL_LANGUAGES = {"Arabic", "Urdu"}
language_names = list(languages.keys())

DETAIL_KEYS = ["symptom", "location", "duration", "medication", "allergy", "dosage"]
URGENCY_LEVELS = {
    "Routine": ("ROUTINE", "green"),
    "Attention": ("NEEDS ATTENTION", "yellow"),
    "Possible emergency": ("HIGH URGENCY", "red"),
}


# =========================================================
# 4. SPEECH RECOGNITION (faster-whisper, local)
# =========================================================

@st.cache_resource
def load_whisper_model():
    return WhisperModel("base", device="cpu", compute_type="int8")


def speech_to_text(audio_file, language_code):
    if audio_file is None:
        raise ValueError("Please record an audio message first.")
    audio_bytes = audio_file.getvalue()
    if not audio_bytes:
        raise ValueError("The recording is empty. Please record again.")

    model = load_whisper_model()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(audio_bytes)
        temp_path = temp_audio.name
    try:
        segments, _info = model.transcribe(temp_path, language=language_code, beam_size=5)
        transcription = " ".join(s.text.strip() for s in segments).strip()
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    if not transcription:
        raise ValueError("No speech was recognised. Please try recording again.")
    return transcription


# =========================================================
# 5. OPENROUTER TRANSLATION + VERIFICATION
# =========================================================

SYSTEM_PROMPT = """
You are an AI healthcare translation assistant.

Your responsibility is to translate healthcare communication accurately and identify uncertainty.

IMPORTANT RULES:
1. Translate the original message into the requested language.
2. Preserve the original meaning, dates, times, numbers, medicine names, measurements and dosages.
3. Do not add medical advice or invent information.
4. Identify complex medical terminology.
5. Identify words and phrases with multiple meanings.
6. Identify incomplete or unclear medical instructions.
7. If a phrase is ambiguous, DO NOT guess its meaning. Mark the relevant translation as [UNCERTAIN].
8. Explain why each flagged phrase needs clarification.
9. When appropriate, provide a simple explanation of complex medical terminology without changing its meaning.
10. Do not diagnose, prescribe or recommend treatment.
11. Do not claim that a translation is medically certified.

Return your answer as valid JSON in this structure:

{
    "translation": "The translated message",
    "flags": [
        {
            "phrase": "The problematic phrase",
            "type": "Ambiguous / Complex / Incomplete",
            "explanation": "Why this phrase needs attention",
            "clarification": "What needs to be confirmed"
        }
    ],
    "review_message": "A short summary of the verification",
    "urgency": {
        "level": "Routine / Attention / Possible emergency",
        "reason": "Short reason based only on words the patient actually said"
    },
    "patient_details": {
        "symptom": "Symptoms explicitly mentioned, otherwise Not stated",
        "location": "Body location explicitly mentioned, otherwise Not stated",
        "duration": "Duration explicitly mentioned, otherwise Not stated",
        "medication": "Medicine name(s) explicitly mentioned, otherwise Not stated",
        "allergy": "Allergy/allergies explicitly mentioned, otherwise Not stated",
        "dosage": "Dose/frequency explicitly mentioned, otherwise Not stated"
    }
}

Extract the six patient details from the original message only. Do not infer, diagnose, fill gaps, or invent
medication/dosage/allergy information. If the message does not explicitly mention a detail, use exactly
"Not stated". Keep extracted details in the source language or concise neutral wording. A symptom is not a diagnosis.
If a medicine name looks misspelled, keep the patient's wording and mention the likely spelling in the flags
instead of silently correcting it.

"urgency" is only an alert for staff, not triage or a diagnosis. Use "Possible emergency" only when the patient
explicitly states a red-flag symptom (for example chest pain, trouble breathing, severe bleeding, fainting,
stroke signs). Use "Attention" for pain or other symptoms that need prompt review. Otherwise use "Routine".

Return an empty flags list if no issues are identified. Return JSON only.
"""


def clean_api_key(value):
    """Remove quotes, spaces, line breaks and a 'Bearer ' prefix that often sneak in when pasting a key."""
    key = str(value or "").strip().strip("\"'\u201c\u201d\u2018\u2019").strip()
    if key.lower().startswith("bearer "):
        key = key[7:].strip()
    return "".join(key.split())


def extract_json(text):
    """Pull one JSON object out of a model reply, tolerating common formatting problems."""
    import re
    if not isinstance(text, str):
        return None
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)   # reasoning models
    text = text.replace("```json", "```").replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("```", "").strip()
    decoder = json.JSONDecoder(strict=False)       # strict=False allows raw line breaks inside strings
    start = text.find("{")
    while start != -1:
        try:
            value, _end = decoder.raw_decode(text[start:])
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            pass
        start = text.find("{", start + 1)
    return None


def call_openrouter_json(system_prompt, user_prompt, max_tokens=2000):
    api_key = clean_api_key(get_setting("OPENROUTER_API_KEY"))
    model = str(get_setting("OPENROUTER_MODEL") or "").strip().strip("\"'")
    if not api_key:
        raise ValueError("OpenRouter API key is missing.")
    if not api_key.startswith("sk-or-"):
        raise ValueError("The OpenRouter key in Secrets doesn't look right. It should start with sk-or-v1- "
                         "(copy it again from openrouter.ai/keys, with no quotes or spaces inside the value).")
    if not model:
        raise ValueError("OpenRouter model ID is missing.")

    last_reply, last_reason = "", ""
    for attempt in range(2):
        extra = ""
        if attempt == 1:
            extra = ("\n\nIMPORTANT: Reply with ONE valid JSON object only. No markdown, no code fences, "
                     "no text before or after it.")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt + extra},
            ],
            "temperature": 0.1,
            "max_tokens": max_tokens * (2 if attempt else 1),
            "response_format": {"type": "json_object"},
        }
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
            json=payload,
            timeout=120,
        )
        if response.status_code == 401:
            raise RuntimeError("OpenRouter rejected the API key (401). Create a new key at openrouter.ai/keys and "
                               "paste it into Secrets as OPENROUTER_API_KEY = \"sk-or-v1-...\" (one pair of quotes, "
                               "no spaces), then reboot the app.")
        if response.status_code == 402:
            raise RuntimeError("OpenRouter says your account has no credit left for this model (402).")
        if response.status_code == 404:
            raise RuntimeError("OpenRouter could not find that model ID (404). Check OPENROUTER_MODEL against "
                               "openrouter.ai/models.")
        if response.status_code != 200:
            raise RuntimeError("OpenRouter error: " + response.text)

        try:
            choice = response.json()["choices"][0]
            content = choice["message"]["content"]
            last_reason = str(choice.get("finish_reason") or "")
        except (KeyError, IndexError, TypeError, ValueError):
            raise ValueError("OpenRouter returned an unexpected response.")
        if isinstance(content, list):               # some models return a list of text parts
            content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
        last_reply = content if isinstance(content, str) else ""

        result = extract_json(last_reply)
        if result is not None:
            return result

    if not last_reply.strip():
        raise ValueError("The AI returned an empty reply. This model may not be suitable. Try a different "
                         "OPENROUTER_MODEL (a standard chat model rather than a 'thinking' or free/tiny one).")
    hint = " The reply was cut off, so try a model with a longer output limit." if last_reason == "length" else ""
    snippet = " ".join(last_reply.split())[:160]
    raise ValueError("The AI returned an invalid JSON response." + hint +
                     " Try a different OPENROUTER_MODEL. What it sent started with: " + snippet)


def translate_with_ai(source_text, source_language, target_language):
    user_prompt = (
        "SOURCE LANGUAGE: " + source_language + "\n"
        "TARGET LANGUAGE: " + target_language + "\n\n"
        "MESSAGE TO TRANSLATE:\n" + source_text
    )
    output = call_openrouter_json(SYSTEM_PROMPT, user_prompt)
    if not isinstance(output.get("translation"), str):
        raise ValueError("Translation is missing.")
    if not isinstance(output.get("flags"), list):
        raise ValueError("Verification flags are invalid.")
    return output


LOOKUP_PROMPT = """
You are a medical terminology assistant for patient-clinician communication.
Given a medical term, give its standard equivalent in the requested languages and one plain-language sentence.
Do not diagnose, give treatment advice, or invent information. If you are unsure of a term, set "uncertain" to true.

Return valid JSON only:
{
    "term_in_source": "The term in the source language",
    "term_in_target": "The term in the target language",
    "plain_explanation": "One short, plain-language sentence in the target language",
    "uncertain": false
}
"""


def lookup_term_with_ai(term, source_language, target_language):
    user_prompt = (
        "TERM: " + term + "\n"
        "SOURCE LANGUAGE: " + source_language + "\n"
        "TARGET LANGUAGE: " + target_language
    )
    output = call_openrouter_json(LOOKUP_PROMPT, user_prompt, max_tokens=500)
    if not isinstance(output.get("term_in_target"), str):
        raise ValueError("The AI did not return a translation of that term.")
    return output


def text_to_speech(text, language):
    buffer = io.BytesIO()
    gTTS(text=text, lang=languages[language], slow=False).write_to_fp(buffer)
    return buffer.getvalue()




# =========================================================
# 5b. MULTILINGUAL MEDICAL DICTIONARY
# =========================================================
# Column order of every row below. Add a term by adding one line.
DICT_LANGUAGES = ["English", "Spanish", "Arabic", "French", "Hindi", "Urdu",
                  "Malayalam", "Tamil", "German", "Portuguese"]

MEDICAL_TERMS_RAW = """
## Diseases & Conditions
Diabetes|Diabetes|السكري|Diabète|मधुमेह|ذیابیطس|പ്രമേഹം|நீரிழிவு நோய்|Diabetes|Diabetes
High blood pressure|Presión arterial alta (hipertensión)|ارتفاع ضغط الدم|Hypertension artérielle|उच्च रक्तचाप|ہائی بلڈ پریشر|ഉയർന്ന രക്തസമ്മർദ്ദം|உயர் இரத்த அழுத்தம்|Bluthochdruck (Hypertonie)|Pressão alta (hipertensão)
Asthma|Asma|الربو|Asthme|दमा|دمہ|ആസ്ത്മ|ஆஸ்துமா|Asthma|Asma
Heart attack|Infarto de miocardio (ataque al corazón)|نوبة قلبية|Crise cardiaque (infarctus)|दिल का दौरा|دل کا دورہ|ഹൃദയാഘാതം|மாரடைப்பு|Herzinfarkt|Ataque cardíaco (infarto)
Stroke|Accidente cerebrovascular (derrame cerebral)|سكتة دماغية|Accident vasculaire cérébral (AVC)|स्ट्रोक (लकवा)|فالج (اسٹروک)|പക്ഷാഘാതം (സ്ട്രോക്ക്)|பக்கவாதம்|Schlaganfall|Acidente vascular cerebral (AVC)
Pneumonia|Neumonía|التهاب رئوي|Pneumonie|निमोनिया|نمونیا|ന്യുമോണിയ|நிமோனியா|Lungenentzündung|Pneumonia
Tuberculosis|Tuberculosis|السل|Tuberculose|तपेदिक (टीबी)|تپ دق (ٹی بی)|ക്ഷയരോഗം|காசநோய்|Tuberkulose|Tuberculose
Cancer|Cáncer|السرطان|Cancer|कैंसर|کینسر|കാൻസർ|புற்றுநோய்|Krebs|Câncer
Malaria|Malaria|الملاريا|Paludisme|मलेरिया|ملیریا|മലേറിയ|மலேரியா|Malaria|Malária
Dengue fever|Dengue|حمى الضنك|Dengue|डेंगू बुखार|ڈینگی بخار|ഡെങ്കിപ്പനി|டெங்கு காய்ச்சல்|Dengue-Fieber|Dengue
COVID-19|COVID-19|كوفيد-19|COVID-19|कोविड-19|کووڈ-19|കോവിഡ്-19|கோவிட்-19|COVID-19|COVID-19
Influenza (flu)|Gripe (influenza)|الإنفلونزا|Grippe|इन्फ्लूएंजा (फ्लू)|انفلوئنزا (فلو)|ഇൻഫ്ലുവൻസ (പനി)|இன்ப்ளூயன்சா (காய்ச்சல்)|Grippe (Influenza)|Gripe (influenza)
Anemia|Anemia|فقر الدم|Anémie|एनीमिया (खून की कमी)|خون کی کمی|വിളർച്ച|இரத்தசோகை|Blutarmut (Anämie)|Anemia
Epilepsy|Epilepsia|الصرع|Épilepsie|मिर्गी|مرگی|അപസ്മാരം|வலிப்பு நோய்|Epilepsie|Epilepsia
Depression|Depresión|الاكتئاب|Dépression|अवसाद (डिप्रेशन)|ڈپریشن (افسردگی)|വിഷാദരോഗം|மனச்சோர்வு|Depression|Depressão
Appendicitis|Apendicitis|التهاب الزائدة الدودية|Appendicite|अपेंडिसाइटिस|اپینڈکس کی سوزش (اپینڈیسائٹس)|അപ്പെൻഡിസൈറ്റിസ്|குடல்வால் அழற்சி|Blinddarmentzündung|Apendicite
Kidney stones|Cálculos renales|حصى الكلى|Calculs rénaux|गुर्दे की पथरी|گردے کی پتھری|വൃക്കയിലെ കല്ല്|சிறுநீரகக் கல்|Nierensteine|Pedras nos rins
Hepatitis|Hepatitis|التهاب الكبد|Hépatite|हेपेटाइटिस|ہیپاٹائٹس|ഹെപ്പറ്റൈറ്റിസ്|கல்லீரல் அழற்சி (ஹெபடைடிஸ்)|Hepatitis (Leberentzündung)|Hepatite
Allergy|Alergia|حساسية|Allergie|एलर्जी|الرجی|അലർജി|ஒவ்வாமை|Allergie|Alergia
Infection|Infección|عدوى|Infection|संक्रमण|انفیکشن|അണുബാധ|தொற்று|Infektion|Infecção
Bone fracture|Fractura|كسر في العظم|Fracture|हड्डी टूटना (फ्रैक्चर)|ہڈی ٹوٹنا (فریکچر)|എല്ലൊടിവ്|எலும்பு முறிவு|Knochenbruch|Fratura

## Symptoms
Pain|Dolor|ألم|Douleur|दर्द|درد|വേദന|வலி|Schmerz|Dor
Chest pain|Dolor en el pecho|ألم في الصدر|Douleur thoracique|सीने में दर्द|سینے میں درد|നെഞ്ചുവേദന|நெஞ்சு வலி|Brustschmerzen|Dor no peito
Headache|Dolor de cabeza|صداع|Mal de tête|सिरदर्द|سر درد|തലവേദന|தலைவலி|Kopfschmerzen|Dor de cabeça
Fever|Fiebre|حمى|Fièvre|बुखार|بخار|പനി|காய்ச்சல்|Fieber|Febre
Cough|Tos|سعال|Toux|खांसी|کھانسی|ചുമ|இருமல்|Husten|Tosse
Shortness of breath|Falta de aire|ضيق في التنفس|Essoufflement|सांस फूलना|سانس پھولنا|ശ്വാസംമുട്ടൽ|மூச்சுத் திணறல்|Atemnot|Falta de ar
Dizziness|Mareo|دوخة|Vertiges|चक्कर आना|چکر آنا|തലകറക്കം|தலைச்சுற்றல்|Schwindel|Tontura
Nausea|Náuseas|غثيان|Nausée|जी मिचलाना|متلی|ഓക്കാനം|குமட்டல்|Übelkeit|Náusea
Vomiting|Vómitos|قيء|Vomissements|उल्टी|قے|ഛർദ്ദി|வாந்தி|Erbrechen|Vômito
Diarrhea|Diarrea|إسهال|Diarrhée|दस्त|اسہال|വയറിളക്കം|வயிற்றுப்போக்கு|Durchfall|Diarreia
Constipation|Estreñimiento|إمساك|Constipation|कब्ज़|قبض|മലബന്ധം|மலச்சிக்கல்|Verstopfung|Prisão de ventre
Fatigue (tiredness)|Cansancio|تعب|Fatigue|थकान|تھکاوٹ|ക്ഷീണം|சோர்வு|Müdigkeit|Cansaço
Rash|Sarpullido|طفح جلدي|Éruption cutanée|त्वचा पर चकत्ते|جلد پر دانے|ചർമ്മത്തിലെ തടിപ്പ്|தோல் தடிப்பு|Hautausschlag|Erupção cutânea
Swelling|Hinchazón|تورم|Gonflement|सूजन|سوجن|നീർവീക്കം|வீக்கம்|Schwellung|Inchaço
Bleeding|Sangrado|نزيف|Saignement|खून बहना|خون بہنا|രക്തസ്രാവം|இரத்தப்போக்கு|Blutung|Sangramento
Numbness|Entumecimiento|خدر|Engourdissement|सुन्नपन|سن ہونا|മരവിപ്പ്|மரத்துப்போதல்|Taubheit|Dormência
Sore throat|Dolor de garganta|التهاب الحلق|Mal de gorge|गले में दर्द|گلے میں درد|തൊണ്ടവേദന|தொண்டை வலி|Halsschmerzen|Dor de garganta
Fainting|Desmayo|إغماء (فقدان الوعي)|Évanouissement|बेहोशी|بے ہوشی|ബോധക്ഷയം|மயக்கம்|Ohnmacht|Desmaio
Palpitations|Palpitaciones|خفقان|Palpitations|दिल की धड़कन तेज़ होना|دل کی دھڑکن تیز ہونا|നെഞ്ചിടിപ്പ് കൂടുക|இதயத் துடிப்பு அதிகரித்தல்|Herzklopfen|Palpitações
Back pain|Dolor de espalda|ألم في الظهر|Mal de dos|पीठ दर्द|کمر درد|നടുവേദന|முதுகு வலி|Rückenschmerzen|Dor nas costas
Abdominal pain|Dolor abdominal|ألم في البطن|Douleur abdominale|पेट दर्द|پیٹ میں درد|വയറുവേദന|வயிற்று வலி|Bauchschmerzen|Dor abdominal

## Body Parts
Heart|Corazón|القلب|Cœur|हृदय (दिल)|دل|ഹൃദയം|இதயம்|Herz|Coração
Lungs|Pulmones|الرئتان|Poumons|फेफड़े|پھیپھڑے|ശ്വാസകോശം|நுரையீரல்|Lunge|Pulmões
Liver|Hígado|الكبد|Foie|जिगर (यकृत)|جگر|കരൾ|கல்லீரல்|Leber|Fígado
Kidney|Riñón|الكلية|Rein|गुर्दा|گردہ|വൃക്ക|சிறுநீரகம்|Niere|Rim
Stomach|Estómago|المعدة|Estomac|आमाशय (पेट)|معدہ|ആമാശയം|இரைப்பை (வயிறு)|Magen|Estômago
Head|Cabeza|الرأس|Tête|सिर|سر|തല|தலை|Kopf|Cabeça
Chest|Pecho|الصدر|Poitrine|छाती|سینہ|നെഞ്ച്|மார்பு|Brust|Peito
Throat|Garganta|الحلق|Gorge|गला|گلا|തൊണ്ട|தொண்டை|Hals|Garganta
Back|Espalda|الظهر|Dos|पीठ|پیٹھ|പുറം|முதுகு|Rücken|Costas
Arm|Brazo|الذراع|Bras|बांह|بازو|കൈ|கை|Arm|Braço
Leg|Pierna|الساق|Jambe|पैर (टांग)|ٹانگ|കാൽ|கால்|Bein|Perna
Eye|Ojo|العين|Œil|आंख|آنکھ|കണ്ണ്|கண்|Auge|Olho
Ear|Oído|الأذن|Oreille|कान|کان|ചെവി|காது|Ohr|Ouvido
Skin|Piel|الجلد|Peau|त्वचा|جلد|ചർമ്മം|தோல்|Haut|Pele
Bone|Hueso|العظم|Os|हड्डी|ہڈی|എല്ല്|எலும்பு|Knochen|Osso
Blood|Sangre|الدم|Sang|खून (रक्त)|خون|രക്തം|இரத்தம்|Blut|Sangue

## Treatment & Medication
Medication|Medicamento|دواء|Médicament|दवा|دوا|മരുന്ന്|மருந்து|Medikament|Medicamento
Prescription|Receta médica|وصفة طبية|Ordonnance|पर्चा (नुस्खा)|نسخہ|കുറിപ്പടി|மருந்துச் சீட்டு|Rezept|Receita médica
Dosage|Dosis|الجرعة|Posologie (dose)|खुराक|خوراک|അളവ് (ഡോസ്)|மருந்தளவு|Dosierung|Dose
Antibiotic|Antibiótico|مضاد حيوي|Antibiotique|एंटीबायोटिक|اینٹی بائیوٹک|ആൻറിബയോട്ടിക്|நுண்ணுயிர் எதிர்ப்பி|Antibiotikum|Antibiótico
Painkiller|Analgésico|مسكّن للألم|Antalgique|दर्द निवारक|درد کش دوا|വേദനസംഹാരി|வலி நிவாரணி|Schmerzmittel|Analgésico
Injection|Inyección|حقنة|Injection|इंजेक्शन|انجیکشن|കുത്തിവയ്പ്പ്|ஊசி|Spritze (Injektion)|Injeção
Vaccine|Vacuna|لقاح|Vaccin|टीका (वैक्सीन)|ویکسین (ٹیکہ)|വാക്സിൻ|தடுப்பூசி|Impfstoff|Vacina
Surgery|Cirugía|جراحة|Chirurgie|शल्य चिकित्सा (ऑपरेशन)|جراحی (آپریشن)|ശസ്ത്രക്രിയ|அறுவை சிகிச்சை|Operation|Cirurgia
X-ray|Radiografía|أشعة سينية|Radiographie|एक्स-रे|ایکس رے|എക്സ്-റേ|எக்ஸ்-ரே|Röntgenaufnahme|Radiografia
Blood test|Análisis de sangre|فحص الدم|Prise de sang|खून की जांच|خون کا ٹیسٹ|രക്തപരിശോധന|இரத்தப் பரிசோதனை|Bluttest|Exame de sangue
Side effects|Efectos secundarios|آثار جانبية|Effets secondaires|दुष्प्रभाव|مضر اثرات|പാർശ്വഫലങ്ങൾ|பக்க விளைவுகள்|Nebenwirkungen|Efeitos colaterais
Every 6 hours|Cada 6 horas|كل 6 ساعات|Toutes les 6 heures|हर 6 घंटे में|ہر 6 گھنٹے بعد|ഓരോ 6 മണിക്കൂറിലും|ஒவ்வொரு 6 மணி நேரத்திற்கும்|Alle 6 Stunden|A cada 6 horas
Twice a day|Dos veces al día|مرتين في اليوم|Deux fois par jour|दिन में दो बार|دن میں دو بار|ദിവസത്തിൽ രണ്ടുതവണ|ஒரு நாளைக்கு இரண்டு முறை|Zweimal täglich|Duas vezes ao dia
Before meals|Antes de las comidas|قبل الوجبات|Avant les repas|खाने से पहले|کھانے سے پہلے|ഭക്ഷണത്തിന് മുമ്പ്|உணவுக்கு முன்|Vor den Mahlzeiten|Antes das refeições
After meals|Después de las comidas|بعد الوجبات|Après les repas|खाने के बाद|کھانے کے بعد|ഭക്ഷണത്തിന് ശേഷം|உணவுக்குப் பிறகு|Nach den Mahlzeiten|Depois das refeições

## Emergency Phrases
I need a doctor|Necesito un médico|أحتاج إلى طبيب|J'ai besoin d'un médecin|मुझे डॉक्टर चाहिए|مجھے ڈاکٹر چاہیے|എനിക്ക് ഒരു ഡോക്ടറെ വേണം|எனக்கு மருத்துவர் வேண்டும்|Ich brauche einen Arzt|Preciso de um médico
Please call an ambulance|Llame a una ambulancia, por favor|من فضلك اتصل بالإسعاف|Appelez une ambulance, s'il vous plaît|कृपया एम्बुलेंस बुलाइए|براہ کرم ایمبولینس بلائیں|ദയവായി ആംബുലൻസ് വിളിക്കൂ|தயவுசெய்து ஆம்புலன்ஸை அழையுங்கள்|Bitte rufen Sie einen Krankenwagen|Por favor, chame uma ambulância
I cannot breathe|No puedo respirar|لا أستطيع التنفس|Je ne peux pas respirer|मुझे सांस लेने में तकलीफ़ हो रही है|مجھے سانس لینے میں دشواری ہے|എനിക്ക് ശ്വസിക്കാൻ കഴിയുന്നില്ല|என்னால் மூச்சு விட முடியவில்லை|Ich bekomme keine Luft|Não consigo respirar
I am allergic to...|Soy alérgico/a a...|لدي حساسية من...|Je suis allergique à...|मुझे ... से एलर्जी है|مجھے ... سے الرجی ہے|എനിക്ക് ... അലർജിയാണ്|எனக்கு ... ஒவ்வாமை உள்ளது|Ich bin allergisch gegen...|Sou alérgico/a a...
I am pregnant|Estoy embarazada|أنا حامل|Je suis enceinte|मैं गर्भवती हूँ|میں حاملہ ہوں|ഞാൻ ഗർഭിണിയാണ്|நான் கர்ப்பமாக இருக்கிறேன்|Ich bin schwanger|Estou grávida
It hurts here|Me duele aquí|يؤلمني هنا|J'ai mal ici|यहाँ दर्द हो रहा है|یہاں درد ہو رہا ہے|ഇവിടെ വേദനിക്കുന്നു|இங்கே வலிக்கிறது|Es tut hier weh|Dói aqui
"""


@st.cache_data
def load_medical_terms():
    """Parse the table above into [{category, terms: {language: text}}]."""
    rows, category = [], "General"
    for line in MEDICAL_TERMS_RAW.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## "):
            category = line[3:].strip()
            continue
        cells = [c.strip() for c in line.split("|")]
        if len(cells) != len(DICT_LANGUAGES):
            continue  # skip malformed rows instead of crashing the app
        rows.append({"category": category, "terms": dict(zip(DICT_LANGUAGES, cells))})
    return rows


# =========================================================
# 6. SESSION STATE + CALLBACKS
# =========================================================

DEFAULT_DETAILS = {k: "Not stated" for k in DETAIL_KEYS}

defaults = {
    "source_text": "",
    "translated_text": "",
    "translation_flags": [],
    "review_message": "",
    "patient_details": DEFAULT_DETAILS,
    "urgency": {"level": "", "reason": ""},
    "audio_output": None,
    "review_checked": False,
    "translation_status": "Ready to translate.",
    "history": [],
    "clinician_notes": "",
}
for _key, _value in defaults.items():
    if _key not in st.session_state:
        st.session_state[_key] = copy.deepcopy(_value)
if "source_language" not in st.session_state:
    st.session_state.source_language = "Spanish"
if "target_language" not in st.session_state:
    st.session_state.target_language = "English"


# Callbacks run BEFORE the script reruns, so they may safely change the value
# of a widget key (such as source_text) that is created later in the script.

def set_phrase(text):
    st.session_state.source_text = text
    reset_result()


def reset_result():
    st.session_state.translated_text = ""
    st.session_state.translation_flags = []
    st.session_state.review_message = ""
    st.session_state.patient_details = copy.deepcopy(DEFAULT_DETAILS)
    st.session_state.urgency = {"level": "", "reason": ""}
    st.session_state.audio_output = None
    st.session_state.review_checked = False
    st.session_state.translation_status = "Ready to translate."


def start_new():
    st.session_state.source_text = ""
    reset_result()
    st.session_state.page = "Live Translation"


def swap_languages():
    old_source = st.session_state.source_language
    st.session_state.source_language = st.session_state.target_language
    st.session_state.target_language = old_source


def load_history(entry_id):
    for entry in st.session_state.history:
        if entry["id"] == entry_id:
            st.session_state.source_language = entry["source_language"]
            st.session_state.target_language = entry["target_language"]
            st.session_state.source_text = entry["source_text"]
            st.session_state.translated_text = entry["translated_text"]
            st.session_state.translation_flags = copy.deepcopy(entry["flags"])
            st.session_state.review_message = entry["review_message"]
            st.session_state.patient_details = copy.deepcopy(entry["details"])
            st.session_state.urgency = copy.deepcopy(entry["urgency"])
            st.session_state.audio_output = None
            st.session_state.review_checked = False
            st.session_state.translation_status = "Loaded from history."
            st.session_state.page = "Live Translation"
            break


def clear_history():
    st.session_state.history = []


def save_history(source_language, target_language):
    st.session_state.history.insert(0, {
        "id": uuid.uuid4().hex[:8],
        "time": datetime.now().strftime("%d %b %H:%M"),
        "source_language": source_language,
        "target_language": target_language,
        "source_text": st.session_state.source_text,
        "translated_text": st.session_state.translated_text,
        "flags": copy.deepcopy(st.session_state.translation_flags),
        "review_message": st.session_state.review_message,
        "details": copy.deepcopy(st.session_state.patient_details),
        "urgency": copy.deepcopy(st.session_state.urgency),
    })
    del st.session_state.history[50:]


def detail_rows(details):
    return [
        ("Symptoms", details.get("symptom", "Not stated"), "SYMPTOM", "red"),
        ("Location", details.get("location", "Not stated"), "LOCATION", "red"),
        ("Duration", details.get("duration", "Not stated"), "TIME", "yellow"),
        ("Medication", details.get("medication", "Not stated"), "MED", "yellow"),
        ("Allergy", details.get("allergy", "Not stated"), "ALLERGY", "red"),
        ("Dosage", details.get("dosage", "Not stated"), "RX", "yellow"),
    ]


def urgency_badge(urgency):
    label, color = URGENCY_LEVELS.get(urgency.get("level", ""), (None, None))
    if not label:
        return "<span class='tag' style='background:#E8ECF2;color:#788395'>NOT ASSESSED</span>"
    return f"<span class='tag tag-{color}'>{label}</span>"


def wave_html(heights):
    return "<div class='wave'>" + "".join(f"<span style='height:{h}px'></span>" for h in heights) + "</div>"


# =========================================================
# 7. SIDEBAR: BRAND, NAVIGATION, HISTORY
# =========================================================

PAGES = [
    "Dashboard", "Live Translation", "Medical Terms Dictionary", "Patient Records",
    "Prescription & Notes", "Emergency SOS", "Print Summary", "Settings",
]
if "page" not in st.session_state:
    st.session_state.page = "Live Translation"

with st.sidebar:
    mark = asset_uri("carebridge_mark.png")
    brand_icon = (f"<div class='brand-logo'><img src='{mark}' alt='{APP_NAME} logo'></div>" if mark
                  else "<div class='brand-mark'>C</div>")
    st.markdown(
        f"<div class='brand'>{brand_icon}<div>"
        f"<div class='brand-name'>{APP_NAME}</div>"
        f"<div class='brand-caption'>Healthcare Translation Hub</div></div></div>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.radio("Navigation", PAGES, key="page", label_visibility="collapsed")
    st.divider()

    history = st.session_state.history
    st.markdown(f"<div class='side-heading'><span>TRANSLATION HISTORY</span><span>{len(history)}</span></div>",
                unsafe_allow_html=True)
    st.button("＋  New translation", key="new_translation", on_click=start_new, width="stretch")
    if not history:
        st.markdown("<div class='side-empty'>No translations yet. They will appear here.</div>",
                    unsafe_allow_html=True)
    for entry in history[:10]:
        snippet = entry["source_text"].replace("\n", " ")
        snippet = snippet[:26] + "…" if len(snippet) > 26 else snippet
        pair = f"{languages[entry['source_language']].upper()}→{languages[entry['target_language']].upper()}"
        st.button(
            f"🕒 {entry['time'][-5:]} · {pair} · {snippet}",
            key=f"hist_{entry['id']}",
            on_click=load_history,
            args=(entry["id"],),
            width="stretch",
            help=entry["source_text"],
        )
    if history:
        st.button("Clear history", key="clear_history", on_click=clear_history, width="stretch")
    st.divider()
    st.caption("AI-assisted patient communication")
    st.caption("Human clinical review required")

page = st.session_state.page


# =========================================================
# 8. TOP LANGUAGE BAR
# =========================================================

def render_language_bar():
    c1, c2, c3, c4, c5, c6 = st.columns([2.2, 0.35, 2.2, 2.4, 1.4, 0.6], vertical_alignment="center")
    with c1:
        st.selectbox("Input language", language_names, key="source_language", label_visibility="collapsed")
    with c2:
        st.button("⇄", key="swap_languages", on_click=swap_languages, help="Swap languages")
    with c3:
        target_options = [l for l in language_names if l != st.session_state.source_language]
        if st.session_state.target_language not in target_options:
            st.session_state.target_language = "English" if "English" in target_options else target_options[0]
        st.selectbox("Output language", target_options, key="target_language", label_visibility="collapsed")
    with c4:
        st.markdown("<div class='top-badge badge-red'>Emergency Medical Translation</div>", unsafe_allow_html=True)
    with c5:
        recorded = st.session_state.get("patient_audio") is not None
        badge = ("badge-green", "Audio Recorded") if recorded else ("badge-yellow", "Mic Ready")
        st.markdown(f"<div class='top-badge {badge[0]}'>{badge[1]}</div>", unsafe_allow_html=True)
    with c6:
        st.markdown("<div class='profile-badge'>DR</div>", unsafe_allow_html=True)


render_language_bar()
source_language = st.session_state.source_language
target_language = st.session_state.target_language
st.write("")


# =========================================================
# 9. PAGES
# =========================================================

def go_live():
    st.session_state.page = "Live Translation"


def render_dashboard():
    st.markdown("<div class='page-heading'>Dashboard</div>", unsafe_allow_html=True)

    hero_left, hero_right = st.columns([1.1, 1], gap="large")
    with hero_left:
        with st.container(key="card_hero"):
            logo = asset_uri("carebridge_logo.png")
            if logo:
                st.markdown(f"<img class='logo-img' src='{logo}' alt='{APP_NAME} logo'>", unsafe_allow_html=True)
            st.markdown(f"<div class='card-title'>WELCOME TO {APP_NAME.upper()}</div>"
                        "<div class='card-sub'>Bridging language gaps between patients and healthcare staff.</div>",
                        unsafe_allow_html=True)
            st.write("Record or type a patient message, translate it, check flagged terms and urgency alerts, "
                     "and keep every translation in your session history.")
            st.button("Start live translation", key="start_live", type="primary", on_click=go_live)
    with hero_right:
        st.markdown(photo_card("hero", "Clear words. Better care.",
                               "Helping patients and clinicians understand each other in their own language.",
                               height=440), unsafe_allow_html=True)

    st.write("")
    history = st.session_state.history
    flagged = sum(1 for h in history if h["flags"])
    urgent = sum(1 for h in history if h["urgency"].get("level") == "Possible emergency")
    pairs = {f"{h['source_language']} → {h['target_language']}" for h in history}
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Translations this session", len(history))
    m2.metric("Needing review", flagged)
    m3.metric("Urgency alerts", urgent)
    m4.metric("Language pairs used", len(pairs))

    st.write("")
    f1, f2, f3 = st.columns(3, gap="medium")
    with f1:
        st.markdown(photo_card("doctor", "Speak naturally", "Patients talk in their own language.", height=230),
                    unsafe_allow_html=True)
    with f2:
        st.markdown(photo_card("tablet", "Review with confidence", "Flagged terms and alerts for staff.", height=230),
                    unsafe_allow_html=True)
    with f3:
        st.markdown(photo_card("comfort", "Care that connects", "Built for calm, human conversations.", height=230),
                    unsafe_allow_html=True)

    st.write("")
    how_col, recent_col = st.columns([1.3, 1], gap="large")
    with how_col:
        with st.container(key="card_how"):
            st.markdown("<div class='card-title'>HOW IT WORKS</div><div class='card-sub'>Three steps from speech to understanding</div>"
                        "<div class='step'><div class='step-num'>1</div><div><b>Record or type</b>"
                        "<p>The patient speaks or types in their own language.</p></div></div>"
                        "<div class='step'><div class='step-num'>2</div><div><b>Translate and verify</b>"
                        "<p>AI translates and flags unclear terms, medicines and urgent words.</p></div></div>"
                        "<div class='step'><div class='step-num'>3</div><div><b>Confirm with a human</b>"
                        "<p>Staff review the result and the extracted clinical details.</p></div></div>",
                        unsafe_allow_html=True)
    with recent_col:
        with st.container(key="card_recent"):
            st.markdown("<div class='card-title'>RECENT TRANSLATIONS</div><div class='card-sub'>Click one in the sidebar to reopen it</div>",
                        unsafe_allow_html=True)
            if not history:
                st.caption("Nothing yet. Your translations will appear here.")
            for entry in history[:4]:
                snippet = entry["source_text"].replace("\n", " ")
                snippet = snippet[:60] + "…" if len(snippet) > 60 else snippet
                st.markdown(f"<div class='clinical-detail'><div><b>{esc(entry['source_language'])} → {esc(entry['target_language'])}</b>"
                            f"<p>{esc(snippet)}</p></div><span class='tag tag-yellow'>{esc(entry['time'][-5:])}</span></div>",
                            unsafe_allow_html=True)


def render_panel_patient():
    with st.container(key="panel_patient"):
        st.markdown(f"<div class='panel-title'>Patient Speech</div><div class='panel-lang'>{esc(source_language)}</div>",
                    unsafe_allow_html=True)
        st.markdown("<div class='wave-row'>" + wave_html([15, 28, 40, 22, 34, 18, 30, 42, 24, 35, 16, 25])
                    + "<span class='mic-symbol'>🎙</span></div>", unsafe_allow_html=True)
        audio_file = st.audio_input("Record patient message", sample_rate=16000,
                                    key="patient_audio", label_visibility="collapsed")
        if audio_file and st.button("Convert speech to text", key="transcribe_button", width="stretch"):
            with st.spinner("Recognising speech with Faster-Whisper..."):
                try:
                    transcription = speech_to_text(audio_file, languages[source_language])
                    # Safe: this runs before the source_text widget below is created.
                    st.session_state.source_text = transcription
                    reset_result()
                    st.success("Speech converted. Please check the transcription.")
                except Exception as error:
                    st.error(str(error))
        st.text_area("Patient message", height=150, key="source_text", label_visibility="collapsed",
                     placeholder="Type or transcribe the patient's message here...")


def render_panel_output():
    with st.container(key="panel_output"):
        st.markdown(f"<div class='panel-title'>Physician Output</div><div class='panel-lang'>{esc(target_language)}</div>",
                    unsafe_allow_html=True)
        st.markdown("<div class='wave-row'>" + wave_html([18, 32, 40, 24, 36, 16, 29, 42, 23, 34, 17, 26])
                    + "<span class='mic-symbol'>▶</span></div>", unsafe_allow_html=True)

        text = st.session_state.translated_text
        rtl = target_language in RTL_LANGUAGES
        out_style = "direction:rtl;text-align:right;" if rtl else ""
        if text:
            body = esc(text).replace("\n", "<br>")
            st.markdown(f"<div class='out-box' dir='{'rtl' if rtl else 'ltr'}' style='{out_style}'>{body}</div>",
                        unsafe_allow_html=True)
        else:
            st.markdown("<div class='out-box empty'>Your translation will appear here...</div>", unsafe_allow_html=True)

        if not text:
            state_cls, state = "st-wait", "Awaiting translation"
        elif st.session_state.translation_flags:
            state_cls, state = "st-review", "Review needed"
        else:
            state_cls, state = "st-ready", "Ready"
        st.markdown(f"<div class='status-row'><span>Clinical Verification:</span>"
                    f"<b class='{state_cls}'>{state}</b></div>", unsafe_allow_html=True)

        if text:
            if st.button("▶ Play translation", key="play_translation", type="primary"):
                try:
                    st.session_state.audio_output = text_to_speech(text, target_language)
                except Exception as error:
                    st.error("Audio generation failed: " + str(error))
            if st.session_state.audio_output:
                st.audio(st.session_state.audio_output, format="audio/mp3")


def handle_translate():
    text = st.session_state.source_text.strip()
    if not text:
        st.warning("Please enter or record a patient message first.")
        return
    if source_language == target_language:
        st.warning("Please choose two different languages.")
        return
    with st.spinner("AI is translating and extracting key clinical details..."):
        try:
            output = translate_with_ai(text, source_language, target_language)
        except Exception as error:
            st.error(str(error))
            return
    details = output.get("patient_details") or {}
    urgency = output.get("urgency") or {}
    level = urgency.get("level", "")
    st.session_state.translated_text = output["translation"]
    st.session_state.translation_flags = output.get("flags", [])
    st.session_state.review_message = output.get("review_message", "")
    st.session_state.patient_details = {
        k: str(details.get(k, "Not stated") or "Not stated") for k in DETAIL_KEYS
    }
    st.session_state.urgency = {
        "level": level if level in URGENCY_LEVELS else "",
        "reason": str(urgency.get("reason", "")),
    }
    st.session_state.audio_output = None
    st.session_state.review_checked = False
    st.session_state.translation_status = "Translation complete. Human review required."
    save_history(source_language, target_language)
    st.rerun()


def render_main_translation_card():
    with st.container(key="card_main"):
        head, badge = st.columns([4, 1], vertical_alignment="center")
        with head:
            st.markdown("<div class='section-title-row'><div class='heart-icon'>♥</div><div>"
                        "<h2>LIVE MEDICAL TRANSLATION</h2>"
                        "<p>Real-time patient-to-physician clinical audio translation.</p></div></div>",
                        unsafe_allow_html=True)
        with badge:
            st.markdown("<div class='top-badge badge-yellow'>Quick Mode</div>", unsafe_allow_html=True)
        st.write("")

        left, right = st.columns(2, gap="medium")
        with left:
            render_panel_patient()
        with right:
            render_panel_output()

        urg = st.session_state.urgency
        row_a, row_b = st.columns([1, 1.4], vertical_alignment="center")
        with row_a:
            st.markdown("<div class='status-row'><span>Detected Medical Urgency:&nbsp;</span>"
                        + urgency_badge(urg) + "</div>", unsafe_allow_html=True)
        with row_b:
            if urg.get("reason"):
                st.caption(urg["reason"])

        b1, b2 = st.columns([1, 2.5], vertical_alignment="center")
        with b1:
            translate_clicked = st.button("Translate Text", key="translate_button",
                                          type="primary", width="stretch")
        with b2:
            st.caption(st.session_state.translation_status)
        if translate_clicked:
            handle_translate()

        st.markdown("<p class='notice'>Demo only: AI translations may contain errors. Do not use this tool for "
                    "emergencies or clinical decisions. Have a qualified medical interpreter verify translations. "
                    "Do not enter identifiable patient information.</p>", unsafe_allow_html=True)


def render_phrasebook():
    with st.container(key="card_phrases"):
        st.markdown("<div class='card-title'>PATIENT-DOCTOR PHRASEBOOK</div>"
                    "<div class='card-sub'>Quick-tap clinical phrases</div>", unsafe_allow_html=True)
        phrases = [
            ("Describe Pain", "I am experiencing pain. Please help me describe it."),
            ("Medical History", "I would like to explain my medical history."),
            ("Allergies & Meds", "I have allergies and take medication."),
            ("Need Help", "I need help. Please call a doctor or nurse."),
        ]
        for i, (label, phrase) in enumerate(phrases):
            st.button(label, key=f"phrase_{i}", on_click=set_phrase, args=(phrase,), width="stretch")


def render_verification():
    with st.container(key="card_verify"):
        st.markdown("<div class='card-title'>AI TRANSLATION VERIFICATION</div>"
                    "<div class='card-sub'>Check flagged terms before relying on the translation</div>",
                    unsafe_allow_html=True)
        if not st.session_state.translated_text:
            st.caption("Translate a message to see verification results.")
            return
        flags = st.session_state.translation_flags
        if flags:
            st.warning(f"{len(flags)} possible issue(s) detected. Please clarify before relying on the translation.")
            for number, flag in enumerate(flags, start=1):
                if isinstance(flag, dict):
                    with st.expander(f"Issue {number}: {flag.get('phrase', 'Unspecified phrase')}"):
                        st.write("**Issue type:** " + str(flag.get("type", "Unspecified")))
                        st.write("**Explanation:** " + str(flag.get("explanation", "Further clarification required.")))
                        st.write("**Clarification needed:** " + str(flag.get("clarification", "Ask the speaker to clarify.")))
        else:
            st.success("No obvious ambiguity found. This does not confirm medical accuracy.")
        if st.session_state.review_message:
            st.info(st.session_state.review_message)
        st.checkbox("I reviewed the original and translated message and checked any flagged issues.",
                    key="review_checked")


def render_glossary_tab():
    details = st.session_state.patient_details
    rows = detail_rows(details)
    col_a, col_b = st.columns([1.25, 1], gap="large")
    with col_a:
        with st.container(key="card_glossary"):
            st.markdown("<div class='card-title'>MEDICAL GLOSSARY &amp; DOSAGE</div>"
                        "<div class='card-sub'>Key clinical details extracted from patient speech</div>",
                        unsafe_allow_html=True)
            for label, value, tag, color in rows:
                st.markdown(f"<div class='clinical-detail'><div><b>{label}</b><p>{esc(value)}</p></div>"
                            f"<span class='tag tag-{color}'>{tag}</span></div>", unsafe_allow_html=True)
    with col_b:
        with st.container(key="card_summary"):
            st.markdown("<div class='card-title'>CURRENT MESSAGE</div>"
                        "<div class='card-sub'>Original and translation</div>", unsafe_allow_html=True)
            st.markdown(f"**Original ({esc(source_language)})**")
            st.write(st.session_state.source_text or "—")
            st.markdown(f"**Translation ({esc(target_language)})**")
            st.write(st.session_state.translated_text or "—")
            st.markdown("**Urgency alert**")
            st.markdown(urgency_badge(st.session_state.urgency), unsafe_allow_html=True)
            flags = [f.get("phrase", "") for f in st.session_state.translation_flags if isinstance(f, dict)]
            if flags:
                st.markdown("**Flagged terms**")
                st.write(", ".join(flags))

    st.write("")
    with st.container(key="card_stored"):
        st.markdown("<div class='card-title'>STORED DETAILS (THIS SESSION)</div>"
                    "<div class='card-sub'>Details from every translation, newest first</div>", unsafe_allow_html=True)
        if not st.session_state.history:
            st.caption("Nothing stored yet. Details are saved here after each translation.")
        else:
            table = [{
                "Time": h["time"],
                "Languages": f"{h['source_language']} → {h['target_language']}",
                "Symptoms": h["details"]["symptom"],
                "Location": h["details"]["location"],
                "Duration": h["details"]["duration"],
                "Medication": h["details"]["medication"],
                "Allergy": h["details"]["allergy"],
                "Dosage": h["details"]["dosage"],
            } for h in st.session_state.history]
            st.dataframe(table, width="stretch", hide_index=True)


def render_live():
    tab_live, tab_glossary = st.tabs(["🎙  Live Translation", "💊  Glossary & Dosage"])
    with tab_live:
        main_col, side_col = st.columns([2.3, 1], gap="large")
        with main_col:
            render_main_translation_card()
        with side_col:
            render_phrasebook()
            st.write("")
            render_verification()
            st.write("")
            st.markdown(photo_card("waiting", "Every patient deserves to be understood",
                                   "Clear communication is the first step of good care.", height=250),
                        unsafe_allow_html=True)
    with tab_glossary:
        render_glossary_tab()


def load_dict_term(key):
    set_phrase(st.session_state.get(key, ""))
    st.session_state.page = "Live Translation"


def render_dictionary():
    st.markdown("<div class='page-heading'>Medical Terms Dictionary</div>", unsafe_allow_html=True)
    st.markdown(photo_card("scrubs", f"{source_language} → {target_language}",
                           "Diseases, symptoms, body parts, medicines and emergency phrases. "
                           "Change the languages in the top bar and the dictionary changes with them.",
                           height=170), unsafe_allow_html=True)
    st.write("")

    terms = load_medical_terms()
    categories = ["All"] + list(dict.fromkeys(t["category"] for t in terms))
    c1, c2 = st.columns([2.2, 1], vertical_alignment="center")
    with c1:
        picked = st.segmented_control("Category", categories, default="All", key="dict_cat",
                                      label_visibility="collapsed")
    with c2:
        query = st.text_input("Search", placeholder="Search a term in any language…",
                              key="dict_search", label_visibility="collapsed").strip().lower()
    picked = picked or "All"

    shown = []
    for t in terms:
        if picked != "All" and t["category"] != picked:
            continue
        if query and not any(query in text.lower() for text in t["terms"].values()):
            continue
        shown.append(t)

    st.markdown(f"<div class='term-count'>{len(shown)} of {len(terms)} terms</div>", unsafe_allow_html=True)
    if not shown:
        st.caption("No matching terms. Try the AI lookup below.")
    else:
        src_rtl = source_language in RTL_LANGUAGES
        tgt_rtl = target_language in RTL_LANGUAGES
        show_english = "English" not in (source_language, target_language)
        head = (f"<div class='term-head'><div>{esc(source_language).upper()}</div><div></div>"
                f"<div>{esc(target_language).upper()}</div></div>")
        rows_html = []
        for t in shown:
            src = t["terms"][source_language]
            tgt = t["terms"][target_language]
            english = f"<small>English: {esc(t['terms']['English'])}</small>" if show_english else ""
            src_style = "direction:rtl;text-align:right;" if src_rtl else ""
            tgt_style = "direction:rtl;text-align:right;" if tgt_rtl else ""
            rows_html.append(
                f"<div class='term-row'><div class='term-cell' style='{src_style}'>{esc(src)}{english}</div>"
                f"<div class='term-arrow'>→</div><div class='term-cell' style='{tgt_style}'>{esc(tgt)}</div></div>")
        st.markdown(head + "".join(rows_html), unsafe_allow_html=True)

        st.write("")
        pick_col, btn_col = st.columns([3, 1], vertical_alignment="bottom")
        with pick_col:
            options = [t["terms"][source_language] for t in shown]
            st.selectbox("Send a term or phrase to Live Translation", options, key="dict_pick")
        with btn_col:
            st.button("Use in translator", key="dict_use", type="primary", width="stretch",
                      on_click=load_dict_term, args=("dict_pick",))

    st.write("")
    with st.container(key="card_lookup"):
        st.markdown("<div class='card-title'>CAN'T FIND A TERM?</div>"
                    "<div class='card-sub'>Ask the AI for a translation. Always confirm unfamiliar terms with a qualified interpreter.</div>",
                    unsafe_allow_html=True)
        l1, l2 = st.columns([3, 1], vertical_alignment="bottom")
        with l1:
            lookup_term = st.text_input(f"Term in {source_language}", key="dict_lookup",
                                        placeholder=f"Type a term in {source_language}…")
        with l2:
            lookup_clicked = st.button("Look up with AI", key="dict_ai_btn", width="stretch")
        if lookup_clicked:
            if not lookup_term.strip():
                st.warning("Please type a term first.")
            elif source_language == target_language:
                st.warning("Please choose two different languages.")
            else:
                with st.spinner("Looking up…"):
                    try:
                        st.session_state.dict_ai_result = lookup_term_with_ai(
                            lookup_term.strip(), source_language, target_language)
                        st.session_state.dict_ai_pair = (source_language, target_language)
                    except Exception as error:
                        st.session_state.dict_ai_result = None
                        st.error(str(error))
        result = st.session_state.get("dict_ai_result")
        if result:
            pair = st.session_state.get("dict_ai_pair", (source_language, target_language))
            style = "direction:rtl;text-align:right;" if pair[1] in RTL_LANGUAGES else ""
            st.markdown(f"<div class='term-row'><div class='term-cell'>{esc(result.get('term_in_source', ''))}</div>"
                        f"<div class='term-arrow'>→</div><div class='term-cell' style='{style}'>"
                        f"{esc(result.get('term_in_target', ''))}"
                        f"<small>{esc(result.get('plain_explanation', ''))}</small></div></div>",
                        unsafe_allow_html=True)
            if result.get("uncertain"):
                st.warning("The AI is not sure about this term. Please verify it with a qualified interpreter.")
            else:
                st.caption("AI-generated. Verify before relying on it.")
    st.caption("Reference list only. Wording can vary by region and dialect, so have a qualified medical "
               "interpreter review the terms before clinical use.")


def render_records():
    st.markdown("<div class='page-heading'>Patient Records</div>", unsafe_allow_html=True)
    st.info("Records live only in this browser session and are lost when you close or refresh the app. "
            "Avoid entering identifiable patient information.")
    history = st.session_state.history
    if not history:
        st.markdown(photo_card("comfort", "No records yet",
                               "Translations you make will be saved here for this session.", height=260),
                    unsafe_allow_html=True)
        return
    st.download_button("Download records (JSON)", data=json.dumps(history, indent=2, ensure_ascii=False),
                       file_name="CareBridge_records.json", mime="application/json")
    st.write("")
    for entry in history:
        title = f"{entry['time']} · {entry['source_language']} → {entry['target_language']} · " \
                f"{entry['source_text'][:50]}"
        with st.expander(title):
            st.markdown("**Original**")
            st.write(entry["source_text"])
            st.markdown("**Translation**")
            st.write(entry["translated_text"])
            st.markdown(urgency_badge(entry["urgency"]), unsafe_allow_html=True)
            for label, value, _tag, _color in detail_rows(entry["details"]):
                st.write(f"**{label}:** {value}")
            st.button("Open in Live Translation", key=f"open_{entry['id']}",
                      on_click=load_history, args=(entry["id"],))


def render_prescriptions():
    st.markdown("<div class='page-heading'>Prescription & Notes</div>", unsafe_allow_html=True)
    st.info("Medication names and dosage information mentioned by the patient are extracted below when available. "
            "They are not recommendations or prescriptions.")
    st.markdown(photo_card("tablet", "Medicines and allergies, clearly recorded",
                           "Only what the patient said. Never a prescription.", height=170), unsafe_allow_html=True)
    st.write("")
    with st.container(key="card_meds"):
        st.markdown("<div class='card-title'>MEDICATIONS, ALLERGIES &amp; DOSAGE MENTIONED</div>", unsafe_allow_html=True)
        rows = [{"Time": h["time"], "Medication": h["details"]["medication"],
                 "Allergy": h["details"]["allergy"], "Dosage": h["details"]["dosage"]}
                for h in st.session_state.history]
        if rows:
            st.dataframe(rows, width="stretch", hide_index=True)
        else:
            st.caption("Nothing recorded yet.")
    st.write("")
    with st.container(key="card_notes"):
        st.markdown("<div class='card-title'>CLINICIAN NOTES</div><div class='card-sub'>Session only. Not saved to a record.</div>",
                    unsafe_allow_html=True)
        st.text_area("Notes", key="clinician_notes", height=160, label_visibility="collapsed",
                     placeholder="Type notes here...")


def load_sos_phrase():
    set_phrase("I need help. Please call a doctor or nurse.")
    st.session_state.page = "Live Translation"


def render_sos():
    st.markdown("<div class='page-heading'>Emergency SOS</div>", unsafe_allow_html=True)
    st.error("This prototype does not contact emergency services or provide emergency medical assessment. "
             "In a real emergency, contact local emergency services and a qualified medical interpreter.")
    st.markdown(photo_card("waiting", "In an emergency, call local emergency services first",
                           "Use the phrase below to help a patient ask for help.", height=210),
                unsafe_allow_html=True)
    st.write("")
    st.button("Load: “I need help. Please call a doctor or nurse.”", key="sos_phrase", type="primary",
              on_click=load_sos_phrase)


def render_print():
    st.markdown("<div class='page-heading'>Print Summary</div>", unsafe_allow_html=True)
    st.caption("Create a print-friendly summary of the current translation. Check all details before printing.")
    rows = detail_rows(st.session_state.patient_details)
    items = "".join(f"<p><b>{esc(l)}:</b> {esc(v)}</p>" for l, v, _t, _c in rows)
    summary_html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>{APP_NAME} Patient Communication Summary</title>
<style>body{{font-family:Arial,sans-serif;color:#172033;margin:35px}}
h1{{color:#D9273D}}.box{{border:1px solid #ddd;border-radius:12px;padding:18px;margin:15px 0}}
p{{line-height:1.6}}.warning{{color:#9b1c1c;background:#fff0f0;padding:12px}}</style></head><body>
<h1>{APP_NAME} | Patient Communication Summary</h1>
<p>Generated from an educational translation demo. Not a medical record.</p>
<div class='box'><h2>Original Patient Message ({esc(source_language)})</h2><p>{esc(st.session_state.source_text)}</p></div>
<div class='box'><h2>Translation ({esc(target_language)})</h2><p>{esc(st.session_state.translated_text or 'Not translated yet')}</p></div>
<div class='box'><h2>Key Details</h2>{items}</div>
<div class='box'><h2>Verification</h2><p>{esc(st.session_state.review_message or 'No AI review summary available.')}</p>
<p>Potential flags: {len(st.session_state.translation_flags)}</p></div>
<p class='warning'><b>Important:</b> AI translation and extracted details may be inaccurate or incomplete. Qualified human review is required. Not for emergency use, diagnosis, prescribing, or clinical decisions. Do not include identifiable patient information.</p>
<script>window.onload=function(){{window.print();}}</script></body></html>"""
    st.download_button("Download / Print Summary", data=summary_html,
                       file_name=f"{APP_NAME}_Translation_Summary.html", mime="text/html",
                       width="stretch")
    st.info("Download the HTML summary, open it in a browser, and use the browser's Print command to print or save as PDF.")


def render_settings():
    st.markdown("<div class='page-heading'>Settings</div>", unsafe_allow_html=True)
    with st.container(key="card_settings"):
        st.markdown("<div class='card-title'>CONFIGURATION STATUS</div>", unsafe_allow_html=True)
        _key = clean_api_key(get_setting("OPENROUTER_API_KEY"))
        st.write("OpenRouter API key: " + ("❌ missing" if not _key else
                 "✅ configured" if _key.startswith("sk-or-") else "⚠️ found, but it doesn't start with sk-or-v1-"))
        st.write("OpenRouter model: " + (f"`{get_setting('OPENROUTER_MODEL')}`" if get_setting("OPENROUTER_MODEL") else "❌ missing"))
        st.write("Speech recognition: faster-whisper `base` model (runs locally)")
        st.write("Logo: " + ("✅ found in `assets/`" if asset_uri("carebridge_logo.png") else "❌ missing (`assets/carebridge_logo.png`)"))
        st.write("Custom photos: " + (", ".join(sorted(f for f in os.listdir(os.path.join(ASSET_DIR, "photos")))) or "none (using Pexels photos)")
                 if os.path.isdir(os.path.join(ASSET_DIR, "photos")) else "Custom photos: none (using Pexels photos)")
        st.caption("Choose the input and output languages from the language bar. "
                   "Add your keys in .streamlit/secrets.toml or as environment variables.")


# =========================================================
# 10. ROUTER
# =========================================================

ROUTES = {
    "Dashboard": render_dashboard,
    "Live Translation": render_live,
    "Medical Terms Dictionary": render_dictionary,
    "Patient Records": render_records,
    "Prescription & Notes": render_prescriptions,
    "Emergency SOS": render_sos,
    "Print Summary": render_print,
    "Settings": render_settings,
}
ROUTES[page]()

st.markdown(f"<div class='notice'>{APP_NAME} is an educational prototype. AI translation and speech recognition "
            "may contain errors. Have important medical communication verified by a qualified interpreter or "
            "healthcare professional. Do not use for emergencies or clinical decisions, and do not enter "
            "identifiable patient information. Photos from Pexels.</div>", unsafe_allow_html=True)
