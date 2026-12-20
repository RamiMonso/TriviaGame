import hashlib
import html
import streamlit as st


def render_html(markup: str) -> None:
    """מנקה רווחים מתחילת שורות כדי שסטרימליט לא יפרש HTML כבלוק קוד."""
    cleaned = "\n".join(line.lstrip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def esc(text: object) -> str:
    return html.escape(str(text)) if text is not None else ""


AVATAR_GRADIENTS = [
    "linear-gradient(135deg, #6366f1, #22d3ee)",
    "linear-gradient(135deg, #ec4899, #f97316)",
    "linear-gradient(135deg, #10b981, #06b6d4)",
    "linear-gradient(135deg, #8b5cf6, #ec4899)",
    "linear-gradient(135deg, #f59e0b, #ef4444)",
    "linear-gradient(135deg, #3b82f6, #8b5cf6)",
    "linear-gradient(135deg, #14b8a6, #6366f1)",
]


def player_avatar_html(name: str, size: int = 34) -> str:
    """יוצר אווטאר עגול עם ראשי תיבות וגרדיאנט דטרמיניסטי לפי שם השחקן."""
    clean = (name or "?").strip()
    parts = clean.split()
    if len(parts) >= 2:
        initials = f"{parts[0][0]}{parts[1][0]}"
    else:
        initials = clean[:2] if len(clean) >= 2 else clean[:1] or "?"

    digest = int(hashlib.md5(clean.encode("utf-8")).hexdigest(), 16)
    grad = AVATAR_GRADIENTS[digest % len(AVATAR_GRADIENTS)]
    font_size = max(12, int(size * 0.42))

    return (
        f'<span class="player-avatar" style="width:{size}px; height:{size}px; '
        f'font-size:{font_size}px; background:{grad};">{esc(initials)}</span>'
    )


def inject_styles() -> None:
    render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@300;400;500;600;700;800;900&family=Rubik:wght@600;700;800;900&display=swap');

:root {
    --bg-void: #040712;
    --bg-deep: #090e1f;
    --surface-1: rgba(15, 23, 42, 0.56);
    --surface-2: rgba(255, 255, 255, 0.055);
    --surface-3: rgba(255, 255, 255, 0.095);
    --border-subtle: rgba(255, 255, 255, 0.11);
    --border-bright: rgba(255, 255, 255, 0.22);
    --rim-light: rgba(255, 255, 255, 0.24);
    --text-main: #f8fafc;
    --text-soft: #cbd5e1;
    --text-muted: #94a3b8;
    --accent-indigo: #6366f1;
    --accent-violet: #8b5cf6;
    --accent-cyan: #22d3ee;
    --accent-pink: #ec4899;
    --accent-emerald: #10b981;
    --accent-amber: #f59e0b;
    --accent-rose: #f43f5e;
    --radius-sm: 14px;
    --radius-md: 20px;
    --radius-lg: 28px;
}

/* =========================================
   בסיס, פונטים ורקע מרחבי רב-שכבתי
   ========================================= */
html, body, [class*="css"], .stApp {
    font-family: 'Heebo', -apple-system, BlinkMacSystemFont, sans-serif !important;
    direction: rtl !important;
    text-align: right !important;
    color: var(--text-main) !important;
    -webkit-font-smoothing: antialiased;
}

h1, h2, h3, .hero-title, .room-digit-tile, .hud-timer-num {
    font-family: 'Rubik', 'Heebo', sans-serif !important;
}

.stApp {
    background-color: var(--bg-void) !important;
    background-image:
        radial-gradient(ellipse 65% 45% at 12% 8%, rgba(99, 102, 241, 0.28) 0%, transparent 60%),
        radial-gradient(ellipse 55% 45% at 88% 12%, rgba(236, 72, 153, 0.20) 0%, transparent 58%),
        radial-gradient(ellipse 60% 50% at 50% 92%, rgba(34, 211, 238, 0.18) 0%, transparent 62%),
        radial-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px),
        linear-gradient(160deg, #030612 0%, #090f24 48%, #110c24 100%) !important;
    background-size: 100% 100%, 100% 100%, 100% 100%, 28px 28px, 100% 100% !important;
    background-attachment: fixed !important;
}

/* הסתרת כרום מיותר של Streamlit */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
    visibility: hidden !important;
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 0.5rem !important;
}

.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1140px !important;
}

/* =========================================
   שדרוג קונטיינרים ממוסגרים של Streamlit
   (מאחד טפסים, כותרות וכפתורים בתוך משטח זכוכית אחד)
   ========================================= */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(155deg, rgba(255, 255, 255, 0.075) 0%, rgba(15, 23, 42, 0.52) 100%) !important;
    backdrop-filter: blur(26px) saturate(145%) !important;
    -webkit-backdrop-filter: blur(26px) saturate(145%) !important;
    border: 1px solid var(--border-subtle) !important;
    border-top: 1px solid var(--rim-light) !important;
    border-radius: var(--radius-lg) !important;
    padding: 22px 24px !important;
    margin-bottom: 16px !important;
    box-shadow:
        0 24px 60px -12px rgba(0, 0, 0, 0.65),
        0 2px 10px rgba(0, 0, 0, 0.35),
        inset 0 1px 0 rgba(255, 255, 255, 0.14) !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(129, 140, 248, 0.32) !important;
}

/* =========================================
   כרטיסיות זכוכית בעומק תלת-ממדי
   ========================================= */
.glass-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(145deg, rgba(99, 102, 241, 0.14) 0%, rgba(15, 23, 42, 0.68) 55%, rgba(34, 211, 238, 0.10) 100%);
    backdrop-filter: blur(30px) saturate(150%);
    -webkit-backdrop-filter: blur(30px) saturate(150%);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-top: 1px solid rgba(255, 255, 255, 0.32);
    border-radius: 32px;
    padding: 36px 28px;
    margin-bottom: 24px;
    text-align: center;
    box-shadow:
        0 30px 70px -15px rgba(0, 0, 0, 0.72),
        0 0 60px -20px rgba(99, 102, 241, 0.35),
        inset 0 1px 0 rgba(255, 255, 255, 0.22);
}

.glass-card {
    background: linear-gradient(155deg, rgba(255, 255, 255, 0.08) 0%, rgba(15, 23, 42, 0.56) 100%);
    backdrop-filter: blur(24px) saturate(140%);
    -webkit-backdrop-filter: blur(24px) saturate(140%);
    border: 1px solid var(--border-subtle);
    border-top: 1px solid var(--rim-light);
    border-radius: var(--radius-lg);
    padding: 24px 26px;
    margin-bottom: 18px;
    box-shadow:
        0 22px 54px -12px rgba(0, 0, 0, 0.62),
        inset 0 1px 0 rgba(255, 255, 255, 0.15);
}

.glass-card-compact {
    background: linear-gradient(150deg, rgba(255, 255, 255, 0.085) 0%, rgba(15, 23, 42, 0.48) 100%);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--border-subtle);
    border-top: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: var(--radius-md);
    padding: 14px 18px;
    margin-bottom: 12px;
    box-shadow: 0 14px 32px -10px rgba(0, 0, 0, 0.48);
}

/* כותרות ותגיות */
.hero-title {
    font-size: clamp(2.1rem, 4.4vw, 3.35rem);
    font-weight: 900;
    line-height: 1.12;
    letter-spacing: -0.02em;
    background: linear-gradient(100deg, #ffffff 10%, #c7d2fe 50%, #67e8f9 95%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 12px 0 10px 0;
}

.hero-subtitle {
    color: var(--text-soft);
    font-size: 1.08rem;
    font-weight: 400;
    max-width: 640px;
    margin: 0 auto;
    line-height: 1.55;
}

.card-kicker {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
}

.icon-orb {
    width: 46px;
    height: 46px;
    border-radius: 15px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.35rem;
    flex-shrink: 0;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.28);
}

.icon-orb-indigo {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.45), rgba(34, 211, 238, 0.28));
    border: 1px solid rgba(129, 140, 248, 0.55);
}

.icon-orb-pink {
    background: linear-gradient(135deg, rgba(236, 72, 153, 0.42), rgba(139, 92, 246, 0.28));
    border: 1px solid rgba(244, 114, 182, 0.55);
}

.icon-orb-emerald {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.42), rgba(6, 182, 212, 0.28));
    border: 1px solid rgba(52, 211, 153, 0.55);
}

.badge-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 700;
    background: rgba(99, 102, 241, 0.18);
    border: 1px solid rgba(129, 140, 248, 0.38);
    color: #e0e7ff;
    margin-left: 6px;
    letter-spacing: 0.01em;
}

.badge-cyan {
    background: rgba(6, 182, 212, 0.18);
    border-color: rgba(34, 211, 238, 0.42);
    color: #cffafe;
}

.badge-emerald {
    background: rgba(16, 185, 129, 0.2);
    border-color: rgba(52, 211, 153, 0.45);
    color: #d1fae5;
}

.badge-amber {
    background: rgba(245, 158, 11, 0.2);
    border-color: rgba(251, 191, 36, 0.45);
    color: #fef3c7;
}

.live-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #22d3ee;
    box-shadow: 0 0 10px #22d3ee;
    display: inline-block;
    animation: livePulse 2s ease-in-out infinite;
}

/* =========================================
   סרגל HUD עליון (מנחה ושחקן)
   ========================================= */
.hud-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    background: linear-gradient(145deg, rgba(255, 255, 255, 0.075), rgba(15, 23, 42, 0.62));
    backdrop-filter: blur(22px);
    border: 1px solid var(--border-subtle);
    border-top: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 20px;
    padding: 12px 20px;
    margin-bottom: 16px;
    box-shadow: 0 14px 36px -12px rgba(0, 0, 0, 0.55);
}

.hud-metric-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 12px;
    padding: 6px 14px;
    font-weight: 800;
    font-size: 0.96rem;
    font-variant-numeric: tabular-nums;
}

/* =========================================
   לובי מנחה: קוד חדר תלת-ממדי + QR + אווטארים
   ========================================= */
.room-stage-box {
    background: linear-gradient(145deg, rgba(99, 102, 241, 0.22) 0%, rgba(15, 23, 42, 0.72) 55%, rgba(6, 182, 212, 0.22) 100%);
    backdrop-filter: blur(28px);
    border: 1px solid rgba(129, 140, 248, 0.42);
    border-top: 1px solid rgba(255, 255, 255, 0.34);
    border-radius: 30px;
    padding: 30px 26px;
    text-align: center;
    box-shadow:
        0 28px 65px -15px rgba(0, 0, 0, 0.68),
        0 0 55px -15px rgba(99, 102, 241, 0.42),
        inset 0 1px 0 rgba(255, 255, 255, 0.24);
}

.room-digits-row {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    direction: ltr;
    margin-top: 14px;
    flex-wrap: wrap;
}

.room-digit-tile {
    width: clamp(58px, 8vw, 84px);
    height: clamp(72px, 10vw, 100px);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: clamp(2.3rem, 5vw, 3.6rem);
    font-weight: 900;
    color: #ffffff;
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.15) 0%, rgba(15, 23, 42, 0.65) 100%);
    border: 1px solid rgba(103, 232, 249, 0.45);
    border-top: 1px solid rgba(255, 255, 255, 0.45);
    border-radius: 20px;
    box-shadow:
        0 14px 30px rgba(0, 0, 0, 0.45),
        0 0 24px rgba(34, 211, 238, 0.22),
        inset 0 1px 0 rgba(255, 255, 255, 0.25);
    text-shadow: 0 2px 18px rgba(103, 232, 249, 0.65);
    font-variant-numeric: tabular-nums;
}

.qr-frame {
    background: linear-gradient(145deg, rgba(255, 255, 255, 0.1), rgba(15, 23, 42, 0.6));
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 26px;
    padding: 18px;
    text-align: center;
    box-shadow: 0 20px 45px rgba(0, 0, 0, 0.45);
}

.qr-frame img {
    border-radius: 16px;
    padding: 8px;
    background: #ffffff;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
    max-width: 190px;
    width: 100%;
    height: auto;
}

/* גריד שחקנים עם אווטארים */
.players-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 14px;
}

.player-chip {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.10), rgba(15, 23, 42, 0.55));
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-top: 1px solid rgba(255, 255, 255, 0.28);
    border-radius: 999px;
    padding: 6px 16px 6px 8px;
    font-weight: 700;
    font-size: 0.98rem;
    color: #ffffff;
    box-shadow: 0 10px 24px -6px rgba(0, 0, 0, 0.42);
}

.player-avatar {
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    color: #ffffff;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35), inset 0 1px 1px rgba(255, 255, 255, 0.4);
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
}

/* =========================================
   טיימר HUD עגול + פס התקדמות זוהר
   ========================================= */
.timer-hud {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    background: linear-gradient(145deg, rgba(15, 23, 42, 0.72), rgba(30, 41, 59, 0.45));
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 22px;
    padding: 12px 20px;
    margin: 8px 0 16px 0;
    box-shadow: 0 14px 34px -10px rgba(0, 0, 0, 0.5);
}

.timer-ring-wrap {
    position: relative;
    width: 64px;
    height: 64px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}

.timer-ring-svg {
    transform: rotate(-90deg);
    width: 64px;
    height: 64px;
}

.hud-timer-num {
    position: absolute;
    font-size: 1.35rem;
    font-weight: 900;
    color: #ffffff;
    font-variant-numeric: tabular-nums;
}

.timer-bar-col {
    flex: 1;
    min-width: 140px;
}

.timer-track {
    width: 100%;
    height: 12px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.10);
    margin-top: 8px;
}

.timer-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.85s linear;
}

/* =========================================
   במת השאלה וכרטיסי תשובה (מנחה)
   ========================================= */
.question-stage {
    background: linear-gradient(155deg, rgba(255, 255, 255, 0.11) 0%, rgba(15, 23, 42, 0.65) 100%);
    backdrop-filter: blur(28px);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-top: 1px solid rgba(255, 255, 255, 0.34);
    border-radius: 28px;
    padding: 30px 28px;
    margin: 6px 0 20px 0;
    text-align: center;
    box-shadow:
        0 26px 60px -14px rgba(0, 0, 0, 0.65),
        inset 0 1px 0 rgba(255, 255, 255, 0.22);
}

.question-text-lg {
    font-size: clamp(1.4rem, 3.1vw, 2.3rem);
    font-weight: 800;
    line-height: 1.35;
    color: #ffffff;
    margin: 0;
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.35);
}

.host-option-card {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    padding: 20px 22px;
    margin-bottom: 14px;
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-top: 1px solid rgba(255, 255, 255, 0.32);
    backdrop-filter: blur(20px);
    box-shadow:
        0 18px 38px -10px rgba(0, 0, 0, 0.5),
        inset 0 1px 0 rgba(255, 255, 255, 0.18);
    display: flex;
    align-items: center;
    gap: 16px;
    min-height: 86px;
}

.host-option-card::before {
    content: "";
    position: absolute;
    top: 12px;
    bottom: 12px;
    right: 0;
    width: 5px;
    border-radius: 999px 0 0 999px;
}

.opt-theme-0 { background: linear-gradient(135deg, rgba(59, 130, 246, 0.30), rgba(15, 23, 42, 0.65)); border-color: rgba(96, 165, 250, 0.45); }
.opt-theme-0::before { background: #60a5fa; box-shadow: 0 0 14px #60a5fa; }

.opt-theme-1 { background: linear-gradient(135deg, rgba(236, 72, 153, 0.30), rgba(15, 23, 42, 0.65)); border-color: rgba(244, 114, 182, 0.45); }
.opt-theme-1::before { background: #f472b6; box-shadow: 0 0 14px #f472b6; }

.opt-theme-2 { background: linear-gradient(135deg, rgba(245, 158, 11, 0.30), rgba(15, 23, 42, 0.65)); border-color: rgba(251, 191, 36, 0.45); }
.opt-theme-2::before { background: #fbbf24; box-shadow: 0 0 14px #fbbf24; }

.opt-theme-3 { background: linear-gradient(135deg, rgba(6, 182, 212, 0.30), rgba(15, 23, 42, 0.65)); border-color: rgba(34, 211, 238, 0.45); }
.opt-theme-3::before { background: #22d3ee; box-shadow: 0 0 14px #22d3ee; }

.opt-letter {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.25);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'Rubik', sans-serif;
    font-weight: 900;
    font-size: 1.25rem;
    flex-shrink: 0;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.3);
}

.opt-body {
    font-size: 1.22rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.35;
}

/* =========================================
   תוצאות: התפלגות + 5 המהירים
   ========================================= */
.answer-spotlight {
    background: linear-gradient(145deg, rgba(16, 185, 129, 0.24) 0%, rgba(15, 23, 42, 0.72) 100%);
    border: 1px solid rgba(52, 211, 153, 0.55);
    border-top: 1px solid rgba(167, 243, 208, 0.55);
    border-radius: 26px;
    padding: 24px 26px;
    margin-bottom: 18px;
    box-shadow: 0 24px 55px -12px rgba(0, 0, 0, 0.6), 0 0 40px -12px rgba(16, 185, 129, 0.35);
}

.dist-row {
    margin-bottom: 16px;
}

.dist-label-line {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    font-weight: 700;
    margin-bottom: 7px;
    font-size: 0.98rem;
}

.dist-track {
    width: 100%;
    height: 30px;
    background: rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.10);
    overflow: hidden;
    padding: 3px;
}

.dist-bar-correct {
    height: 100%;
    min-width: 8px;
    background: linear-gradient(90deg, #059669, #34d399);
    border-radius: 9px;
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.55);
    transition: width 0.5s ease;
}

.dist-bar-normal {
    height: 100%;
    background: linear-gradient(90deg, rgba(148, 163, 184, 0.32), rgba(148, 163, 184, 0.55));
    border-radius: 9px;
    transition: width 0.5s ease;
}

.fast-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.075), rgba(15, 23, 42, 0.52));
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 10px 14px;
    margin-bottom: 10px;
    box-shadow: 0 10px 24px -8px rgba(0, 0, 0, 0.42);
}

.fast-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
}

.fast-right {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
    font-variant-numeric: tabular-nums;
}

/* =========================================
   פודיום במה תלת-ממדית
   ========================================= */
.podium-stage {
    display: flex;
    justify-content: center;
    align-items: flex-end;
    gap: 18px;
    margin: 28px auto 26px auto;
    flex-wrap: wrap;
}

.podium-col {
    flex: 1;
    min-width: 215px;
    max-width: 310px;
    text-align: center;
}

.podium-card {
    position: relative;
    border-radius: 28px;
    padding: 26px 20px;
    backdrop-filter: blur(26px);
    box-shadow: 0 28px 65px -12px rgba(0, 0, 0, 0.68), inset 0 1px 0 rgba(255, 255, 255, 0.34);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.podium-1 {
    background: linear-gradient(165deg, rgba(250, 204, 21, 0.30) 0%, rgba(180, 83, 9, 0.16) 55%, rgba(15, 23, 42, 0.72) 100%);
    border: 2px solid rgba(250, 204, 21, 0.78);
    min-height: 300px;
    box-shadow:
        0 0 65px -10px rgba(250, 204, 21, 0.42),
        0 30px 70px -12px rgba(0, 0, 0, 0.72),
        inset 0 1px 0 rgba(254, 240, 138, 0.55);
}

.podium-2 {
    background: linear-gradient(165deg, rgba(226, 232, 240, 0.22) 0%, rgba(71, 85, 105, 0.20) 55%, rgba(15, 23, 42, 0.72) 100%);
    border: 1.5px solid rgba(226, 232, 240, 0.58);
    min-height: 245px;
}

.podium-3 {
    background: linear-gradient(165deg, rgba(251, 146, 60, 0.24) 0%, rgba(154, 52, 18, 0.18) 55%, rgba(15, 23, 42, 0.72) 100%);
    border: 1.5px solid rgba(251, 146, 60, 0.58);
    min-height: 210px;
}

.podium-medal {
    font-size: 3.1rem;
    margin-bottom: 8px;
    filter: drop-shadow(0 6px 14px rgba(0, 0, 0, 0.45));
}

.podium-name {
    font-size: 1.48rem;
    font-weight: 900;
    color: #ffffff;
    margin: 8px 0 6px 0;
    word-break: break-word;
}

.podium-score {
    font-size: 1.12rem;
    font-weight: 800;
    color: #fde68a;
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(253, 230, 138, 0.3);
    padding: 5px 14px;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
}

/* =========================================
   משוב לשחקן (נכון / שגוי / המתנה)
   ========================================= */
.feedback-correct {
    background: linear-gradient(155deg, rgba(16, 185, 129, 0.30) 0%, rgba(15, 23, 42, 0.72) 100%);
    border: 1.5px solid rgba(52, 211, 153, 0.7);
    border-top: 1.5px solid rgba(167, 243, 208, 0.65);
    border-radius: 28px;
    padding: 28px 22px;
    text-align: center;
    box-shadow: 0 24px 55px -12px rgba(16, 185, 129, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.22);
}

.feedback-wrong {
    background: linear-gradient(155deg, rgba(244, 63, 94, 0.28) 0%, rgba(15, 23, 42, 0.72) 100%);
    border: 1.5px solid rgba(251, 113, 133, 0.65);
    border-top: 1.5px solid rgba(254, 205, 211, 0.55);
    border-radius: 28px;
    padding: 28px 22px;
    text-align: center;
    box-shadow: 0 24px 55px -12px rgba(244, 63, 94, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.18);
}

.feedback-locked {
    background: linear-gradient(155deg, rgba(34, 211, 238, 0.20) 0%, rgba(15, 23, 42, 0.74) 100%);
    border: 1.5px solid rgba(103, 232, 249, 0.55);
    border-radius: 26px;
    padding: 28px 22px;
    text-align: center;
    box-shadow: 0 22px 50px -12px rgba(6, 182, 212, 0.28);
}

/* =========================================
   כפתורים אינטראקטיביים וטאץ' משופר
   ========================================= */
div.stButton > button, div.stDownloadButton > button {
    border-radius: 16px !important;
    min-height: 54px !important;
    height: auto !important;
    padding: 12px 20px !important;
    font-family: 'Heebo', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1.04rem !important;
    white-space: normal !important;
    line-height: 1.4 !important;
    direction: rtl !important;
    transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, border-color 0.2s ease, filter 0.2s ease !important;
    backdrop-filter: blur(16px) !important;
}

div.stButton > button:active, div.stDownloadButton > button:active {
    transform: translateY(1px) scale(0.985) !important;
}

div.stButton > button[kind="secondary"], div.stDownloadButton > button {
    background: linear-gradient(150deg, rgba(255, 255, 255, 0.11), rgba(15, 23, 42, 0.55)) !important;
    border: 1px solid rgba(255, 255, 255, 0.18) !important;
    border-top: 1px solid rgba(255, 255, 255, 0.28) !important;
    color: #ffffff !important;
    box-shadow: 0 12px 28px -8px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.15) !important;
}

div.stButton > button[kind="secondary"]:hover, div.stDownloadButton > button:hover {
    background: linear-gradient(150deg, rgba(99, 102, 241, 0.24), rgba(15, 23, 42, 0.65)) !important;
    border-color: rgba(129, 140, 248, 0.68) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 16px 34px -8px rgba(99, 102, 241, 0.35) !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 52%, #06b6d4 100%) !important;
    border: 1px solid rgba(255, 255, 255, 0.26) !important;
    border-top: 1px solid rgba(255, 255, 255, 0.45) !important;
    color: #ffffff !important;
    box-shadow: 0 14px 34px -6px rgba(99, 102, 241, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.3) !important;
}

div.stButton > button[kind="primary"]:hover {
    filter: brightness(1.09) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 20px 42px -6px rgba(99, 102, 241, 0.68) !important;
}

div.stButton > button:disabled {
    opacity: 0.45 !important;
    transform: none !important;
    box-shadow: none !important;
}

/* =========================================
   לשוניות (Tabs) כסרגל ניווט מודרני
   ========================================= */
div[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: rgba(15, 23, 42, 0.62) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 18px !important;
    padding: 6px !important;
    gap: 8px !important;
    margin-bottom: 18px !important;
}

div[data-testid="stTabs"] button[data-baseweb="tab"] {
    border-radius: 13px !important;
    padding: 10px 22px !important;
    color: var(--text-soft) !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    background: transparent !important;
    border: none !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.38), rgba(6, 182, 212, 0.26)) !important;
    color: #ffffff !important;
    border: 1px solid rgba(129, 140, 248, 0.45) !important;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35) !important;
}

div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    display: none !important;
}

/* =========================================
   שדות קלט, סלקט, רדיו, צ'קבוקס ואקספנדר
   ========================================= */
label, .stRadio label, .stCheckbox label {
    color: var(--text-soft) !important;
    font-weight: 600 !important;
}

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stTextArea"] textarea {
    background: rgba(9, 14, 31, 0.78) !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    border-radius: 14px !important;
    color: #ffffff !important;
    padding: 11px 14px !important;
    direction: rtl !important;
    text-align: right !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

div[data-testid="stTextInput"] input:focus,
div[data-testid="stNumberInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(129, 140, 248, 0.85) !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.24) !important;
}

div[data-testid="stSelectbox"] > div > div {
    background: rgba(9, 14, 31, 0.78) !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    border-radius: 14px !important;
    color: #ffffff !important;
}

/* צ'קבוקסים ככרטיסיות בחירה נוחות למובייל */
div[data-testid="stCheckbox"] {
    background: rgba(255, 255, 255, 0.045);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 10px 14px;
    margin-bottom: 8px;
    transition: border-color 0.2s ease, background 0.2s ease;
}

div[data-testid="stCheckbox"]:hover {
    background: rgba(99, 102, 241, 0.12);
    border-color: rgba(129, 140, 248, 0.45);
}

div[data-testid="stExpander"] {
    background: linear-gradient(145deg, rgba(255, 255, 255, 0.055), rgba(15, 23, 42, 0.5)) !important;
    border: 1px solid rgba(255, 255, 255, 0.13) !important;
    border-radius: 18px !important;
    margin-bottom: 10px !important;
    overflow: hidden !important;
}

div[data-testid="stFileUploader"] section {
    background: rgba(9, 14, 31, 0.62) !important;
    border: 1.5px dashed rgba(129, 140, 248, 0.42) !important;
    border-radius: 16px !important;
}

div[data-testid="stAlert"] {
    border-radius: 16px !important;
    backdrop-filter: blur(14px) !important;
}

hr {
    border-color: rgba(255, 255, 255, 0.1) !important;
    margin: 1.4rem 0 !important;
}

/* אנימציות עדינות ללא הבהוב בריענון */
@keyframes livePulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.45; transform: scale(0.82); }
}

/* התאמה רספונסיבית למובייל */
@media (max-width: 768px) {
    .block-container {
        padding-top: 0.8rem !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
    }
    .glass-hero {
        padding: 24px 18px;
        border-radius: 24px;
    }
    .question-stage {
        padding: 20px 16px;
        border-radius: 22px;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        padding: 16px 16px !important;
        border-radius: 22px !important;
    }
    .timer-hud {
        padding: 10px 14px;
        gap: 12px;
    }
}
</style>
""")
