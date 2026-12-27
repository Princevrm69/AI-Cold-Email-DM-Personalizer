import os
import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import streamlit as st
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv
from samples import SAMPLES

# Load API key once from .env file (never exposed to users)
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "")
FIXED_MODEL = "gemini-3.5-flash-lite"

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="AI Cold-Email & DM Personalizer",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- Vibrant Full-Width Glassmorphism CSS ----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Vibrant Aurora Mesh Background */
    .stApp {
        background-color: #06060c;
        background-image:
            radial-gradient(at 10% 8%, rgba(168, 85, 247, 0.30) 0px, transparent 48%),
            radial-gradient(at 90% 10%, rgba(14, 165, 233, 0.28) 0px, transparent 46%),
            radial-gradient(at 50% 48%, rgba(236, 72, 153, 0.16) 0px, transparent 52%),
            radial-gradient(at 85% 88%, rgba(16, 185, 129, 0.20) 0px, transparent 45%),
            radial-gradient(at 15% 85%, rgba(245, 158, 11, 0.14) 0px, transparent 45%);
        background-attachment: fixed;
        color: #f4f4f5;
    }

    /* Wide Expanded Desktop Container */
    .block-container {
        max-width: 1550px !important;
        width: 95% !important;
        padding-top: 2rem !important;
        padding-left: 2.2rem !important;
        padding-right: 2.2rem !important;
        padding-bottom: 3.5rem !important;
    }

    /* Hide default Streamlit chrome */
    #MainMenu, footer, header, [data-testid="stToolbar"] {
        visibility: hidden;
        height: 0;
    }

    /* Colorful Hero Glass Card */
    .glass-hero {
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.16) 0%, rgba(236, 72, 153, 0.10) 50%, rgba(14, 165, 233, 0.14) 100%);
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
        border: 1px solid rgba(255, 255, 255, 0.18);
        box-shadow:
            0 24px 60px rgba(0, 0, 0, 0.5),
            inset 0 1px 0 rgba(255, 255, 255, 0.25);
        border-radius: 24px;
        padding: 2.4rem 2.6rem;
        margin-bottom: 2rem;
        text-align: center;
    }

    .hero-pill {
        display: inline-block;
        padding: 0.32rem 1rem;
        border-radius: 999px;
        background: linear-gradient(90deg, rgba(236, 72, 153, 0.22), rgba(139, 92, 246, 0.22));
        border: 1px solid rgba(244, 114, 182, 0.45);
        color: #fbcfe8;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        margin-bottom: 0.9rem;
    }

    /* Big Main Heading */
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 3.1rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        background: linear-gradient(90deg, #ffffff 0%, #c4b5fd 38%, #f472b6 70%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 0.6rem 0;
        line-height: 1.12;
    }

    .hero-sub {
        color: #d4d4d8;
        font-size: 1.02rem;
        font-weight: 400;
        max-width: 780px;
        margin: 0 auto;
        line-height: 1.55;
    }

    /* Big Section Headings */
    .glass-section-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #f8fafc, #a5b4fc, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 1.2rem 0 0.9rem 0;
        display: flex;
        align-items: center;
        gap: 0.65rem;
    }
    .step-dot {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 32px;
        height: 32px;
        border-radius: 10px;
        background: linear-gradient(135deg, #8b5cf6, #ec4899);
        color: #ffffff;
        -webkit-text-fill-color: #ffffff;
        font-size: 0.95rem;
        font-weight: 700;
        box-shadow: 0 4px 14px rgba(236, 72, 153, 0.4);
    }

    /* Clean Smaller Labels */
    label, .stTextArea label, .stTextInput label, .stSelectbox label {
        color: #cbd5e1 !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.01em !important;
    }

    /* Frosted Glass Inputs & Textareas */
    .stTextArea textarea,
    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(15, 23, 42, 0.55) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(167, 139, 250, 0.25) !important;
        border-radius: 13px !important;
        color: #f8fafc !important;
        font-size: 0.98rem !important;
        line-height: 1.55 !important;
        transition: all 0.2s ease !important;
    }
    .stTextArea textarea:focus,
    .stTextInput input:focus {
        background: rgba(15, 23, 42, 0.78) !important;
        border-color: #f472b6 !important;
        box-shadow: 0 0 0 3px rgba(236, 72, 153, 0.22) !important;
    }

    /* Secondary Button (Fetch Bio) */
    div.stButton > button:not([kind="primary"]) {
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.2), rgba(139, 92, 246, 0.2)) !important;
        color: #e0f2fe !important;
        border: 1px solid rgba(56, 189, 248, 0.45) !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1rem !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button:not([kind="primary"]):hover {
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.35), rgba(139, 92, 246, 0.35)) !important;
        transform: translateY(-1px) !important;
    }

    /* Vibrant Primary Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #8b5cf6 0%, #ec4899 50%, #0ea5e9 100%) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.28) !important;
        border-radius: 14px !important;
        padding: 0.85rem 1.8rem !important;
        font-weight: 700 !important;
        font-size: 1.08rem !important;
        letter-spacing: 0.02em !important;
        box-shadow:
            0 12px 35px rgba(236, 72, 153, 0.38),
            inset 0 1px 0 rgba(255, 255, 255, 0.35) !important;
        transition: all 0.25s ease !important;
        margin-top: 0.8rem !important;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow:
            0 16px 42px rgba(139, 92, 246, 0.52),
            inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
        filter: brightness(1.08) !important;
    }

    /* Colorful Frosted Glass Cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.065) 0%, rgba(255, 255, 255, 0.022) 100%) !important;
        backdrop-filter: blur(20px) !important;
        -webkit-backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(255, 255, 255, 0.13) !important;
        box-shadow:
            0 14px 38px rgba(0, 0, 0, 0.38),
            inset 0 1px 0 rgba(255, 255, 255, 0.16) !important;
        border-radius: 18px !important;
        padding: 1.25rem 1.45rem !important;
        margin-bottom: 1.1rem !important;
    }

    /* Hook Status Callout */
    .hook-glass {
        background: linear-gradient(90deg, rgba(139, 92, 246, 0.18), rgba(236, 72, 153, 0.12), rgba(14, 165, 233, 0.14));
        border: 1px solid rgba(196, 181, 253, 0.38);
        border-radius: 14px;
        padding: 1rem 1.3rem;
        color: #f4f4f5;
        font-size: 0.98rem;
        margin-bottom: 0.85rem;
        backdrop-filter: blur(14px);
    }
    .hook-glass strong {
        color: #f9a8d4;
    }

    /* Colorful Pills / Badges */
    .pill-green {
        display: inline-block;
        background: rgba(16, 185, 129, 0.18);
        color: #6ee7b7;
        border: 1px solid rgba(52, 211, 153, 0.45);
        padding: 0.28rem 0.8rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .pill-red {
        display: inline-block;
        background: rgba(244, 63, 94, 0.18);
        color: #fda4af;
        border: 1px solid rgba(251, 113, 133, 0.48);
        padding: 0.28rem 0.8rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .pill-violet {
        display: inline-block;
        background: linear-gradient(90deg, rgba(139, 92, 246, 0.25), rgba(236, 72, 153, 0.22));
        color: #f5d0fe;
        border: 1px solid rgba(216, 180, 254, 0.45);
        padding: 0.26rem 0.78rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* Card title */
    .card-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 0.65rem;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.18rem;
        font-weight: 700;
        color: #ffffff;
    }

    /* Colorful Progress bar */
    .stProgress > div > div {
        background: rgba(255, 255, 255, 0.1) !important;
        border-radius: 999px !important;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #8b5cf6, #ec4899, #38bdf8) !important;
        border-radius: 999px !important;
    }

    /* Glowing Divider */
    hr {
        border: none !important;
        height: 2px !important;
        background: linear-gradient(90deg, transparent, rgba(139,92,246,0.5), rgba(236,72,153,0.5), rgba(14,165,233,0.5), transparent) !important;
        margin: 2.2rem 0 1.6rem 0 !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- Structured Output Schema ----------------
class OutreachPackage(BaseModel):
    hook_used: str = Field(
        description="The exact specific detail picked from the target's bio to personalize the message."
    )
    subject_1: str = Field(description="Short, natural subject line option 1 (max 7 words, no spam words).")
    subject_2: str = Field(description="Short, curiosity-driven subject line option 2 (max 7 words).")
    cold_email: str = Field(description="Concise cold email strictly under 100 words. Hook -> Value -> Low-friction CTA.")
    linkedin_dm: str = Field(description="LinkedIn connection note STRICTLY under 290 characters total (including spaces).")
    followup: str = Field(description="Short 3-day follow-up bump message (under 50 words).")

# ---------------- Cliche Scanner ----------------
CLICHE_PHRASES = [
    "hope this email finds you well",
    "hope this finds you well",
    "i am thrilled",
    "delighted to connect",
    "in today's fast-paced world",
    "pick your brain",
    "game-changer",
    "delve",
    "synergy",
    "i would love to connect",
    "touch base",
    "reaching out to inquire",
    "rockstar",
    "guru"
]

def check_cliches(text: str) -> list[str]:
    lower_text = text.lower()
    return [phrase for phrase in CLICHE_PHRASES if re.search(rf"\b{re.escape(phrase)}\b", lower_text)]

# ---------------- URL Profile Context Extractor ----------------
def extract_profile_context(url: str) -> tuple[str, str]:
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    try:
        resp = requests.get(url, headers=headers, timeout=8)
        soup = BeautifulSoup(resp.text, "html.parser")

        og_title = soup.find("meta", property="og:title")
        og_desc = soup.find("meta", property="og:description")
        meta_desc = soup.find("meta", attrs={"name": "description"})

        parts = []
        if og_title and og_title.get("content"):
            parts.append(f"Profile Title: {og_title['content'].strip()}")
        if og_desc and og_desc.get("content"):
            parts.append(f"About / Summary: {og_desc['content'].strip()}")
        elif meta_desc and meta_desc.get("content"):
            parts.append(f"Summary: {meta_desc['content'].strip()}")

        if "linkedin.com" not in url.lower():
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            body_text = " ".join(soup.get_text(separator=" ").split())
            if body_text:
                parts.append(body_text[:1500])

        extracted = "\n".join(parts).strip()

        if extracted and "sign in" not in extracted.lower():
            return extracted, "success"

        if "linkedin.com" in url.lower():
            slug = urlparse(url).path.strip("/").split("/")[-1]
            clean_name = slug.replace("-", " ").title()
            return (
                f"LinkedIn Profile URL: {url} (Name hint: {clean_name})",
                "linkedin_blocked"
            )
        return "", "failed"

    except Exception:
        if "linkedin.com" in url.lower():
            slug = urlparse(url).path.strip("/").split("/")[-1]
            clean_name = slug.replace("-", " ").title()
            return (
                f"LinkedIn Profile URL: {url} (Name hint: {clean_name})",
                "linkedin_blocked"
            )
        return "", "failed"

# ---------------- Vibrant Glass Hero Header ----------------
st.markdown("""
<div class="glass-hero">
    <div class="hero-pill">✦ Context-Aware Outreach Suite</div>
    <div class="hero-title">AI Cold-Email & DM Personalizer</div>
    <p class="hero-sub">Craft sharp, human, non-spammy outreach from any public bio or URL — two A/B subjects, a concise email, a 300-char LinkedIn note, and a 3-day follow-up.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- Section 1: Input (Full Width, Top) ----------------
st.markdown('<div class="glass-section-title"><span class="step-dot">1</span> Your Context & Target</div>', unsafe_allow_html=True)

selected_sample = st.selectbox("Quick test with a sample profile", list(SAMPLES.keys()))
sample_data = SAMPLES[selected_sample]

if st.session_state.get("last_sample") != selected_sample:
    st.session_state["last_sample"] = selected_sample
    st.session_state.pop("fetched_target_bio", None)

with st.container(border=True):
    my_bio = st.text_area(
        "Your Intro / Background",
        value=sample_data["my_bio"],
        height=120,
        placeholder="e.g., 2nd-year student studying AI & Cybersecurity. Built X project..."
    )

    url_col1, url_col2 = st.columns([5, 1])
    with url_col1:
        profile_url = st.text_input(
            "Target Profile URL (Optional — GitHub, Faculty page, Website, LinkedIn)",
            placeholder="https://github.com/username or faculty page"
        )
    with url_col2:
        st.write("")
        st.write("")
        fetch_btn = st.button("Fetch Bio", use_container_width=True)

    if fetch_btn and profile_url.strip():
        with st.spinner("Fetching public profile info..."):
            fetched_text, status = extract_profile_context(profile_url)
            if status == "success":
                st.session_state["fetched_target_bio"] = fetched_text
                st.success("Profile context fetched! Review or edit below.")
            elif status == "linkedin_blocked":
                st.warning(
                    "LinkedIn blocked direct scraping (login wall). "
                    "I've saved the profile link/name hint — paste their About/Bio text below for sharper personalization."
                )
                st.session_state["fetched_target_bio"] = fetched_text
            else:
                st.error("Couldn't fetch that URL automatically. Please paste the bio text manually below.")

    target_bio = st.text_area(
        "Target Person's Bio / Profile",
        value=st.session_state.get("fetched_target_bio", sample_data["target_bio"]),
        height=135,
        placeholder="Paste their LinkedIn About section, faculty page bio, or startup description..."
    )

    c1, c2 = st.columns(2)
    with c1:
        goal_options = [
            "Internship / Job",
            "Research / Project Collaboration",
            "Feedback / Mentorship",
            "Club Sponsorship / Event"
        ]
        default_goal_idx = goal_options.index(sample_data["goal"]) if sample_data["goal"] in goal_options else 0
        goal = st.selectbox("Outreach Goal", goal_options, index=default_goal_idx)

    with c2:
        tone_options = ["Crisp & Direct", "Friendly & Casual", "Formal"]
        default_tone_idx = tone_options.index(sample_data["tone"]) if sample_data["tone"] in tone_options else 0
        tone = st.selectbox("Tone", tone_options, index=default_tone_idx)

generate_btn = st.button("✦ Generate Outreach Suite", type="primary", use_container_width=True)

if generate_btn:
    if not API_KEY:
        st.error("Server API key is not configured. Please add GEMINI_API_KEY to your .env file.")
    elif not my_bio.strip() or not target_bio.strip():
        st.warning("Please fill in both **Your Intro** and **Target Person's Bio**.")
    else:
        prompt = f"""
You are an expert cold outreach writer helping a college student send human, non-spammy messages.

Sender's Background:
{my_bio}

Recipient's Bio / Profile:
{target_bio}

Goal: {goal}
Desired Tone: {tone}

Rules:
1. Pick ONE specific, real detail from the recipient's bio as the opening hook.
2. NEVER use robotic clichés like "I hope this email finds you well", "I would love to connect", "delve", "thrilled", "game-changer", or "pick your brain".
3. Keep the cold email strictly under 100 words. Clear hook -> brief relevant value -> low-friction CTA.
4. Keep the LinkedIn DM STRICTLY under 280 characters (including spaces). It must fit inside LinkedIn's 300-character note limit.
5. Keep the 3-day follow-up under 50 words, polite and easy to reply to.
"""
        try:
            with st.spinner("Crafting personalized outreach..."):
                client = genai.Client(api_key=API_KEY)
                response = client.models.generate_content(
                    model=FIXED_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=OutreachPackage,
                        temperature=0.7
                    ),
                )
                result = OutreachPackage.model_validate_json(response.text)
                st.session_state["outreach_result"] = result
        except Exception as e:
            st.error(f"Error generating outreach: {e}")

# ---------------- Section 2: Output (Full Width, Bottom) ----------------
st.divider()
st.markdown('<div class="glass-section-title"><span class="step-dot">2</span> Ready-to-Send Outreach</div>', unsafe_allow_html=True)

if "outreach_result" not in st.session_state:
    st.markdown("""
    <div class="hook-glass" style="text-align:center; color:#d4d4d8; padding: 2.2rem 1.5rem;">
        Fill in the details above (or pick a sample profile) and hit <strong style="color:#ffffff;">Generate Outreach Suite</strong> to see your personalized messages here.
    </div>
    """, unsafe_allow_html=True)
else:
    res: OutreachPackage = st.session_state["outreach_result"]

    # Hook Card
    st.markdown(f"""
    <div class="hook-glass">
        <strong>✦ Personalization Hook:</strong> {res.hook_used}
    </div>
    """, unsafe_allow_html=True)

    # Cliche Badge
    combined_text = f"{res.subject_1} {res.subject_2} {res.cold_email} {res.linkedin_dm} {res.followup}"
    found_cliches = check_cliches(combined_text)
    if not found_cliches:
        st.markdown('<span class="pill-green">✓ Human Tone Verified — Zero AI Clichés</span>', unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="pill-red">⚠ Cliché Detected: {", ".join(found_cliches)}</span>', unsafe_allow_html=True)

    st.write("")

    # Subject Lines
    with st.container(border=True):
        st.markdown('<div class="card-head"><span>Subject Lines</span><span class="pill-violet">A / B Options</span></div>', unsafe_allow_html=True)
        s1, s2 = st.columns(2)
        with s1:
            st.text_input("Option 1", value=res.subject_1, key="sub1")
        with s2:
            st.text_input("Option 2", value=res.subject_2, key="sub2")

    # Cold Email
    with st.container(border=True):
        word_count = len(res.cold_email.split())
        st.markdown(f'<div class="card-head"><span>Cold Email</span><span class="pill-violet">{word_count} words</span></div>', unsafe_allow_html=True)
        st.text_area("Cold Email Body", value=res.cold_email, height=220, label_visibility="collapsed", key="email_out")

    # LinkedIn DM
    with st.container(border=True):
        dm_len = len(res.linkedin_dm)
        pill_cls = "pill-green" if dm_len <= 300 else "pill-red"
        pill_txt = "Safe" if dm_len <= 300 else "Over Limit"
        st.markdown(f'<div class="card-head"><span>LinkedIn Connection DM</span><span class="{pill_cls}">{dm_len} / 300 chars • {pill_txt}</span></div>', unsafe_allow_html=True)
        st.progress(min(dm_len / 300, 1.0))
        st.text_area("LinkedIn DM Body", value=res.linkedin_dm, height=130, label_visibility="collapsed", key="dm_out")

    # 3-Day Follow-up
    with st.container(border=True):
        st.markdown('<div class="card-head"><span>3-Day Follow-Up</span><span class="pill-violet">Gentle Bump</span></div>', unsafe_allow_html=True)
        st.text_area("Follow-Up Body", value=res.followup, height=120, label_visibility="collapsed", key="followup_out")