import html
import streamlit as st


def render_html(markup: str) -> None:
    """מנקה רווחים מתחילת שורות כדי שסטרימליט לא יפרש HTML כבלוק קוד."""
    cleaned = "\n".join(line.lstrip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def esc(text: object) -> str:
    return html.escape(str(text)) if text is not None else ""


def inject_styles() -> None:
    render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@300;400;500;700;800;900&display=swap');

:root {
    --bg-deep: #060914;
    --glass-bg: rgba(255, 255, 255, 0.065);
    --glass-bg-strong: rgba(255, 255, 255, 0.105);
    --glass-border: rgba(255, 255, 255, 0.16);
    --glass-highlight: rgba(255, 255, 255, 0.22);
    --text-main: #f8fafc;
    --text-muted: #cbd5e1;
    --accent-primary: #6366f1;
    --accent-secondary: #ec4899;
    --accent-cyan: #06b6d4;
    --accent-emerald: #10b981;
    --accent-amber: #f59e0b;
    --accent-rose: #f43f5e;
}

html, body, [class*="css"], .stApp {
    font-family: 'Heebo', sans-serif !important;
    direction: rtl !important;
    text-align: right !important;
    color: var(--text-main) !important;
}

.stApp {
    background:
        radial-gradient(circle at 15% 15%, rgba(99, 102, 241, 0.24) 0%, transparent 42%),
        radial-gradient(circle at 85% 20%, rgba(236, 72, 153, 0.18) 0%, transparent 40%),
        radial-gradient(circle at 50% 85%, rgba(6, 182, 212, 0.18) 0%, transparent 45%),
        linear-gradient(145deg, #050814 0%, #0d1326 50%, #150e2b 100%) !important;
    background-attachment: fixed !important;
}

/* הסתרת אלמנטים מיותרים של סטרימליט */
#MainMenu, footer, [data-testid="stToolbar"] {
    visibility: hidden !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1120px !important;
}

/* כרטיסיות זכוכית */
.glass-card {
    background: linear-gradient(135deg, rgba(255,255,255,0.09), rgba(255,255,255,0.035));
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid var(--glass-border);
    border-radius: 24px;
    padding: 24px 26px;
    margin-bottom: 18px;
    box-shadow:
        0 20px 50px rgba(0, 0, 0, 0.45),
        inset 0 1px 0 rgba(255, 255, 255, 0.18);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.glass-card-compact {
    background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.03));
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--glass-border);
    border-radius: 18px;
    padding: 14px 18px;
    margin-bottom: 12px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.14);
}

.hero-title {
    font-size: clamp(2rem, 4vw, 3.1rem);
    font-weight: 900;
    line-height: 1.15;
    background: linear-gradient(90deg, #ffffff 0%, #c7d2fe 45%, #67e8f9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 8px 0;
}

.hero-subtitle {
    color: var(--text-muted);
    font-size: 1.08rem;
    font-weight: 400;
    margin: 0;
}

/* קוד חדר בולט בלובי */
.room-code-box {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.25), rgba(6, 182, 212, 0.2));
    border: 1.5px solid rgba(129, 140, 248, 0.55);
    border-radius: 26px;
    padding: 22px 28px;
    text-align: center;
    box-shadow: 0 0 40px rgba(99, 102, 241, 0.25), inset 0 1px 0 rgba(255,255,255,0.25);
}

.room-code-digits {
    font-size: clamp(2.8rem, 6vw, 4.6rem);
    font-weight: 900;
    letter-spacing: 0.18em;
    color: #ffffff;
    text-shadow: 0 4px 24px rgba(103, 232, 249, 0.55);
    direction: ltr;
    display: inline-block;
}

/* תגיות שחקנים בלובי */
.players-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 12px;
}

.player-chip {
    background: linear-gradient(135deg, rgba(255,255,255,0.13), rgba(255,255,255,0.05));
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 999px;
    padding: 8px 18px;
    font-weight: 700;
    font-size: 1rem;
    color: #ffffff;
    box-shadow: 0 8px 20px rgba(0,0,0,0.28);
    animation: popIn 0.35s ease-out;
}

/* תגית סטטוס קטנה */
.badge-pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 700;
    background: rgba(99, 102, 241, 0.25);
    border: 1px solid rgba(129, 140, 248, 0.45);
    color: #e0e7ff;
    margin-left: 8px;
}

/* כרטיס שאלה מרכזי */
.question-banner {
    background: linear-gradient(135deg, rgba(255,255,255,0.11), rgba(255,255,255,0.04));
    backdrop-filter: blur(24px);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 26px;
    padding: 28px 26px;
    margin: 10px 0 20px 0;
    text-align: center;
    box-shadow: 0 24px 55px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.22);
}

.question-text-lg {
    font-size: clamp(1.35rem, 3vw, 2.2rem);
    font-weight: 800;
    line-height: 1.35;
    color: #ffffff;
    margin: 0;
}

/* כרטיסי תשובות במסך המנחה */
.host-option-card {
    border-radius: 20px;
    padding: 18px 20px;
    margin-bottom: 12px;
    border: 1px solid rgba(255,255,255,0.2);
    backdrop-filter: blur(18px);
    box-shadow: 0 14px 30px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.18);
    display: flex;
    align-items: center;
    gap: 14px;
    min-height: 78px;
}

.opt-theme-0 { background: linear-gradient(135deg, rgba(59, 130, 246, 0.28), rgba(37, 99, 235, 0.12)); border-color: rgba(96, 165, 250, 0.45); }
.opt-theme-1 { background: linear-gradient(135deg, rgba(236, 72, 153, 0.28), rgba(190, 24, 93, 0.12)); border-color: rgba(244, 114, 182, 0.45); }
.opt-theme-2 { background: linear-gradient(135deg, rgba(245, 158, 11, 0.28), rgba(180, 83, 9, 0.12)); border-color: rgba(251, 191, 36, 0.45); }
.opt-theme-3 { background: linear-gradient(135deg, rgba(6, 182, 212, 0.28), rgba(14, 116, 144, 0.12)); border-color: rgba(34, 211, 238, 0.45); }

.opt-letter {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: rgba(255,255,255,0.18);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 1.15rem;
    flex-shrink: 0;
}

.opt-body {
    font-size: 1.2rem;
    font-weight: 700;
    color: #ffffff;
}

/* פס טיימר */
.timer-wrapper {
    width: 100%;
    height: 14px;
    background: rgba(255,255,255,0.1);
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.14);
    margin: 8px 0 14px 0;
}

.timer-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.6s linear;
}

/* גרף התפלגות מענה */
.dist-row {
    margin-bottom: 14px;
}

.dist-label-line {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 700;
    margin-bottom: 6px;
    font-size: 0.98rem;
}

.dist-track {
    width: 100%;
    height: 28px;
    background: rgba(255,255,255,0.07);
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.12);
    overflow: hidden;
}

.dist-bar-correct {
    height: 100%;
    background: linear-gradient(90deg, #059669, #34d399);
    border-radius: 12px;
    box-shadow: 0 0 18px rgba(16, 185, 129, 0.5);
}

.dist-bar-normal {
    height: 100%;
    background: linear-gradient(90deg, rgba(148,163,184,0.35), rgba(148,163,184,0.55));
    border-radius: 12px;
}

/* רשימת 5 המהירים */
.fast-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 16px;
    padding: 10px 16px;
    margin-bottom: 10px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.25);
}

/* פודיום חגיגי */
.podium-container {
    display: flex;
    justify-content: center;
    align-items: flex-end;
    gap: 16px;
    margin: 24px auto;
    flex-wrap: wrap;
}

.podium-col {
    flex: 1;
    min-width: 210px;
    max-width: 300px;
    text-align: center;
    animation: riseUp 0.8s cubic-bezier(0.22, 1, 0.36, 1);
}

.podium-card {
    border-radius: 26px;
    padding: 24px 18px;
    backdrop-filter: blur(22px);
    box-shadow: 0 24px 55px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.3);
}

.podium-1 {
    background: linear-gradient(160deg, rgba(250, 204, 21, 0.32), rgba(217, 119, 6, 0.14));
    border: 2px solid rgba(250, 204, 21, 0.75);
    min-height: 270px;
    box-shadow: 0 0 50px rgba(250, 204, 21, 0.28), 0 24px 55px rgba(0,0,0,0.55);
}

.podium-2 {
    background: linear-gradient(160deg, rgba(226, 232, 240, 0.24), rgba(100, 116, 139, 0.14));
    border: 1.5px solid rgba(226, 232, 240, 0.6);
    min-height: 225px;
}

.podium-3 {
    background: linear-gradient(160deg, rgba(251, 146, 60, 0.26), rgba(154, 52, 18, 0.14));
    border: 1.5px solid rgba(251, 146, 60, 0.6);
    min-height: 195px;
}

.podium-medal {
    font-size: 3rem;
    margin-bottom: 6px;
}

.podium-name {
    font-size: 1.45rem;
    font-weight: 900;
    color: #ffffff;
    margin-bottom: 6px;
    word-break: break-word;
}

.podium-score {
    font-size: 1.15rem;
    font-weight: 700;
    color: #fde68a;
}

/* עיצוב כפתורי Streamlit כזכוכית */
div.stButton > button, div.stDownloadButton > button {
    border-radius: 16px !important;
    min-height: 54px !important;
    height: auto !important;
    padding: 12px 20px !important;
    font-weight: 700 !important;
    font-size: 1.05rem !important;
    white-space: normal !important;
    line-height: 1.4 !important;
    direction: rtl !important;
    transition: all 0.2s ease !important;
    backdrop-filter: blur(14px) !important;
}

div.stButton > button[kind="secondary"], div.stDownloadButton > button {
    background: linear-gradient(135deg, rgba(255,255,255,0.11), rgba(255,255,255,0.04)) !important;
    border: 1px solid rgba(255,255,255,0.22) !important;
    color: #ffffff !important;
    box-shadow: 0 10px 25px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.16) !important;
}

div.stButton > button[kind="secondary"]:hover, div.stDownloadButton > button:hover {
    background: linear-gradient(135deg, rgba(255,255,255,0.18), rgba(255,255,255,0.08)) !important;
    border-color: rgba(129, 140, 248, 0.7) !important;
    transform: translateY(-2px) !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #06b6d4 100%) !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    color: #ffffff !important;
    box-shadow: 0 12px 30px rgba(99, 102, 241, 0.45) !important;
}

div.stButton > button[kind="primary"]:hover {
    filter: brightness(1.1) !important;
    transform: translateY(-2px) !important;
}

/* עיצוב שדות קלט ב-RTL (בולט וברור גם בנייד) */
div[data-testid="stTextInput"] label p,
div[data-testid="stNumberInput"] label p,
div[data-testid="stTextArea"] label p {
    font-size: 1.05rem !important;
    font-weight: 800 !important;
    color: #f8fafc !important;
    margin-bottom: 4px !important;
}

div[data-testid="stTextInput"] [data-baseweb="input"],
div[data-testid="stTextInput"] [data-baseweb="base-input"] {
    background: rgba(30, 41, 59, 0.92) !important;
    border: 2px solid rgba(103, 232, 249, 0.55) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.14) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

div[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
div[data-testid="stTextInput"] [data-baseweb="base-input"]:focus-within {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.35), 0 10px 28px rgba(6, 182, 212, 0.25) !important;
}

div[data-testid="stTextInput"] input {
    background: transparent !important;
    border: none !important;
    color: #ffffff !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    min-height: 52px !important;
    padding: 12px 16px !important;
    direction: rtl !important;
    text-align: right !important;
}

div[data-testid="stTextInput"] input::placeholder {
    color: rgba(203, 213, 225, 0.72) !important;
    font-weight: 500 !important;
}

div[data-testid="stNumberInput"] input,
div[data-testid="stTextArea"] textarea {
    background: rgba(15, 23, 42, 0.78) !important;
    border: 1.5px solid rgba(255, 255, 255, 0.28) !important;
    border-radius: 14px !important;
    color: #ffffff !important;
    direction: rtl !important;
    text-align: right !important;
}

/* כרטיס כניסה בולט לשחקן */
.join-hero-card {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.28), rgba(6, 182, 212, 0.2));
    border: 2px solid rgba(103, 232, 249, 0.6);
    border-radius: 22px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 14px 36px rgba(6, 182, 212, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.25);
}

/* באנר סוג שאלה בולט (מנחה + נייד) */
.q-type-banner {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 12px 18px;
    border-radius: 16px;
    font-size: 1.1rem;
    font-weight: 900;
    margin: 10px 0 8px 0;
    text-align: center;
    letter-spacing: 0.01em;
}

.q-type-single {
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.3), rgba(37, 99, 235, 0.16));
    border: 1.5px solid rgba(96, 165, 250, 0.7);
    color: #dbeafe;
}

.q-type-tf {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.3), rgba(5, 150, 105, 0.16));
    border: 1.5px solid rgba(52, 211, 153, 0.7);
    color: #d1fae5;
}

.q-type-multi {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.38), rgba(217, 119, 6, 0.22));
    border: 2px solid rgba(251, 191, 36, 0.9);
    color: #fef3c7;
    box-shadow: 0 0 24px rgba(245, 158, 11, 0.3);
}

/* כרטיסי תיבות סימון בבחירה מרובה (נוח במיוחד בנייד) */
div[data-testid="stCheckbox"] {
    background: rgba(255, 255, 255, 0.07);
    border: 1.5px solid rgba(255, 255, 255, 0.2);
    border-radius: 16px;
    padding: 12px 16px;
    margin-bottom: 8px;
    transition: all 0.18s ease;
}

div[data-testid="stCheckbox"]:has(input:checked) {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.28), rgba(217, 119, 6, 0.14));
    border-color: rgba(251, 191, 36, 0.85);
    box-shadow: 0 0 18px rgba(245, 158, 11, 0.22);
}

div[data-testid="stCheckbox"] label p {
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: #ffffff !important;
}

/* התאמות מובייל למסך כניסה ושאלות */
@media (max-width: 768px) {
    .block-container {
        padding-top: 0.75rem !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
    }
    .glass-card {
        padding: 16px 16px !important;
        margin-bottom: 12px !important;
        border-radius: 20px !important;
    }
    .hero-title {
        font-size: 1.55rem !important;
    }
    .hero-subtitle {
        font-size: 0.95rem !important;
    }
    .q-type-banner {
        font-size: 1rem !important;
        padding: 10px 14px !important;
    }
}

div[data-testid="stSelectbox"] > div > div {
    background: rgba(15, 23, 42, 0.65) !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    border-radius: 14px !important;
    color: #ffffff !important;
}

div[data-testid="stExpander"] {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 18px !important;
}

/* כרטיס משוב לשחקן */
.feedback-correct {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.28), rgba(5, 150, 105, 0.12));
    border: 1.5px solid rgba(52, 211, 153, 0.65);
    border-radius: 24px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 18px 45px rgba(16, 185, 129, 0.25);
}

.feedback-wrong {
    background: linear-gradient(135deg, rgba(244, 63, 94, 0.26), rgba(190, 18, 60, 0.12));
    border: 1.5px solid rgba(251, 113, 133, 0.6);
    border-radius: 24px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 18px 45px rgba(244, 63, 94, 0.2);
}

@keyframes popIn {
    0% { opacity: 0; transform: scale(0.85); }
    100% { opacity: 1; transform: scale(1); }
}

@keyframes riseUp {
    0% { opacity: 0; transform: translateY(36px) scale(0.95); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}
</style>
""")
