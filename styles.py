"""שכבת העיצוב של החידון: שפת העיצוב של מצגות קורס מנהרות רכבת."""
import base64
import html
import zlib
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ASSETS = Path(__file__).parent / "assets"


def render_html(markup: str) -> None:
    """מנקה רווחים מתחילת שורות כדי שסטרימליט לא יפרש HTML כבלוק קוד."""
    cleaned = "\n".join(line.lstrip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def esc(text: object) -> str:
    # הבריחה מתווי Markdown מונעת מנוסח של שאלה לשבור את התצוגה
    out = html.escape(str(text)) if text is not None else ""
    for ch in "*_`~$[]|":
        out = out.replace(ch, f"&#{ord(ch)};")
    return out


def md_escape(text: object) -> str:
    """טקסט חופשי בתוך תווית של כפתור או תיבת סימון."""
    out = str(text)
    for ch in "\\*_`~$[]#:":
        out = out.replace(ch, "\\" + ch)
    return out


@st.cache_data(show_spinner=False)
def _b64(name: str) -> str:
    path = ASSETS / name
    return base64.b64encode(path.read_bytes()).decode("ascii") if path.exists() else ""


def logo_html() -> str:
    """הלוגו מוצג אם קיים הקובץ assets/logo.png."""
    data = _b64("logo.png")
    return f'<img class="logo" alt="" src="data:image/png;base64,{data}">' if data else ""


_ICONS = {
    "users": '<circle cx="9" cy="8" r="3.4"/><path d="M2.8 20c.5-3.9 3-6 6.2-6s5.7 2.1 6.2 6"/><path d="M16 4.9a3.2 3.2 0 0 1 0 6.2M18 14.6c1.9.8 3 2.6 3.3 5.4"/>',
    "check": '<path d="M4.5 12.5 10 18 20 6.5"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "clock": '<circle cx="12" cy="13" r="8"/><path d="M12 8.5V13l3 2M9.5 2.5h5"/>',
    "multi": '<path d="M3.5 6.5 5.5 8.5 9 4.5M3.5 16.5l2 2 3.5-4M13 6.5h8M13 17h8"/>',
    "single": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3" fill="currentColor"/>',
    "tf": '<path d="M3 8.5 6 11.5 11 5.5M14.5 13l6 6M20.5 13l-6 6"/>',
    "bolt": '<path d="M13 2.5 5 13.5h6l-1 8 8-11h-6z"/>',
    "cup": '<path d="M8 21h8M12 17v4M7 3.5h10v6a5 5 0 0 1-10 0z"/><path d="M7 5.5H3.8a3.4 3.4 0 0 0 3.4 4.2M17 5.5h3.2a3.4 3.4 0 0 1-3.4 4.2"/>',
    "screen": '<rect x="3" y="4" width="18" height="12.5" rx="2"/><path d="M8.5 20.5h7M12 16.5v4"/>',
    "half": '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5v17a8.5 8.5 0 0 0 0-17z" fill="currentColor"/>',
}


def icon(name: str) -> str:
    return (
        '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_ICONS[name]}</svg>'
    )


def emblem() -> str:
    """טבעת ולהבה: אותה משפחה של הסמל במגן שכר, בצבעי הקורס."""
    return (
        '<svg class="mk" viewBox="0 0 120 120" aria-hidden="true"><defs><linearGradient id="mkA" x1="0" y1="1" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#ffd08a"/><stop offset="1" stop-color="#ff5a3c"/></linearGradient></defs>'
        '<circle cx="60" cy="60" r="50" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="10"/>'
        '<path class="arc" d="M60 10A50 50 0 1 1 10 60" fill="none" stroke="url(#mkA)" stroke-width="10" stroke-linecap="round"/>'
        f'<path class="fl" d="{FLAME}" fill="#fff"/></svg>'
    )


FLAME = "M61 28C62 43 83 51 81 71 80 82 71 90 60 90S39 82 39 70C39 60 45 55 50 48 50 56 52 60 56 62 53 50 55 38 61 28z"


def screen(name: str, extra: str = "") -> None:
    """מסמן את המסך הפעיל. ה-CSS ושכבת הבמה (stage.html) קוראים את הסימון הזה."""
    render_html(f'<i class="scr scr-{name} {extra}"></i>')


def render_stage() -> None:
    """רקע חי: מנהרה, עשן, אור וצלילים. נטען פעם אחת ונשאר לאורך כל המשחק."""
    markup = _text("stage.html")
    with st.container(key="stage"):
        if hasattr(st, "iframe"):
            st.iframe(markup, height=1)
        else:
            components.html(markup, height=1)


@st.cache_data(show_spinner=False)
def _text(name: str) -> str:
    return (Path(__file__).parent / name).read_text(encoding="utf-8")


_HELMETS = [("#ff4b5f", "#9d1026"), ("#ffd23d", "#b27800"), ("#f4f7fc", "#8a97ad"), ("#ff9a3d", "#b04e06"),
            ("#62a8ff", "#1c4fa3"), ("#6fdc7a", "#1f7a33"), ("#c79bff", "#6236a8"), ("#59dcd3", "#12776f")]


def helmet(name: str, cls: str = "") -> str:
    """סמל אישי לכל משתתף: קסדת כבאי בצבע קבוע לפי השם."""
    light, dark = _HELMETS[zlib.crc32(str(name).encode("utf-8")) % len(_HELMETS)]
    return (
        f'<svg class="hel {cls}" viewBox="0 0 64 52" aria-hidden="true">'
        f'<path d="M4 38C8 34 11 31 12 25 13 11 22 4 32 4s19 7 20 21c1 6 4 9 8 13 1 3-1 5-4 5H8c-3 0-5-2-4-5z" fill="{dark}"/>'
        f'<path d="M12 33c1-3 2-5 2-9C15 12 23 6 32 6s17 6 18 18c0 4 1 6 2 9-12-4-28-4-40 0z" fill="{light}"/>'
        f'<path d="M29 5h6l2 25h-10z" fill="{dark}" opacity=".55"/><path d="M19 13c3-4 6-5 8-5l-2 8c-3 1-6 3-8 6 0-4 0-6 2-9z" fill="#fff" opacity=".6"/>'
        f'<path d="M32 15l8 3v6c0 5-4 8-8 10-4-2-8-5-8-10v-6z" fill="#1a2338" stroke="#fff" stroke-width="1.6"/><path d="M32 19c1 3 4 4 4 7a4 4 0 0 1-8 0c0-2 2-2 2-4 1 0 2-1 2-3z" fill="#ffb52e"/>'
        f'<path d="M8 40c14-5 34-5 48 0" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/></svg>'
    )


CSS = """
@property --n{syntax:'<integer>';inherits:false;initial-value:0}
:root{--ink:#0b1020;--navy:#141c30;--txt:#f3f6fc;--mut:#b4bfd4;--red:#ff2e4c;--red-d:#a80f28;--gold:#ffc83a;--ok:#2fae3b;--ok-l:#7df05a;
--mx:0;--my:0;--u:calc(min(100vw,177.8vh)/1366);--f:'Heebo Q','Heebo','Segoe UI',Arial,sans-serif;
--glass:linear-gradient(155deg,rgba(70,88,134,.62),rgba(20,28,52,.74) 46%,rgba(12,17,34,.80));
--rim:inset 0 1px 0 rgba(255,255,255,.34),inset 0 0 0 1px rgba(255,255,255,.14),0 26px 54px -12px rgba(0,0,0,.62);
--plate:linear-gradient(170deg,#fff,#f1f5fb);
--pl:0 5px 0 #c3cfe2,0 20px 34px -10px rgba(0,0,0,.62);
--ease:cubic-bezier(.22,1.18,.36,1)}
html,body,.stApp,.stApp :not([data-testid="stIconMaterial"]):not([translate="no"]):not(svg *),[data-baseweb="popover"] *{font-family:var(--f)}
.stApp{background:#070b16 radial-gradient(circle at 50% 50%,#5a2415 0,#141a2c 32%,#070b16 75%) fixed;color:var(--txt);direction:rtl;text-align:right;isolation:isolate}
.stAppViewContainer,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent!important}
.st-key-stage{position:absolute!important;height:0!important;width:0!important;overflow:visible}
.st-key-stage iframe{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;height:100dvh!important;max-width:none!important;border:0;z-index:0;pointer-events:none}
[data-testid="stMain"] .block-container>div>*:not(.st-key-stage):not(:has(>.st-key-stage)){position:relative;z-index:1}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stStatusWidget"],[data-testid="stDecoration"]{display:none!important}
[data-testid="stElementContainer"]:has(style),[data-testid="stElementContainer"]:has(>[data-testid="stMarkdown"] .scr){display:none}
.block-container{max-width:1180px;padding:28px 24px 64px}
.stApp [data-stale="true"]{opacity:1!important}
.ic{width:1.2em;height:1.2em;flex:none;vertical-align:-.22em}
.logo{width:56px;height:56px;border-radius:50%;object-fit:contain;background:#fff;flex:none}
.hel{width:1.9em;height:1.55em;flex:none;filter:drop-shadow(0 3px 4px rgba(0,0,0,.45))}
[data-testid="stMarkdownContainer"] p{margin:0}
.stApp h1,.stApp h2,.stApp h3{padding:0;color:inherit;letter-spacing:0}
.stApp [data-testid="stMarkdownContainer"]{margin-bottom:0}
.stApp .stMarkdown,.stApp .stMarkdown>[data-testid="stMarkdownContainer"],.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>div{text-align:right;direction:rtl}
.stApp .stMarkdown,.stApp [data-testid="stElementContainer"],.stApp [data-testid="stMarkdownContainer"]{overflow:visible}

/* תנועה */
@keyframes arrive{from{opacity:0;transform:perspective(900px) translateZ(-1500px) translateY(60px)}}
@keyframes arrive2{from{opacity:0;transform:perspective(900px) translateZ(-1500px) translateY(60px)}}
@keyframes fly{0%{opacity:0;transform:perspective(900px) translate3d(var(--fx,0),-90px,-1100px) rotateX(38deg)}70%{opacity:1}}
@keyframes fly2{0%{opacity:0;transform:perspective(900px) translate3d(var(--fx,0),-90px,-1100px) rotateX(38deg)}70%{opacity:1}}
@keyframes drop{from{opacity:0;transform:translateY(-70px) scale(.7) rotate(-6deg)}}
@keyframes rise{from{opacity:0;transform:translateY(34px)}}
@keyframes grow{from{transform:scaleX(0)}}
@keyframes flip{from{opacity:0;transform:perspective(900px) rotateX(-70deg) scale(.86)}}
@keyframes sheen{0%,62%{transform:translateX(140%) skewX(-18deg)}100%{transform:translateX(-240%) skewX(-18deg)}}
@keyframes hot{50%{box-shadow:0 0 0 calc(var(--u)*4) rgba(255,46,76,.35),0 0 calc(var(--u)*46) rgba(255,46,76,.85)}}
@keyframes ring{from{transform:scale(.7);opacity:.8}to{transform:scale(1.9);opacity:0}}
@keyframes count{from{--n:0}}

/* כפתורים */
.stApp button[kind],.stApp .stDownloadButton button{border-radius:16px;min-height:48px;padding:10px 18px;font-weight:700;font-size:17px;line-height:1.35;border:0;position:relative;transition:transform .12s,box-shadow .12s,filter .15s}
.stApp button[kind] [data-testid="stMarkdownContainer"],.stApp button[kind] [data-testid="stMarkdownContainer"] p{font-size:inherit;font-weight:inherit;margin:0}
.stApp button[kind="secondary"]{background:linear-gradient(160deg,rgba(255,255,255,.2),rgba(255,255,255,.08));color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.3),inset 0 0 0 1px rgba(255,255,255,.14),0 8px 18px -6px rgba(0,0,0,.5)}
.stApp button[kind="primary"]{background:linear-gradient(135deg,#ff4a5e,#e1203b 48%,#f0562a 125%);color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.4),0 12px 28px -6px rgba(255,50,60,.62);overflow:hidden}
.stApp button[kind="primary"]:not(:disabled):before{content:"";position:absolute;inset:0;width:45%;right:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.38),transparent);animation:sheen 4.2s ease-in-out infinite;pointer-events:none}
.stApp button[kind]:hover{filter:brightness(1.12);color:#fff}
.stApp button[kind]:active{transform:scale(.965)}
.stApp button[kind]:focus-visible{outline:3px solid #8fc4ff;outline-offset:3px}
.stApp button[kind]:disabled{background:#2b3550;color:#b3bdd2;box-shadow:inset 0 1px 0 rgba(255,255,255,.12);transform:none;filter:none}

/* שדות */
[data-testid="stWidgetLabel"] p{font-size:16px;font-weight:700;color:var(--txt)}
.stApp [data-baseweb="input"],.stApp [data-baseweb="base-input"],.stApp [data-baseweb="textarea"],.stApp [data-baseweb="select"]>div,.stApp [data-testid="stNumberInputContainer"]{background:#0a1021;border-color:#56658c;border-radius:13px}
.stApp [data-baseweb="input"],.stApp [data-baseweb="textarea"]{box-shadow:inset 0 3px 8px rgba(0,0,0,.55)}
.stApp [data-baseweb="input"]:focus-within,.stApp [data-baseweb="textarea"]:focus-within{border-color:#ff6d80;box-shadow:inset 0 3px 8px rgba(0,0,0,.55),0 0 0 3px rgba(255,46,76,.3)}
.stApp input,.stApp textarea{direction:rtl;text-align:right;color:#fff;font-size:17px;background:transparent}
.stApp input::placeholder,.stApp textarea::placeholder{color:#8d9ab6;opacity:1}
[data-testid="stTextInput"] input{min-height:48px}
[data-testid="InputInstructions"]{display:none}
[data-testid="stExpander"] details{background:linear-gradient(180deg,rgba(38,50,80,.9),rgba(18,25,44,.94));border:1px solid rgba(255,255,255,.13);border-radius:14px}
[data-testid="stExpander"] summary p{font-weight:700;font-size:16px;color:var(--txt)}
[data-testid="stAlert"]{direction:rtl}
.stApp [role="tablist"]{gap:6px}
.stApp [role="tab"][aria-selected="true"] p{color:#ff9aa8!important}.stApp [role="tab"]{padding:10px 16px;height:auto}
.stApp [role="tab"] [data-testid="stMarkdownContainer"] p{font-size:18px;font-weight:700}

/* פתיחה */
.stApp:has(.scr-home) .block-container{max-width:1180px;padding-top:max(28px,15vh)}
.hero{color:#fff;padding:10px 0;animation:rise .9s var(--ease) both}
.hero .t{font-size:clamp(40px,6.6vw,92px);font-weight:900;line-height:.98;text-wrap:balance;text-shadow:0 10px 34px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.35);transform:translate(calc(var(--mx)*14px),calc(var(--my)*10px))}
.hero .mk{width:clamp(84px,8vw,116px);height:auto;display:block;margin-bottom:20px;filter:drop-shadow(0 14px 22px rgba(0,0,0,.45))}.mk .arc{stroke-dasharray:314;animation:arc 1.6s var(--ease) both}@keyframes arc{from{stroke-dashoffset:314}}.mk .fl{transform-origin:60px 88px;animation:flame 1.5s ease-in-out infinite alternate}@keyframes flame{to{transform:scale(1.05,.94) skewX(3deg)}}
.hero .c{font-size:clamp(19px,2vw,27px);font-weight:700;margin-top:22px;text-shadow:0 2px 12px #000}
.hero .s{font-size:18px;line-height:1.55;color:#dbe3f2;max-width:23em;margin-top:8px;text-shadow:0 2px 10px #000}
.st-key-joinbox{padding:28px 28px 26px;border-radius:28px;backdrop-filter:blur(18px);background:var(--glass);box-shadow:var(--rim);animation:flip .9s .12s var(--ease) both;transform:perspective(1100px) rotateY(calc(var(--mx)*7deg)) rotateX(calc(var(--my)*-5deg))}
.formh{font-size:30px;font-weight:900;line-height:1.2}
.forms{font-size:17px;color:var(--mut);margin-top:2px}
.st-key-joinbox [data-testid="stTextInput"] input{min-height:60px;font-size:21px;font-weight:700}
.st-key-home_join_code [data-testid="stTextInput"] input,.st-key-home_join_code input{direction:ltr;text-align:center;font-size:34px!important;font-weight:900;letter-spacing:.32em;color:var(--gold)}
.st-key-home_join_code input::placeholder{font-size:20px;letter-spacing:0;font-weight:600}
.st-key-joinbox button[kind="primary"]{min-height:64px;font-size:22px;font-weight:900}

/* ניהול */
.adminh{display:flex;align-items:center;gap:14px}
.adminh .t{font-size:34px;font-weight:900;line-height:1.2;text-shadow:0 3px 14px #000}
[class*="st-key-quizrow_"]{background:var(--glass);border-radius:20px;padding:20px 24px;box-shadow:var(--rim);animation:rise .6s var(--ease) both}
.qr-t{font-size:23px;font-weight:800;line-height:1.3}
.qr-d{font-size:16px;color:var(--mut);margin-top:2px}
.qr-m{font-size:16px;font-weight:700;color:#ffb3bd;margin-top:6px}
.sech{font-size:25px;font-weight:900;line-height:1.3;margin-top:10px}
.olist{display:grid;gap:6px;margin:4px 0 8px}
.olist div{display:flex;gap:10px;align-items:baseline;padding:8px 12px;border-radius:10px;background:rgba(255,255,255,.07);font-size:16px}
.olist div.c{background:rgba(70,190,70,.24);color:#c9ffb8;font-weight:700}
.olist b{min-width:1.6em}.olist .ic{margin-inline-start:auto;align-self:center}
.fullq{font-size:18px;font-weight:700;line-height:1.45}
.stApp:has(.scr-admin) .block-container>div{--x:0}

/* מסך מנחה: כל המידות נגזרות מ---u, ולכן המסך כולו נכנס במקרן */
.stApp:has(.scr-host) .block-container{max-width:none;padding:calc(var(--u)*14) calc(var(--u)*34)}
.stApp:has(.scr-host) [data-testid="stMain"]{overflow-x:hidden}
.stApp:has(.scr-host) [data-testid="stVerticalBlock"]{gap:calc(var(--u)*12)}
.st-key-hostbar{background:var(--glass);box-shadow:inset 0 1px 0 rgba(255,255,255,.25),0 12px 26px rgba(0,0,0,.4);border-radius:calc(var(--u)*16);padding:calc(var(--u)*8) calc(var(--u)*18) calc(var(--u)*11)}
.st-key-hostbar [data-testid="stHorizontalBlock"]{align-items:center;gap:calc(var(--u)*14)}
.st-key-hostbar button[kind]{min-height:calc(var(--u)*42);font-size:max(14px,calc(var(--u)*18));padding:calc(var(--u)*5) calc(var(--u)*12);white-space:nowrap}
.hb{display:flex;align-items:center;gap:calc(var(--u)*22);font-size:max(14px,calc(var(--u)*19));min-width:0}
.hb .logo{width:calc(var(--u)*46);height:calc(var(--u)*46)}
.hb .n{font-weight:800;font-size:max(15px,calc(var(--u)*22));white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hb .m{color:var(--mut);font-weight:500;white-space:nowrap}.hb .m b{color:#fff;font-weight:800}

.qtop{display:flex;align-items:center;gap:calc(var(--u)*18);position:relative;min-height:calc(var(--u)*46);padding-left:calc(var(--u)*184)}
.qtop.nog{padding-left:0}
.qn{font-size:max(17px,calc(var(--u)*30));font-weight:900;text-shadow:0 2px 10px #000;white-space:nowrap}.qn small{font-size:.66em;font-weight:600;color:var(--mut)}
.qk{display:inline-flex;align-items:center;gap:.45em;font-size:max(14px,calc(var(--u)*20));font-weight:700;padding:.26em .85em;border-radius:99px;background:rgba(10,15,30,.72);box-shadow:inset 0 0 0 1px rgba(255,255,255,.22);white-space:nowrap}
.qk.multi{background:linear-gradient(180deg,#ffd75e,#f5aa12);color:#2a1a00;box-shadow:inset 0 1px 0 #fff3c4,0 4px 16px rgba(255,180,30,.4)}
.qa{margin-inline-start:auto;background:rgba(10,15,30,.72);box-shadow:inset 0 0 0 1px rgba(255,255,255,.18);border-radius:99px;padding:.26em .85em;font-size:max(14px,calc(var(--u)*20));font-weight:600;color:var(--mut);display:flex;gap:calc(var(--u)*12);align-items:center;white-space:nowrap}.qa b{color:#fff;font-weight:800}
.leds{display:flex;gap:calc(var(--u)*4)}
.led{width:calc(var(--u)*9);height:calc(var(--u)*20);border-radius:3px;background:rgba(255,255,255,.17);transition:background .3s,box-shadow .3s}
.led.on{background:#d9f6ff;box-shadow:0 0 calc(var(--u)*10) #7fd8ff,0 0 calc(var(--u)*3) #fff}

/* טבעת הזמן */
.gauge{position:absolute;left:calc(var(--u)*8);top:calc(var(--u)*-2);width:calc(var(--u)*154);height:calc(var(--u)*154);border-radius:50%;z-index:4;background:radial-gradient(circle at 50% 30%,#2b3a63,#0d1328 72%);box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 18px 36px -6px rgba(0,0,0,.7)}
.gauge svg{width:100%;height:100%;display:block;overflow:visible}
.gauge .arc{transition:stroke-dashoffset 1s linear;filter:drop-shadow(0 0 5px var(--gl))}
.gauge .tip{transform-origin:60px 60px;transition:transform 1s linear}
.gauge .tip path{transform-box:fill-box;transform-origin:50% 90%;animation:flame .45s ease-in-out infinite alternate}
.gauge{--gl:rgba(255,190,90,.7)}.gauge.low{--gl:rgba(255,60,70,.95);animation:hot .8s ease-in-out infinite}
.gauge .gn{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:calc(var(--u)*64);font-weight:900;line-height:1;color:#fff;font-variant-numeric:tabular-nums}
.gauge.low .gn{color:#ff9aa5}
.tb{height:9px;border-radius:99px;background:rgba(4,8,18,.7);box-shadow:inset 0 0 0 1px rgba(255,255,255,.14);margin-top:8px}
.stApp:has(.scr-host) .tb{position:absolute;width:0;height:0;overflow:hidden;margin:0}
.tb i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#ffd98a,#ff8a3c);box-shadow:0 0 14px rgba(255,160,70,.8);transition:width 1s linear}
.tb i.low{background:#ff3b4e;box-shadow:0 0 16px #ff3b4e}
.hq{position:relative;backdrop-filter:blur(16px);background:var(--glass);box-shadow:var(--rim);border-radius:calc(var(--u)*28);padding:calc(var(--u)*22) calc(var(--u)*36);font-size:calc(var(--u)*41);font-weight:800;line-height:1.22;display:flex;align-items:center;justify-content:center;text-wrap:balance;text-shadow:0 2px 12px rgba(0,0,0,.45)}
.hwrap .hq{padding-left:calc(var(--u)*186);min-height:calc(var(--u)*112);animation:arrive .85s var(--ease) both}
.hwrap.e1 .hq{animation-name:arrive2}
.hq.long{font-size:calc(var(--u)*32)}
.hwrap{display:grid;gap:calc(var(--u)*16);height:calc(100vh - var(--u)*178);grid-template-rows:auto minmax(0,1fr)}
.hbody{display:grid;gap:calc(var(--u)*18);min-height:0;padding-bottom:calc(var(--u)*8)}
.hbody.img{grid-template-columns:minmax(0,1fr) minmax(0,.8fr)}
.hbody .pic{min-height:0;display:flex;align-items:center;justify-content:center;animation:flip .8s .3s var(--ease) both}
.hbody .pic img{max-width:100%;max-height:100%;object-fit:contain;border-radius:calc(var(--u)*18);box-shadow:0 0 0 calc(var(--u)*5) #e8edf6,0 24px 50px rgba(0,0,0,.6)}
.ho{display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));grid-auto-rows:minmax(0,1fr);gap:calc(var(--u)*17) calc(var(--u)*17);min-height:0;max-height:calc(var(--rows)*var(--u)*200);transform:perspective(1400px) rotateX(calc(var(--my)*-3deg)) rotateY(calc(var(--mx)*3deg))}
.ho .o{background:var(--plate);color:#0f1729;border-radius:calc(var(--u)*22);box-shadow:0 calc(var(--u)*5) 0 #c3cfe2,0 calc(var(--u)*22) calc(var(--u)*36) calc(var(--u)*-10) rgba(0,0,0,.7);display:flex;align-items:center;gap:calc(var(--u)*17);padding:calc(var(--u)*8) calc(var(--u)*20);font-size:calc(var(--u)*var(--s));font-weight:800;line-height:1.26;min-width:0;animation:fly .75s calc(.28s + var(--i)*var(--st,70ms)) var(--ease) both}
.hwrap.e1 .o{animation-name:fly2}
.lt{display:inline-flex;align-items:center;justify-content:center;flex:none;min-width:1.8em;height:1.8em;padding:0 .25em;border-radius:.46em;background:linear-gradient(145deg,#34456f,#141c33);box-shadow:0 6px 12px -4px rgba(16,26,54,.6);color:#fff;font-weight:800;font-size:max(1em,15px)}

.lob{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:calc(var(--u)*24);background:var(--glass);border-radius:calc(var(--u)*30);backdrop-filter:blur(18px);box-shadow:var(--rim);padding:calc(var(--u)*30) calc(var(--u)*42);align-items:center;animation:flip .9s var(--ease) both}
.lob .h{font-size:calc(var(--u)*31);font-weight:800;line-height:1.3}
.lob .url{direction:ltr;text-align:right;font-size:calc(var(--u)*27);font-weight:800;color:#ffb3bd;margin-top:calc(var(--u)*4)}
.room-code-digits{direction:ltr;display:flex;justify-content:flex-end;gap:calc(var(--u)*14);margin-top:calc(var(--u)*16);font-size:calc(var(--u)*122);font-weight:900;line-height:1;font-variant-numeric:tabular-nums}
.room-code-digits b{display:flex;align-items:center;justify-content:center;width:calc(var(--u)*112);height:calc(var(--u)*148);border-radius:calc(var(--u)*26);color:#0f1729;background:var(--plate);box-shadow:0 calc(var(--u)*6) 0 #c3cfe2,0 calc(var(--u)*24) calc(var(--u)*34) calc(var(--u)*-8) rgba(0,0,0,.7);animation:drop .7s calc(.2s + var(--i)*.11s) var(--ease) both}
.lob .qrb{text-align:center;font-size:calc(var(--u)*21);font-weight:800}
.lob .qrb img{display:block;width:calc(var(--u)*262);height:calc(var(--u)*262);image-rendering:pixelated;margin-bottom:calc(var(--u)*10);border:calc(var(--u)*12) solid #fff;border-radius:calc(var(--u)*22);box-shadow:0 calc(var(--u)*6) 0 #c3cfe2,0 calc(var(--u)*24) calc(var(--u)*40) calc(var(--u)*-8) rgba(0,0,0,.7);box-sizing:content-box}
.plh{font-size:calc(var(--u)*28);font-weight:900;margin:calc(var(--u)*8) 0 calc(var(--u)*14);text-shadow:0 2px 10px #000}
.pls{display:flex;flex-wrap:wrap;gap:calc(var(--u)*12)}
.chip{display:inline-flex;align-items:center;gap:.5em;background:linear-gradient(155deg,rgba(86,106,158,.92),rgba(27,36,66,.95));box-shadow:inset 0 1px 0 rgba(255,255,255,.4),inset 0 0 0 1px rgba(255,255,255,.1),0 14px 24px -8px rgba(0,0,0,.65);border-radius:99px;padding:.32em .6em .32em 1.1em;font-size:calc(var(--u)*24);font-weight:800;animation:drop .6s var(--ease) both}
.pls.many .chip{font-size:calc(var(--u)*18)}
.pls em{font-style:normal;font-size:calc(var(--u)*24);color:#dbe3f2;text-shadow:0 2px 8px #000}

.res{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);gap:calc(var(--u)*18);align-items:start}
.pan{backdrop-filter:blur(16px);background:var(--glass);border-radius:calc(var(--u)*22);box-shadow:var(--rim);padding:calc(var(--u)*18) calc(var(--u)*24) calc(var(--u)*22);animation:flip .7s var(--ease) both}
.pan+.pan{animation-delay:.18s}
.pan h3{font-size:calc(var(--u)*25);font-weight:900;margin:0 0 calc(var(--u)*13);display:flex;gap:.4em;align-items:center}
.pan h3 small{font-size:.72em;font-weight:600;color:var(--mut)}.pan h3 .ic{color:var(--gold)}
.dist{display:grid;gap:calc(var(--u)*var(--g)) calc(var(--u)*16);grid-template-columns:repeat(var(--c),minmax(0,1fr))}
.dr{position:relative;overflow:hidden;border-radius:calc(var(--u)*13);background:rgba(4,8,20,.62);box-shadow:inset 0 2px 6px rgba(0,0,0,.6),inset 0 0 0 1px rgba(255,255,255,.08);padding:calc(var(--u)*var(--h)) calc(var(--u)*13)}
.dr>i{position:absolute;inset:0 0 0 auto;border-radius:inherit;background:linear-gradient(90deg,#48577f,#6b7ca8);transform-origin:100% 50%;animation:grow 1s .35s cubic-bezier(.2,.9,.2,1) both}
.dr .l{position:relative;display:flex;align-items:center;gap:calc(var(--u)*12);font-size:calc(var(--u)*var(--s));font-weight:600;line-height:1.22;color:#e3e9f5;text-shadow:0 1px 3px rgba(0,0,0,.7)}
.dr .l .v{margin-inline-start:auto;font-weight:900;white-space:nowrap;font-variant-numeric:tabular-nums}
.dr .lt{font-size:.9em;text-shadow:none}
.dr.c{box-shadow:inset 0 0 0 calc(var(--u)*2.5) #6ee77f,0 0 calc(var(--u)*30) rgba(80,230,110,.4)}
.dr.c>i{background:linear-gradient(90deg,#23913a,#157a31)}
.dr.c .l{color:#fff;font-weight:900}.dr.c .lt{background:linear-gradient(145deg,#d3ffd6,#6ee77f);color:#073a16}
.fr{display:flex;align-items:center;gap:calc(var(--u)*11);padding:calc(var(--u)*8) calc(var(--u)*12);margin-top:calc(var(--u)*8);border-radius:calc(var(--u)*13);background:rgba(255,255,255,.075);font-size:calc(var(--u)*22);font-weight:800;animation:rise .55s calc(.35s + var(--i,0)*.1s) var(--ease) both}
.fr .r{width:1.6em;height:1.6em;border-radius:50%;background:linear-gradient(180deg,#5a6a92,#2a3553);display:flex;align-items:center;justify-content:center;font-size:.85em;font-weight:900;flex:none}
.fr .r.r1{background:linear-gradient(180deg,#ffe48a,#f0a50c);color:#3a2400}.fr .r.r2{background:linear-gradient(180deg,#fff,#a9b5c9);color:#1b2440}.fr .r.r3{background:linear-gradient(180deg,#f2b27d,#a85a22);color:#2b1200}
.fr .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fr .p{margin-inline-start:auto;text-align:left;white-space:nowrap;font-weight:900;color:var(--gold)}
.fr .p small{display:block;font-weight:500;color:var(--mut);font-size:.72em}
.none{font-size:calc(var(--u)*21);color:var(--mut);line-height:1.5}

.stApp .fbk,.stApp .fbk .h,.stApp .fbk .p,.stApp .fbk .m,.stApp .wait,.stApp .podt,.stApp .pods,.stApp .hq,.stApp .pd *{text-align:center!important}
.podt{font-size:calc(var(--u)*62);font-weight:900;line-height:1.1;text-shadow:0 10px 30px rgba(0,0,0,.7)}
.pods{font-size:calc(var(--u)*23);color:#dbe3f2;text-shadow:0 2px 8px #000}
.pod{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--u)*20);width:calc(var(--u)*980);max-width:100%;margin:calc(var(--u)*4) auto 0;align-items:end;height:calc(var(--u)*478);perspective:1200px}
.pd{text-align:center;position:relative;display:flex;flex-direction:column;justify-content:flex-end;height:100%}
.pd .who{position:relative;z-index:2}
.pd .hel{width:calc(var(--u)*92);height:calc(var(--u)*75);margin:0 auto;display:block}
.pd .nm{font-size:calc(var(--u)*34);font-weight:900;line-height:1.15;overflow-wrap:anywhere;text-shadow:0 3px 10px #000}
.pd .sc{font-size:calc(var(--u)*23);font-weight:800;color:var(--gold);margin-bottom:calc(var(--u)*8);text-shadow:0 2px 8px #000}
.pd .bl{position:relative;display:flex;align-items:center;justify-content:center;font-size:calc(var(--u)*104);font-weight:900;height:var(--hh);color:#fff;background:linear-gradient(90deg,rgba(0,0,0,.35),transparent 22%,rgba(255,255,255,.22) 45%,transparent 70%,rgba(0,0,0,.4)),linear-gradient(180deg,#4a5a86,#1a2340);box-shadow:0 30px 50px rgba(0,0,0,.6);text-shadow:0 4px 0 rgba(0,0,0,.3);margin-top:calc(var(--u)*26)}
.pd .bl:before{content:"";position:absolute;left:0;right:0;bottom:100%;height:calc(var(--u)*26);background:#6b7ba6;clip-path:polygon(9% 0,91% 0,100% 100%,0 100%)}
.pd.p1{--hh:calc(var(--u)*214)}.pd.p2{--hh:calc(var(--u)*150)}.pd.p3{--hh:calc(var(--u)*104)}
.pd.show .bl{animation:up 1s var(--ease) both}.pd.show .who{animation:drop .7s .55s var(--ease) both}
@keyframes up{from{transform:translateY(70%);opacity:0}}
.pd.show.p1 .bl{background:linear-gradient(90deg,rgba(90,50,0,.28),transparent 30%,rgba(255,255,255,.28) 48%,transparent 70%,rgba(90,50,0,.45)),linear-gradient(180deg,#ffd75e,#d48a06);color:#5a3600;text-shadow:none;font-size:calc(var(--u)*140)}.pd.show.p1 .bl:before{background:#ffeb9e}
.pd.show.p2 .bl{background:linear-gradient(90deg,rgba(20,30,60,.25),transparent 30%,rgba(255,255,255,.4) 48%,transparent 70%,rgba(20,30,60,.45)),linear-gradient(180deg,#dfe6f1,#8593ac);color:#2b3757;text-shadow:none}.pd.show.p2 .bl:before{background:#f7faff}
.pd.show.p3 .bl{background:linear-gradient(90deg,rgba(50,20,0,.28),transparent 30%,rgba(255,235,215,.25) 48%,transparent 70%,rgba(50,20,0,.5)),linear-gradient(180deg,#eaa368,#96501d);color:#4a2204;text-shadow:none}.pd.show.p3 .bl:before{background:#ffcda1}
.pd.show.p1 .hel{width:calc(var(--u)*122);height:calc(var(--u)*99)}.pd.show.p1 .nm{font-size:calc(var(--u)*42)}
.pd.show.p1:before{content:"";position:absolute;left:50%;bottom:0;width:190%;height:150%;transform:translateX(-50%);background:conic-gradient(from 180deg at 50% 0,transparent -14deg,rgba(255,226,150,.36) 0,transparent 14deg);background:linear-gradient(180deg,rgba(255,232,170,.5),rgba(255,220,130,.05));clip-path:polygon(44% 0,56% 0,88% 100%,12% 100%);filter:blur(10px);pointer-events:none}
.pd.hid .bl{color:rgba(255,255,255,.4)}
.lb{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:0 20px}
.lb .fr{font-size:17px;padding:8px 12px;border-radius:11px;gap:12px;animation:none}

/* טלפון של החניך */
.stApp:has(.scr-play) .block-container{max-width:600px;padding:10px 14px 190px}
.stApp:has(.scr-play) [data-testid="stVerticalBlock"]{gap:12px}
.stApp:has(.scr-play) [data-testid="stMain"]{overflow-x:hidden}
.st-key-pbar{background:linear-gradient(155deg,rgba(74,93,142,.9),rgba(20,28,52,.94));box-shadow:var(--rim);border-radius:20px;padding:8px 12px 8px 8px}
.st-key-pbar [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;align-items:center;gap:10px}
.st-key-pbar [data-testid="stColumn"]{min-width:0!important;width:auto!important;flex:1 1 auto!important}
.st-key-pbar [data-testid="stColumn"]:last-child{flex:0 0 auto!important}
.st-key-pbar button[kind]{min-height:40px;padding:4px 13px;font-size:15px}
.pb{display:flex;align-items:center;gap:9px;font-size:17px}
.pb .nm{font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb .sc{font-weight:900;color:var(--gold);white-space:nowrap;margin-inline-start:auto;font-variant-numeric:tabular-nums}
.ptop{display:flex;align-items:center;gap:10px}
.ptop .qn{font-size:20px}
.gn.pq-s{margin-inline-start:auto;font-size:36px;font-weight:900;line-height:1;text-shadow:0 0 18px rgba(130,210,255,.8),0 2px 8px #000;font-variant-numeric:tabular-nums}
.gn.pq-s.low{color:#ff8391;text-shadow:0 0 20px #ff2e4c}
.stApp:has(.scr-play) .tb{margin-left:0;height:9px;margin-top:8px}
.pq{background:var(--glass);box-shadow:var(--rim);border-radius:20px;padding:20px 18px;font-size:22px;font-weight:900;line-height:1.32;text-wrap:pretty;animation:arrive .7s var(--ease) both}
.pq.e1{animation-name:arrive2}
.pk{display:inline-flex;gap:8px;align-items:center;font-size:16px;font-weight:700;color:#e3e9f5;text-shadow:0 1px 6px #000}
.pk.multi{color:var(--gold);font-weight:800}
.stApp:has(.scr-play) .stImage img{border-radius:16px;box-shadow:0 14px 28px rgba(0,0,0,.5)}
.st-key-popts [data-testid="stVerticalBlock"],.st-key-popts{gap:13px!important}
.st-key-popts [data-testid="stElementContainer"],.st-key-popts [data-testid="stCheckbox"]{width:100%!important}
.st-key-popts [data-testid="stElementContainer"]{animation:fly .55s .15s var(--ease) both}
.st-key-popts [data-testid="stElementContainer"]:nth-child(2){animation-delay:.21s}.st-key-popts [data-testid="stElementContainer"]:nth-child(3){animation-delay:.27s}.st-key-popts [data-testid="stElementContainer"]:nth-child(4){animation-delay:.33s}.st-key-popts [data-testid="stElementContainer"]:nth-child(n+5){animation-delay:.38s}
.stApp .st-key-popts button[kind="secondary"]{width:100%;min-height:66px;padding:10px 13px;border-radius:20px;background:var(--plate);color:#0f1729;box-shadow:var(--pl);justify-content:flex-start;font-size:18px;font-weight:700}
.stApp .st-key-popts button[kind="secondary"]:active{transform:translateY(4px) scale(.985);box-shadow:0 1px 0 #c3cfe2,0 8px 16px -8px rgba(0,0,0,.6);background:#dce6f6}
.st-key-popts button[kind="secondary"] *{text-align:right}
.st-key-popts button[kind="secondary"]>div,.st-key-popts button[kind="secondary"]>div>span,.st-key-popts button [data-testid="stMarkdownContainer"]{width:100%;justify-content:flex-start}
.st-key-popts button[kind="secondary"] p{display:flex;align-items:center;gap:12px;line-height:1.32}
.stApp .st-key-popts strong{display:inline-flex;align-items:center;justify-content:center;flex:none;min-width:40px;height:40px;padding:0 6px;border-radius:12px;background:linear-gradient(145deg,#34456f,#141c33);box-shadow:0 6px 12px -4px rgba(16,26,54,.6);color:#fff;font-weight:800;font-size:18px}
.st-key-popts [data-testid="stCheckbox"] label{position:relative;width:100%;min-height:58px;background:var(--plate);box-shadow:var(--pl);border-radius:19px;padding:8px 11px 8px 14px;align-items:center;gap:12px;margin:0;transition:transform .35s var(--ease),box-shadow .2s}
.st-key-popts [data-testid="stCheckbox"] label p{font-size:18px;font-weight:700;line-height:1.3;color:#0f1729;display:flex;align-items:center;gap:12px}
.st-key-popts [data-testid="stCheckbox"] label [data-testid="stWidgetLabel"],.st-key-popts [data-testid="stCheckbox"] label [data-testid="stMarkdownContainer"]{order:1;flex:1}
.st-key-popts [data-testid="stCheckbox"] label>*:not(:has(p)):not(input){order:2}
.st-key-popts [data-testid="stCheckbox"] label>div:not([data-testid]){width:28px;height:28px;border-radius:50%;background:#fff;border:2.5px solid #8b9ab8;margin:0;transition:transform .35s var(--ease)}
.st-key-popts [data-testid="stCheckbox"] label:has(input:checked)>div:not([data-testid]){background:#fff;border-color:#fff;color:#1f9d4b;transform:scale(1.1)}
.st-key-popts [data-testid="stCheckbox"] label>div:not([data-testid]) svg{width:17px;height:17px}.st-key-popts [data-testid="stCheckbox"] label:has(input:checked)>div:not([data-testid]) :is(svg,path,polyline){stroke:#22305a;color:#22305a}
.st-key-popts [data-testid="stCheckbox"] label:has(input:checked){transform:scale(1.015);background:linear-gradient(145deg,#4a5f9c,#22305a);box-shadow:inset 0 0 0 2.5px #b9d3ff,0 5px 0 #16203f,0 16px 30px -8px rgba(70,110,220,.75)}
.st-key-popts [data-testid="stCheckbox"] label:has(input:checked) p{color:#fff}
.st-key-popts [data-testid="stCheckbox"] label:has(input:checked) strong{background:linear-gradient(180deg,#fff,#c9dcf5);color:#14203c}
.st-key-popts [data-testid="stCheckbox"] label:has(input:focus-visible){outline:3px solid #ffc83a;outline-offset:3px}
.st-key-psend button,.st-key-psendtop button{min-height:60px!important;font-size:20px!important;font-weight:900!important;border-radius:17px!important}
.st-key-psend{margin-top:8px}
/* כפתור השליחה העליון נדבק לראש המסך. לא מצמידים לתחתית: סרגל הדפדפן והתג של Streamlit מכסים אותה בטלפון */
[data-testid="stElementContainer"]:has(>.st-key-psendtop),[data-testid="stLayoutWrapper"]:has(.st-key-psendtop):not(:has(.st-key-popts)),[data-testid="stEmpty"]:has(.st-key-psendtop){position:sticky!important;top:8px;z-index:40!important}
.fbk{position:relative;border-radius:26px;padding:32px 22px 28px;background:var(--glass);box-shadow:var(--rim);line-height:1.5;font-size:17px;animation:flip .7s var(--ease) both}
.fbk .i{position:relative;width:92px;height:92px;border-radius:50%;margin:0 auto 16px;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,rgba(255,255,255,.26),rgba(255,255,255,.07));box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 0 0 1px rgba(255,255,255,.2),0 16px 28px -8px rgba(0,0,0,.6)}
.fbk .i .ic{width:46px;height:46px}.fbk .i .hel{width:64px;height:52px}
.fbk.live .i:before,.fbk.live .i:after{content:"";position:absolute;inset:0;border-radius:50%;border:3px solid #9fd8ff;animation:ring 2s ease-out infinite}.fbk.live .i:after{animation-delay:1s}
.fbk .h{font-size:29px;font-weight:900;line-height:1.2}
.fbk .p{font-size:46px;font-weight:900;line-height:1.2;margin-top:6px}
.fbk .p .num{--n:var(--to);counter-reset:n var(--n);animation:count 1.1s .25s cubic-bezier(.1,.8,.2,1) both}.fbk .p .num:after{content:counter(n)}
.fbk .p small{font-size:.5em;font-weight:800}
.fbk .a{font-weight:700;margin-top:16px;text-align:right;background:var(--plate);color:#0f1729;border-radius:15px;padding:13px 15px;box-shadow:0 14px 24px -10px rgba(0,0,0,.5)}
.fbk .a span{display:block}.fbk .m{margin-top:14px}
.streak{display:inline-flex;gap:6px;align-items:center;margin-top:12px;padding:5px 14px;border-radius:99px;background:rgba(0,0,0,.3);font-weight:800}.streak .ic{color:#ffd75e}
.fbk.ok{background:linear-gradient(145deg,#1f9d4b,#0f7a3a 60%,#0a5f33);box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 24px 60px -10px rgba(50,230,120,.6)}.fbk.ok .i{background:#fff;color:#0f7a3a}
.fbk.half{background:linear-gradient(145deg,#ffd866,#f7a823 80%);color:#2c1a00;box-shadow:inset 0 1px 0 #fff2c2,0 24px 60px -10px rgba(255,180,50,.55)}.fbk.half .i{background:#2c1a00;color:#ffd866}.fbk.half .streak{background:rgba(255,255,255,.4)}
.fbk.bad{background:linear-gradient(145deg,#c9233f,#8d1029 80%);box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 24px 60px -10px rgba(230,30,60,.5)}.fbk.bad .i{background:#fff;color:#a80f28}
.stApp .fbk .a{text-align:right!important}
.st-key-askexit,.st-key-askclose{position:fixed!important;inset:0;width:100%!important;z-index:90!important;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px!important;padding:24px;background:rgba(5,8,18,.78);backdrop-filter:blur(8px)}
.st-key-askexit>*,.st-key-askclose>*{width:min(400px,100%)!important}
.stApp .ask,.stApp .ask *{text-align:center!important}
.ask b{display:block;font-size:28px;font-weight:900;line-height:1.25}.ask span{display:block;font-size:17px;line-height:1.5;color:#e3e9f5;margin:6px 0 8px}
.st-key-askexit button[kind],.st-key-askclose button[kind]{min-height:58px;font-size:19px}
.st-key-resume,.st-key-claim{background:rgba(255,255,255,.09);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2);border-radius:20px;padding:16px;gap:12px!important}
.rs{display:flex;gap:12px;align-items:center;line-height:1.35}.rs .hel{width:46px;height:38px}.rs b{display:block;font-size:19px;font-weight:800}.rs span{font-size:16px;color:var(--gold);font-weight:700}
.st-key-claim .ask b{font-size:20px}
.wait{color:#e3e9f5;font-size:16px;font-weight:700;padding:6px 10px;text-shadow:0 2px 8px #000}

@media(hover:none){.stApp .st-key-popts button[kind="secondary"]:hover:not(:active){filter:none;color:#0f1729}}
@media(hover:hover){.stApp .st-key-popts button[kind="secondary"]:hover{color:#0f1729;filter:brightness(1.03)}}
@media(max-width:700px){
.hero .c{font-size:18px!important;text-wrap:balance}
.block-container{padding:16px 14px 72px}
.stApp:has(.scr-home) .block-container{padding-top:26px}
.hero{text-align:center}.hero .mk{margin:0 auto 10px;width:78px}.hero .t{font-size:46px;text-align:center}.hero .c{margin-top:14px;text-align:center}.hero .s{display:none}
.st-key-joinbox{padding:20px 18px}.stApp:has(.scr-home) [data-testid="stHorizontalBlock"]{gap:14px}.formh{font-size:24px}.adminh .t{font-size:24px}
}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
"""


def inject_styles() -> None:
    fonts = "".join(
        f"@font-face{{font-family:'Heebo Q';font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,{_b64(f)}) format('woff2');unicode-range:{r}}}"
        for f, r in (
            ("heebo-he.woff2", "U+0590-05FF,U+200F,U+20AA,U+FB1D-FB4F"),
            ("heebo-la.woff2", "U+0020-007E,U+00A0,U+00B7,U+2013-2014,U+2022,U+200E"),
        )
    )
    st.markdown(f"<style>{fonts}{CSS}</style>".replace("\n\n", "\n"), unsafe_allow_html=True)
