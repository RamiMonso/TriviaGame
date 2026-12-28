"""שכבת העיצוב של החידון: שפת העיצוב של מצגות קורס מנהרות רכבת."""
import base64
import html
from pathlib import Path

import streamlit as st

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


# איור מנהרה לכרטיס הפתיחה
TUNNEL_SVG = """<svg class="tunnel" viewBox="0 0 600 320" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<path d="M0 320V150Q300-90 600 150V320Z" fill="#262f44"/>
<path d="M60 320V186Q300-20 540 186V320Z" fill="#1b2232"/>
<path d="M120 320V214Q300 52 480 214V320Z" fill="#141a27"/>
<path d="M196 320V240Q300 142 404 240V320Z" fill="#0d1119"/>
<path d="M270 320 292 214M330 320 308 214" stroke="#5b6578" stroke-width="5"/>
<path d="M262 306H338M272 282H328M280 260H320M286 241H314" stroke="#3a455c" stroke-width="5"/>
<path d="M60 320V292H196M540 320V292H404" stroke="#5b6578" stroke-width="4" fill="none"/>
<rect x="84" y="276" width="58" height="13" rx="6.5" fill="#76c043"/><rect x="466" y="276" width="58" height="13" rx="6.5" fill="#ffc21a"/>
<rect x="426" y="240" width="38" height="9" rx="4.5" fill="#2b9be0"/>
</svg>"""


def screen(name: str) -> None:
    """מסמן את המסך הפעיל, כדי שה-CSS יתאים רוחב וריווח לכל מסך."""
    render_html(f'<i class="scr scr-{name}"></i>')


CSS = """
:root{--ink:#151b27;--navy:#1b2232;--navy2:#262f44;--steel:#5b6578;--muted:#5f687a;--paper:#f5f3ef;--card:#fff;--line:#e2ddd3;
--red:#e1203b;--red-d:#b3152c;--ok:#2f7d1a;--ok-t:#e9f5df;--ok-l:#76c043;--warn:#8a5a00;--warn-t:#fff1cf;--bad-t:#fdeaec;
--u:calc(min(100vw,177.8vh)/1366);--f:'Heebo Q','Heebo','Segoe UI',Arial,sans-serif;--sh:0 1px 0 var(--line),0 10px 26px rgba(21,27,39,.07)}
html,body,.stApp,.stApp :not([data-testid="stIconMaterial"]):not([translate="no"]):not(svg *),[data-baseweb="popover"] *{font-family:var(--f)}
.stApp [data-testid="stMarkdownContainer"]{margin-bottom:0}
.stApp .stMarkdown,.stApp .stMarkdown>[data-testid="stMarkdownContainer"],.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>div{text-align:right;direction:rtl}
.stApp [data-testid="stExpander"] .stMarkdown p{margin-bottom:.4em}
.stApp{background:var(--paper);color:var(--navy);direction:rtl;text-align:right}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stStatusWidget"],[data-testid="stDecoration"]{display:none!important}
[data-testid="stElementContainer"]:has(style),[data-testid="stElementContainer"]:has(>[data-testid="stMarkdown"] .scr){display:none}
.block-container{max-width:1180px;padding:28px 24px 64px}
.stApp [data-testid="stElementContainer"][data-stale="true"],.stApp [data-stale="true"]{opacity:1!important}
.ic{width:1.2em;height:1.2em;flex:none;vertical-align:-.22em}
.logo{width:56px;height:56px;border-radius:50%;object-fit:contain;background:#fff;flex:none}
[data-testid="stMarkdownContainer"] p{margin:0}
.stApp h1,.stApp h2,.stApp h3{padding:0;color:var(--navy);letter-spacing:0}

/* כפתורים */
.stApp button[kind],.stApp .stDownloadButton button{border-radius:12px;min-height:48px;padding:10px 18px;font-weight:700;font-size:17px;line-height:1.35;transition:background .15s,border-color .15s,transform .1s}
.stApp button[kind] [data-testid="stMarkdownContainer"],.stApp button[kind] [data-testid="stMarkdownContainer"] p{font-size:inherit;font-weight:inherit;margin:0}
.stApp button[kind="secondary"]{background:#fff;border:1.5px solid #cfc9bd;color:var(--navy)}
.stApp button[kind="secondary"]:hover{border-color:var(--navy);color:var(--navy);background:#fff}
.stApp button[kind="primary"]{background:var(--red);border:1.5px solid var(--red);color:#fff}
.stApp button[kind="primary"]:hover{background:var(--red-d);border-color:var(--red-d);color:#fff}
.stApp button[kind]:active{transform:translateY(1px)}
.stApp button[kind]:focus-visible{outline:3px solid #2b9be0;outline-offset:2px;box-shadow:none}
.stApp button[kind]:disabled{background:#e9e5dc;border-color:#e9e5dc;color:#7d7768;transform:none}

/* שדות */
[data-testid="stWidgetLabel"] p{font-size:16px;font-weight:700;color:var(--navy)}
.stApp [data-baseweb="input"],.stApp [data-baseweb="base-input"],.stApp [data-baseweb="textarea"],.stApp [data-baseweb="select"]>div,.stApp [data-testid="stNumberInputContainer"]{background:#fff;border-color:#cfc9bd;border-radius:12px}
.stApp [data-baseweb="input"]:focus-within,.stApp [data-baseweb="textarea"]:focus-within{border-color:var(--navy)}
.stApp input,.stApp textarea{direction:rtl;text-align:right;color:var(--ink);font-size:17px}
.stApp input::placeholder,.stApp textarea::placeholder{color:#7b8293;opacity:1}
[data-testid="stTextInput"] input{min-height:48px}
[data-testid="InputInstructions"]{display:none}
[data-testid="stExpander"] details{background:#fff;border:1px solid var(--line);border-radius:14px}
[data-testid="stExpander"] summary p{font-weight:700;font-size:16px}
[data-testid="stAlert"]{direction:rtl}
.stApp [data-baseweb="tab-list"]{gap:6px;border-bottom:2px solid var(--line)}
.stApp [data-baseweb="tab"]{padding:10px 16px;height:auto}
.stApp [role="tab"] [data-testid="stMarkdownContainer"] p{font-size:18px;font-weight:700}

/* פתיחה */
.stApp:has(.scr-home) .block-container{max-width:1080px;padding-top:max(28px,8vh)}
.hero{position:relative;overflow:hidden;background:var(--navy);color:#fff;border-radius:22px;min-height:520px;padding:40px 40px 0}
.hero .tunnel{position:absolute;inset:auto 0 0 0;width:100%;height:58%}
.hero>div{position:relative;z-index:1}
.hero .k{font-size:18px;font-weight:700;color:#ff98a5}
.hero .t{font-size:52px;font-weight:900;line-height:1.05;margin-top:8px;text-wrap:balance}
.hero .u{width:110px;height:5px;background:var(--red);margin:20px 0 18px}
.hero .s{font-size:19px;line-height:1.5;color:#dfe4ee;max-width:24em}
.formh{font-size:30px;font-weight:800;color:var(--navy);line-height:1.2}
.forms{font-size:17px;color:var(--muted);margin-top:4px}
.st-key-joinbox{padding:8px 8px 0}
.st-key-joinbox [data-testid="stTextInput"] input{min-height:58px;font-size:21px;font-weight:600}
.st-key-joinbox button[kind="primary"]{min-height:60px;font-size:20px}

/* ניהול */
.adminh{display:flex;align-items:center;gap:14px}
.adminh .t{font-size:32px;font-weight:800;line-height:1.2}
[class*="st-key-quizrow_"]{background:#fff;border-radius:16px;padding:20px 22px;box-shadow:var(--sh)}
.qr-t{font-size:22px;font-weight:800;line-height:1.3}
.qr-d{font-size:16px;color:var(--muted);margin-top:2px}
.qr-m{font-size:16px;font-weight:600;color:var(--steel);margin-top:8px}
.sech{font-size:25px;font-weight:800;line-height:1.3;margin-top:10px}
.olist{display:grid;gap:6px;margin:4px 0 8px}
.olist div{display:flex;gap:10px;align-items:baseline;padding:7px 12px;border-radius:10px;background:var(--paper);font-size:16px}
.olist div.c{background:var(--ok-t);color:#235f12;font-weight:700}
.olist b{min-width:1.6em}
.olist .ic{margin-inline-start:auto;align-self:center}
.fullq{font-size:18px;font-weight:700;line-height:1.45}

/* מסך מנחה: כל המידות נגזרות מ---u, ולכן המסך כולו נכנס במקרן */
.stApp:has(.scr-host) .block-container{max-width:none;padding:calc(var(--u)*18) calc(var(--u)*36) calc(var(--u)*18)}
.stApp:has(.scr-host) [data-testid="stVerticalBlock"]{gap:calc(var(--u)*13)}
.st-key-hostbar{background:var(--navy);border-radius:calc(var(--u)*16);padding:calc(var(--u)*11) calc(var(--u)*20)}
.st-key-hostbar [data-testid="stHorizontalBlock"]{align-items:center;gap:calc(var(--u)*14)}
.st-key-hostbar button[kind]{min-height:calc(var(--u)*46);font-size:max(14px,calc(var(--u)*18));padding:calc(var(--u)*6) calc(var(--u)*14);white-space:nowrap}
.st-key-hostbar button[kind="secondary"]{background:transparent;border-color:#6d778c;color:#fff}
.st-key-hostbar button[kind="secondary"]:hover{background:var(--navy2);border-color:#fff;color:#fff}
.st-key-hostbar button[kind]:disabled{background:var(--navy2);border-color:var(--navy2);color:#b4bccb}
.hb{display:flex;align-items:center;gap:calc(var(--u)*22);color:#fff;font-size:max(14px,calc(var(--u)*19));min-width:0}
.hb .logo{width:calc(var(--u)*48);height:calc(var(--u)*48)}
.hb .n{font-weight:800;font-size:max(15px,calc(var(--u)*22));white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hb .m{color:#cdd4e0;font-weight:500;white-space:nowrap}.hb .m b{color:#fff;font-weight:800}

.qtop{display:flex;align-items:center;gap:calc(var(--u)*20)}
.qn{font-size:max(17px,calc(var(--u)*27));font-weight:800}.qn small{font-size:.72em;font-weight:600;color:var(--muted)}
.qk{display:inline-flex;align-items:center;gap:.45em;font-size:max(14px,calc(var(--u)*20));font-weight:700;color:var(--navy);padding:.28em .8em;border-radius:99px;background:#e8e3d8}
.qk.multi{background:var(--navy);color:#fff}
.qa{margin-inline-start:auto;font-size:max(14px,calc(var(--u)*21));font-weight:600;color:var(--steel);display:flex;gap:.4em;align-items:center}.qa b{color:var(--navy);font-weight:800}
.qs{font-size:max(26px,calc(var(--u)*50));font-weight:900;line-height:1;min-width:1.7em;text-align:left;font-variant-numeric:tabular-nums}
.qs.low{color:var(--red)}
.tb{height:max(8px,calc(var(--u)*11));border-radius:99px;background:#dfd9cd;overflow:hidden;margin-top:calc(var(--u)*9)}
.tb i{display:block;height:100%;border-radius:99px;background:var(--navy);transition:width 1s linear}
.tb i.low{background:var(--red)}
.hq{background:var(--navy);color:#fff;border-radius:calc(var(--u)*18);padding:calc(var(--u)*22) calc(var(--u)*32);font-size:calc(var(--u)*37);font-weight:800;line-height:1.25;text-align:center;text-wrap:balance}
.hq.long{font-size:calc(var(--u)*30)}
.hwrap{display:grid;gap:calc(var(--u)*13);height:calc(100vh - var(--u)*212);grid-template-rows:auto minmax(0,1fr)}
.hbody{display:grid;gap:calc(var(--u)*16);min-height:0}
.hbody.img{grid-template-columns:minmax(0,1fr) minmax(0,.8fr)}
.hbody .pic{min-height:0;display:flex;align-items:center;justify-content:center}
.hbody .pic img{max-width:100%;max-height:100%;object-fit:contain;border-radius:calc(var(--u)*14)}
.ho{display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));grid-auto-rows:minmax(0,1fr);gap:calc(var(--u)*13);min-height:0;max-height:calc(var(--rows)*var(--u)*205)}
.ho .o{background:#fff;border-radius:calc(var(--u)*15);box-shadow:var(--sh);display:flex;align-items:center;gap:calc(var(--u)*16);padding:calc(var(--u)*8) calc(var(--u)*20);font-size:calc(var(--u)*var(--s));font-weight:700;line-height:1.28;min-width:0}
.lt{display:inline-flex;align-items:center;justify-content:center;flex:none;min-width:1.75em;height:1.75em;padding:0 .25em;border-radius:.42em;background:var(--navy);color:#fff;font-weight:800;font-size:max(.92em,15px)}

.lob{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:calc(var(--u)*24);background:#fff;border-radius:calc(var(--u)*20);box-shadow:var(--sh);padding:calc(var(--u)*30) calc(var(--u)*38);align-items:center}
.lob .h{font-size:calc(var(--u)*30);font-weight:700;line-height:1.3}
.lob .url{direction:ltr;text-align:right;font-size:calc(var(--u)*27);font-weight:800;color:var(--red-d);margin-top:calc(var(--u)*6)}
.room-code-digits{direction:ltr;display:inline-block;font-size:calc(var(--u)*158);font-weight:900;line-height:1.05;letter-spacing:.06em;color:var(--navy);font-variant-numeric:tabular-nums}
.lob .qrb{text-align:center;font-size:calc(var(--u)*21);font-weight:700}
.lob .qrb img{display:block;width:calc(var(--u)*262);height:calc(var(--u)*262);image-rendering:pixelated;margin-bottom:calc(var(--u)*6)}
.plh{font-size:calc(var(--u)*26);font-weight:800;margin:calc(var(--u)*6) 0 calc(var(--u)*12)}
.pls{display:flex;flex-wrap:wrap;gap:calc(var(--u)*11)}
.pls span{background:var(--navy);color:#fff;border-radius:99px;padding:.3em 1em;font-size:calc(var(--u)*23);font-weight:700}
.pls em{font-style:normal;font-size:calc(var(--u)*23);color:var(--muted)}

.res{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);gap:calc(var(--u)*18);align-items:start}
.pan{background:#fff;border-radius:calc(var(--u)*18);box-shadow:var(--sh);padding:calc(var(--u)*20) calc(var(--u)*24)}
.pan h3{font-size:calc(var(--u)*25);font-weight:800;margin:0 0 calc(var(--u)*13);display:flex;gap:.4em;align-items:center}
.pan h3 small{font-size:.72em;font-weight:600;color:var(--muted)}
.dist{display:grid;gap:calc(var(--u)*var(--g)) calc(var(--u)*22);grid-template-columns:repeat(var(--c),minmax(0,1fr))}
.dr .l{display:flex;align-items:center;gap:calc(var(--u)*11);font-size:calc(var(--u)*var(--s));font-weight:600;line-height:1.25;color:var(--steel)}
.dr .l .v{margin-inline-start:auto;font-weight:800;white-space:nowrap;font-variant-numeric:tabular-nums}
.dr .lt{background:#d9d4c8;color:var(--navy)}
.dr .b{height:calc(var(--u)*var(--h));background:#ece8df;border-radius:99px;margin-top:calc(var(--u)*5);overflow:hidden}
.dr .b i{display:block;height:100%;background:#a7adb9;border-radius:99px}
.dr.c .l{color:#235f12;font-weight:800}.dr.c .lt{background:var(--ok);color:#fff}.dr.c .b i{background:var(--ok)}
.fr{display:flex;align-items:center;gap:calc(var(--u)*12);padding:calc(var(--u)*11) 0;border-top:1px solid var(--line);font-size:calc(var(--u)*22);font-weight:700}
.fr:first-of-type{border-top:0}
.fr .r{width:1.6em;height:1.6em;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:.85em;font-weight:800;flex:none}
.fr .r.r1{background:#ffc21a;color:var(--navy)}
.fr .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fr .p{margin-inline-start:auto;text-align:left;white-space:nowrap;font-weight:800}
.fr .p small{display:block;font-weight:500;color:var(--muted);font-size:.74em}
.none{font-size:calc(var(--u)*21);color:var(--muted);line-height:1.5}

.podt{text-align:center;font-size:calc(var(--u)*52);font-weight:900;margin-top:calc(var(--u)*6)}
.pods{text-align:center;font-size:calc(var(--u)*23);color:var(--muted)}
.pod{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--u)*14);width:calc(var(--u)*930);max-width:100%;margin:calc(var(--u)*16) auto 0;align-items:end}
.pd{text-align:center}
.pd .nm{font-size:calc(var(--u)*34);font-weight:800;line-height:1.2;overflow-wrap:anywhere}
.pd .sc{font-size:calc(var(--u)*23);font-weight:700;color:var(--steel);margin:calc(var(--u)*3) 0 calc(var(--u)*10)}
.pd .bl{border-radius:calc(var(--u)*14) calc(var(--u)*14) 0 0;display:flex;align-items:center;justify-content:center;font-size:calc(var(--u)*92);font-weight:900;color:#fff;background:var(--navy)}
.pd.p1 .bl{height:calc(var(--u)*290);background:#ffc21a;color:var(--navy);font-size:calc(var(--u)*128)}
.pd.p2 .bl{height:calc(var(--u)*205)}.pd.p3 .bl{height:calc(var(--u)*150);background:var(--steel)}
.pd.p1 .nm{font-size:calc(var(--u)*42);font-weight:900}
.pd.hid .bl{background:#dfd9cd;color:#b6af9f}.pd .nm:empty:before,.pd .sc:empty:before{content:"\\00a0"}
.pd.show .nm,.pd.show .sc{animation:rise .5s cubic-bezier(.2,1,.4,1) both}
@keyframes rise{from{opacity:0;transform:translateY(24px)}}
.lb{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:0 28px}
.lb .fr{font-size:17px;padding:9px 0;border-top:0;border-bottom:1px solid var(--line);gap:12px}

/* טלפון של החניך */
.stApp:has(.scr-play) .block-container{max-width:600px;padding:12px 14px 96px}
.stApp:has(.scr-play) [data-testid="stVerticalBlock"]{gap:12px}
.st-key-pbar [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;align-items:center;gap:10px}
.st-key-pbar [data-testid="stColumn"]{min-width:0!important;width:auto!important;flex:1 1 auto!important}
.st-key-pbar [data-testid="stColumn"]:last-child{flex:0 0 auto!important}
.st-key-pbar button[kind]{min-height:40px;padding:4px 12px;font-size:15px;background:transparent;border-color:#cfc9bd}
.pb{display:flex;align-items:center;gap:10px;font-size:17px}
.pb .nm{font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb .sc{font-weight:700;color:var(--steel);white-space:nowrap;margin-inline-start:auto;font-variant-numeric:tabular-nums}
.ptop{display:flex;align-items:center;gap:10px}
.ptop .qn{font-size:18px}.ptop .qs{font-size:32px;margin-inline-start:auto}
.pq{background:var(--navy);color:#fff;border-radius:16px;padding:18px;font-size:21px;font-weight:800;line-height:1.35;text-wrap:pretty}
.pk{display:flex;gap:8px;align-items:center;font-size:16px;font-weight:600;color:var(--steel)}
.pk.multi{color:var(--navy);font-weight:800}
.stApp:has(.scr-play) .stImage img{border-radius:14px}
.st-key-popts [data-testid="stVerticalBlock"],.st-key-popts{gap:9px!important}
.st-key-popts button[kind="secondary"]{width:100%;min-height:62px;padding:9px 12px;border-radius:14px;border:1.5px solid #d8d2c6;box-shadow:0 1px 0 var(--line);justify-content:flex-start;text-align:right;font-size:17.5px;font-weight:600}
.st-key-popts button[kind="secondary"] *{text-align:right}
.st-key-popts button[kind="secondary"]>div,.st-key-popts button[kind="secondary"]>div>span,.st-key-popts button [data-testid="stMarkdownContainer"]{width:100%;justify-content:flex-start}
.st-key-popts button[kind="secondary"] p{display:flex;align-items:center;gap:12px;line-height:1.35}
.stApp .st-key-popts button strong{display:inline-flex;align-items:center;justify-content:center;flex:none;min-width:36px;height:36px;padding:0 6px;border-radius:10px;background:var(--navy);color:#fff;font-weight:800;font-size:17px}
.st-key-popts button[kind="secondary"]:active{background:#e6eaf2;border-color:var(--navy)}
.st-key-popts [data-testid="stElementContainer"],.st-key-popts [data-testid="stCheckbox"]{width:100%!important}
.st-key-popts [data-testid="stCheckbox"] label{width:100%;min-height:54px;background:#fff;border:1.5px solid #d8d2c6;border-radius:14px;padding:8px 14px;align-items:center;gap:12px;margin:0}
.st-key-popts [data-testid="stCheckbox"] label:has(input:checked){border-color:var(--navy);background:#e6eaf2;box-shadow:inset 0 0 0 1px var(--navy)}
.st-key-popts [data-testid="stCheckbox"] label p{font-size:17px;font-weight:600;line-height:1.35}
.st-key-popts [data-testid="stCheckbox"] strong{background:none;color:var(--navy);min-width:0;height:auto;padding:0;margin-inline-end:8px}
.st-key-psend{position:fixed!important;bottom:0;left:0;right:0;width:100%!important;padding:10px max(14px,calc(50vw - 286px)) 52px;background:var(--paper);border-top:1px solid var(--line);z-index:50}
.stApp:has(.st-key-psend) .block-container{padding-bottom:150px}
.st-key-psend button{min-height:58px;font-size:19px;border-radius:14px}
.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>.fbk,.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>.wait,.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>.podt,.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>.pods,.stApp .stMarkdown>[data-testid="stMarkdownContainer"]>.hq{text-align:center}
.fbk{border-radius:20px;padding:30px 22px;text-align:center;background:#fff;box-shadow:var(--sh);line-height:1.5;font-size:17px}
.fbk .i{width:68px;height:68px;border-radius:50%;margin:0 auto 14px;display:flex;align-items:center;justify-content:center;background:var(--navy);color:#fff}
.fbk .i .ic{width:36px;height:36px}
.fbk .h{font-size:27px;font-weight:900;line-height:1.25}
.fbk .p{font-size:34px;font-weight:900;line-height:1.3;margin-top:4px}
.fbk .a{font-weight:700;margin-top:12px;text-align:right;background:#fff;color:var(--navy);border-radius:12px;padding:12px 14px}
.fbk .a span{display:block}.fbk .m{margin-top:12px}
.fbk.ok{background:var(--ok);color:#fff}.fbk.ok .i{background:#fff;color:var(--ok)}
.fbk.half{background:#ffc21a}.fbk.half .i{background:var(--navy);color:#ffc21a}
.fbk.bad{background:var(--red-d);color:#fff}.fbk.bad .i{background:#fff;color:var(--red-d)}
.wait{text-align:center;color:var(--steel);font-size:16px;font-weight:600;padding:4px 10px}

@media(hover:none){.stApp .st-key-popts button[kind="secondary"]:hover:not(:active){border-color:#d8d2c6;background:#fff}}
@media(max-width:700px){
.block-container{padding:16px 14px 72px}
.stApp:has(.scr-home) .block-container{padding-top:14px}
.hero{min-height:0;padding:24px 22px 96px;border-radius:18px}.hero .t{font-size:33px}.hero .u{margin:14px 0 12px;width:80px;height:4px}.hero .s{font-size:16.5px}
.hero .tunnel{height:104px}.st-key-joinbox{padding:0}.stApp:has(.scr-home) [data-testid="stHorizontalBlock"]{gap:20px}.formh{font-size:24px}
.adminh .t{font-size:24px}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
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
