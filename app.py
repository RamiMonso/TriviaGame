import base64
import html
import io
import json
import time
import uuid
from typing import Optional
from urllib.parse import urlsplit

import qrcode
from PIL import Image
import streamlit as st
from streamlit import config as st_config

from game_manager import (
    QUESTION_TYPES,
    compute_question_results,
    get_game_store,
    get_leaderboard,
)
from styles import FLAME, emblem, esc, helmet, icon, inject_styles, logo_html, md_escape, render_html, render_stage, screen

st.set_page_config(
    page_title="QuizGlass | חידון אינטראקטיבי לקורס",
    page_icon=":material/quiz:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# גם כאן ולא רק ב-config.toml, כדי שההגדרה תחול בלי לאתחל את השרת
try:
    st_config.set_option("runner.postScriptGC", False)
except Exception:
    pass

inject_styles()
store = get_game_store()

HEBREW_LETTERS = ["א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט", "י", "יא", "יב", "יג", "יד", "טו", "טז"]


def get_option_letter(idx: int) -> str:
    return HEBREW_LETTERS[idx] if 0 <= idx < len(HEBREW_LETTERS) else str(idx + 1)


def question_type_label(q_type: str, is_player: bool = False) -> str:
    """שורת ההנחיה לסוג השאלה, עם אייקון."""
    if q_type == "multi_select":
        text = "בחירה מרובה: סמנו את כל התשובות הנכונות" if is_player else "בחירה מרובה: יש יותר מתשובה נכונה אחת"
        return f'{icon("multi")}{text}'
    if q_type == "true_false":
        return f'{icon("tf")}נכון או לא נכון'
    return f'{icon("single")}תשובה אחת נכונה'


def get_secret(key: str, default: str = "") -> str:
    try:
        return str(st.secrets.get(key, default))
    except Exception:
        return default


ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD", "1234")
DEFAULT_APP_URL = get_secret("APP_URL", "")


def init_session_state() -> None:
    defaults = {
        "role": None,  # None | "admin" | "player"
        "host_room_code": None,
        "player_room_code": None,
        "player_id": None,
        "editing_quiz": None,
        "edit_q_index": None,
        "app_url_input": DEFAULT_APP_URL or detect_app_url(),
        "q_reset_counter": 0,
        "quiz_edit_version": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def restore_from_query_params() -> None:
    qp = st.query_params
    room_param = qp.get("room", "")
    pid_param = qp.get("pid", "")

    if room_param and pid_param and st.session_state["role"] is None:
        snap = store.get_room_snapshot(str(room_param))
        if snap and str(pid_param) in snap["players"]:
            st.session_state["role"] = "player"
            st.session_state["player_room_code"] = str(room_param)
            st.session_state["player_id"] = str(pid_param)


def enter_game(code: str, pid: str) -> None:
    """מכניס את המשתתף לחדר, גם בהצטרפות וגם בחזרה, ושומר את הזיהוי בכתובת."""
    st.session_state["role"] = "player"
    st.session_state["player_room_code"] = code
    st.session_state["player_id"] = pid
    st.session_state["confirm_exit"] = False
    st.session_state["claim"] = None
    st.query_params.from_dict({"room": code, "pid": pid})


def find_resume() -> Optional[tuple[str, dict, dict]]:
    """משחק פעיל שהמשתתף יצא ממנו: לפי הביקור הנוכחי, ואם נפתח דף חדש לפי העוגייה."""
    saved = [st.session_state.get("resume")]
    try:
        saved.append(tuple(str(st.context.cookies.get("trivia_player", "")).split(".", 1)))
    except Exception:
        pass
    for item in saved:
        if item and len(item) == 2:
            room = store.get_room_snapshot(item[0])
            if room and item[1] in room["players"]:
                return item[0], room, room["players"][item[1]]
    return None


def make_qr_uri(url: str) -> str:
    qr = qrcode.QRCode(version=None, box_size=10, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1b2232", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def detect_app_url() -> str:
    """כתובת האפליקציה כפי שהדפדפן מכיר אותה, כדי שקוד ה-QR יופיע בלי הקלדה."""
    try:
        parts = urlsplit(st.context.url or "")
        return f"{parts.scheme}://{parts.netloc}" if parts.netloc else ""
    except Exception:
        return ""


def uploaded_image_to_data_uri(uploaded_file) -> Optional[str]:
    if uploaded_file is None:
        return None
    try:
        img = Image.open(uploaded_file)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        max_w = 900
        if img.width > max_w:
            ratio = max_w / float(img.width)
            img = img.resize((max_w, int(img.height * ratio)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=82)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except Exception:
        return None


def timer_parts(remaining: float, duration: int, gauge: bool = False) -> tuple[str, str]:
    """מחזיר את השעון ואת פס הזמן כ-HTML. במקרן השעון הוא מד לחץ, כמו במערכת נשימה."""
    pct = max(0.0, min(100.0, (remaining / max(1, duration)) * 100.0))
    secs = int(remaining + 0.99) if remaining > 0 else 0
    low = "low" if pct <= 22 else ""
    bar = f'<div class="tb"><i class="{low}" style="width:{pct:.1f}%"></i></div>'
    if not gauge:
        return f'<span class="gn pq-s {low}" aria-label="זמן שנותר בשניות">{secs}</span>', bar

    ring, tint = 326.7, ("#ff5a68", "#e1203b") if low else ("#fff1cf", "#ff8a3c")
    dial = f"""<svg viewBox="0 0 120 120" aria-hidden="true"><defs><linearGradient id="gT" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{tint[0]}"/><stop offset="1" stop-color="{tint[1]}"/></linearGradient></defs>
    <circle cx="60" cy="60" r="52" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="9"/>
    <circle class="arc" cx="60" cy="60" r="52" fill="none" stroke="url(#gT)" stroke-width="9" stroke-linecap="round" transform="rotate(-90 60 60)" stroke-dasharray="{ring}" style="stroke-dashoffset:{ring * (1 - pct / 100):.1f}"/>
    <g class="tip" style="transform:rotate({3.6 * pct:.1f}deg)"><g transform="translate(60 9) scale(.42) translate(-60 -74)"><path d="{FLAME}" fill="{"#ff3b4e" if low else "#ff7a2a"}"/><path d="M60 52c8 8 12 14 10 22-2 9-18 9-20 0-1-6 6-10 10-22z" fill="#ffe7a8"/></g></g></svg>"""
    return f'<div class="gauge {low}">{dial}<span class="gn" aria-label="זמן שנותר בשניות">{secs}</span></div>', bar


def answer_leds(answered: int, total: int) -> str:
    """נורית לכל משתתף, נדלקת כשהוא עונה. בקבוצה גדולה כל נורית מייצגת כמה משתתפים."""
    cells = min(total, 24)
    lit = round(answered * cells / total) if total else 0
    return '<span class="leds">' + "".join(f'<i class="led {"on" if k < lit else ""}"></i>' for k in range(cells)) + "</span>"


def options_layout(opts: list[str]) -> tuple[int, int, int]:
    """עמודות, שורות וגודל גופן לכרטיסי התשובות, לפי כמות התשובות ואורכן."""
    n, longest = len(opts), max((len(o) for o in opts), default=0)
    if n <= 6:
        cols = 2
        size = 33 if longest <= 34 else 27 if longest <= 85 else 23
        if n > 4:
            size = min(size, 27)
    elif n <= 9:
        cols, size = 3, 26 if longest <= 30 else 21
    else:
        cols, size = 4, 24 if longest <= 24 else 19
    return cols, -(-n // cols), size


# ==========================================
# מסך בית (כניסת שחקן / כניסת מנהל)
# ==========================================
def render_home() -> None:
    screen("home")
    prefill_code = str(st.query_params.get("room", "")).strip()

    col_hero, col_form = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    with col_hero:
        render_html(f"""
        <div class="hero">{logo_html() or emblem()}
            <div class="t">חידון המנהרה</div>
            <div class="c">שיעור סיכום בקורס כיבוי וחילוץ במנהרות רכבת</div>
            <div class="s">הזינו את קוד החדר ושמכם כדי להצטרף למשחק ישירות מהנייד!</div>
        </div>
        """)

    with col_form:
        with st.container(key="joinbox"):
            resume = find_resume()
            if resume:
                r_code, r_room, r_player = resume
                with st.container(key="resume"):
                    render_html(f"""
                    <div class="rs">{helmet(r_player["name"])}<div><b>{esc(r_player["name"])}, המקום שלך שמור</b>
                    <span>חדר {esc(r_code)}, {r_player["score"]:,} נקודות</span></div></div>
                    """)
                    if st.button("חזרה למשחק", type="primary", width="stretch", key="btn_resume"):
                        enter_game(r_code, r_player["id"])
                        st.rerun()
            render_html("""
            <div class="formh">הצטרפות למשחק</div>
            <div class="forms">הקוד מופיע על המסך הראשי</div>
            """)
            join_code = st.text_input(
                "קוד החדר (4 ספרות)",
                value=prefill_code,
                placeholder="למשל 4821",
                key="home_join_code",
            )
            join_name = st.text_input(
                "השם שלך (יוצג על המסך הראשי)",
                placeholder="למשל נועה לוי",
                key="home_join_name",
            )
            if st.button("הצטרף למשחק", type="secondary" if resume else "primary", width="stretch", key="btn_join_game"):
                st.session_state["claim"] = None
                ok, msg, pid = store.join_room(join_code, join_name)
                if ok and pid:
                    enter_game(join_code.strip(), pid)
                    st.rerun()
                away = store.find_away_player(join_code, join_name)
                if away:
                    st.session_state["claim"] = (join_code.strip(), away, " ".join(join_name.split()))
                else:
                    st.error(msg)

            # אותו שם כבר בחדר והמסך שלו סגור: כנראה אותו אדם שחוזר, גם מטלפון אחר
            claim = st.session_state.get("claim")
            if claim:
                with st.container(key="claim"):
                    render_html(f'<div class="ask"><b>{esc(claim[2])} כבר במשחק. זה אתה?</b></div>')
                    if st.button("כן, להחזיר אותי למשחק", type="primary", width="stretch", key="btn_claim_yes"):
                        ok, msg, pid = store.join_room(claim[0], claim[2], existing_pid=claim[1])
                        if ok and pid:
                            enter_game(claim[0], pid)
                            st.rerun()
                        st.error(msg)
                    if st.button("לא, אבחר שם אחר", width="stretch", key="btn_claim_no"):
                        st.session_state["claim"] = None
                        st.rerun()

            with st.expander("כניסת מנהל / מנחה", expanded=False, icon=":material/lock:"):
                pwd = st.text_input("סיסמת מנהל", type="password", key="home_admin_pwd")
                if st.button("כניסה לאזור המנהל", type="secondary", width="stretch", key="btn_admin_login"):
                    if pwd == ADMIN_PASSWORD:
                        st.session_state["role"] = "admin"
                        st.rerun()
                    else:
                        st.error("סיסמת מנהל שגויה.")


# ==========================================
# מסך מנהל: עורך השאלונים
# ==========================================
def start_editing_quiz(quiz: Optional[dict]) -> None:
    if quiz is None:
        st.session_state["editing_quiz"] = {
            "id": f"quiz-{uuid.uuid4().hex[:8]}",
            "title": "שאלון חדש לקורס",
            "description": "",
            "global_time": 20,
            "questions": [],
        }
    else:
        st.session_state["editing_quiz"] = json.loads(json.dumps(quiz))
    st.session_state["edit_q_index"] = None
    st.session_state["q_reset_counter"] += 1
    st.session_state["quiz_edit_version"] = st.session_state.get("quiz_edit_version", 0) + 1


def render_quiz_editor() -> None:
    quizzes = store.list_quizzes()

    col_sel, col_new, col_up = st.columns([2, 1, 1.5], gap="medium")
    with col_sel:
        quiz_options = {q["id"]: f"{q['title']} ({len(q['questions'])} שאלות)" for q in quizzes}
        if quiz_options:
            selected_id = st.selectbox(
                "בחר שאלון קיים לעריכה",
                options=list(quiz_options.keys()),
                format_func=lambda k: quiz_options[k],
                key="editor_select_quiz",
            )
            if st.button("טען שאלון לעריכה", icon=":material/edit:", width="stretch", key="btn_load_edit"):
                start_editing_quiz(store.get_quiz(selected_id))
                st.rerun()

    with col_new:
        st.write("")
        st.write("")
        if st.button("צור שאלון חדש", icon=":material/add:", type="primary", width="stretch", key="btn_new_quiz"):
            start_editing_quiz(None)
            st.rerun()

    with col_up:
        uploaded_json = st.file_uploader(
            "ייבוא שאלון (JSON)",
            type=["json"],
            key="upload_quiz_json",
        )
        if uploaded_json is not None:
            if st.button("טען קובץ JSON", icon=":material/upload:", width="stretch", key="btn_import_json"):
                ok, msg, imported = store.import_quiz_json(uploaded_json.getvalue())
                if ok and imported:
                    st.success(msg)
                    start_editing_quiz(imported)
                    st.rerun()
                else:
                    st.error(msg)

    if st.session_state["editing_quiz"] is None and quizzes:
        start_editing_quiz(quizzes[0])

    eq = st.session_state["editing_quiz"]
    if eq is None:
        return

    st.divider()
    render_html(f'<div class="sech">עריכת שאלון: {esc(eq["title"])}</div>')

    eq_key_suffix = f"{eq['id']}_{st.session_state.get('quiz_edit_version', 0)}"
    c1, c2 = st.columns([2, 1], gap="medium")
    with c1:
        eq["title"] = st.text_input("שם השאלון", value=eq["title"], key=f"eq_title_{eq_key_suffix}")
        eq["description"] = st.text_input("תיאור קצר", value=eq.get("description", ""), key=f"eq_desc_{eq_key_suffix}")
    with c2:
        eq["global_time"] = int(
            st.number_input(
                "זמן ברירת מחדל גלובלי לשאלה (שניות)",
                min_value=5,
                max_value=180,
                value=int(eq.get("global_time", 20)),
                step=5,
                key=f"eq_global_time_{eq_key_suffix}",
            )
        )

    save_col1, save_col2, save_col3 = st.columns([1.2, 1.4, 1], gap="medium")
    with save_col1:
        if st.button("שמור שאלון במערכת", icon=":material/save:", type="primary", width="stretch", key="btn_save_quiz"):
            if not eq["title"].strip():
                st.error("יש להזין שם לשאלון.")
            else:
                saved = store.save_quiz(eq)
                st.session_state["editing_quiz"] = saved
                st.success("השאלון נשמר בהצלחה!")
    with save_col2:
        json_bytes = json.dumps(eq, ensure_ascii=False, indent=2).encode("utf-8")
        st.download_button(
            "הורד שאלון כקובץ JSON (לגיבוי/GitHub)",
            icon=":material/download:",
            data=json_bytes,
            file_name=f"{eq['id']}.json",
            mime="application/json",
            width="stretch",
            key="btn_download_quiz",
        )
    with save_col3:
        if len(quizzes) > 1 and st.button("מחק שאלון", icon=":material/delete:", width="stretch", key="btn_delete_quiz"):
            store.delete_quiz(eq["id"])
            st.session_state["editing_quiz"] = None
            st.rerun()

    render_html('<div class="sech">השאלות בשאלון</div>')
    if not eq["questions"]:
        st.info("עדיין אין שאלות בשאלון הזה. הוסף שאלה ראשונה למטה!")
    else:
        for idx, q in enumerate(eq["questions"]):
            type_label = QUESTION_TYPES.get(q["type"], q["type"])
            time_label = f"{q['time_limit']} שנ' (מותאם)" if q.get("time_limit") else f"{eq['global_time']} שנ' (גלובלי)"
            with st.expander(f"**{idx + 1}.** {md_escape(q['text'][:90])}", expanded=False):
                opts_html = "".join(
                    f'<div class="{"c" if oi in q["correct_indices"] else ""}"><b>{get_option_letter(oi)}</b>'
                    f'<span>{esc(opt)}</span>{icon("check") if oi in q["correct_indices"] else ""}</div>'
                    for oi, opt in enumerate(q["options"])
                )
                render_html(f"""
                <div class="fullq">{esc(q['text'])}</div>
                <div class="qr-m">{esc(type_label)}, {esc(time_label)}</div>
                <div class="olist">{opts_html}</div>
                """)

                b1, b2, b3, b4 = st.columns(4)
                with b1:
                    if st.button("ערוך", icon=":material/edit:", key=f"q_edit_{idx}", width="stretch"):
                        st.session_state["edit_q_index"] = idx
                        st.session_state["q_reset_counter"] += 1
                        st.rerun()
                with b2:
                    if idx > 0 and st.button("למעלה", icon=":material/arrow_upward:", key=f"q_up_{idx}", width="stretch"):
                        eq["questions"][idx - 1], eq["questions"][idx] = eq["questions"][idx], eq["questions"][idx - 1]
                        store.save_quiz(eq)
                        st.rerun()
                with b3:
                    if idx < len(eq["questions"]) - 1 and st.button("למטה", icon=":material/arrow_downward:", key=f"q_down_{idx}", width="stretch"):
                        eq["questions"][idx + 1], eq["questions"][idx] = eq["questions"][idx], eq["questions"][idx + 1]
                        store.save_quiz(eq)
                        st.rerun()
                with b4:
                    if st.button("מחק", icon=":material/delete:", key=f"q_del_{idx}", width="stretch"):
                        eq["questions"].pop(idx)
                        if st.session_state["edit_q_index"] == idx:
                            st.session_state["edit_q_index"] = None
                        store.save_quiz(eq)
                        st.rerun()

    st.divider()
    edit_idx = st.session_state["edit_q_index"]
    rc = st.session_state["q_reset_counter"]
    editing_q = eq["questions"][edit_idx] if (edit_idx is not None and edit_idx < len(eq["questions"])) else None

    heading = f"עריכת שאלה {edit_idx + 1}" if editing_q else "הוספת שאלה חדשה"
    render_html(f'<div class="sech">{heading}</div>')

    default_type = editing_q["type"] if editing_q else "multiple_choice"
    q_type = st.radio(
        "בחר סוג שאלה",
        options=list(QUESTION_TYPES.keys()),
        index=list(QUESTION_TYPES.keys()).index(default_type),
        format_func=lambda k: QUESTION_TYPES[k],
        horizontal=True,
        key=f"q_type_{rc}",
    )

    q_text = st.text_area(
        "נוסח השאלה",
        value=editing_q["text"] if editing_q else "",
        placeholder="כתוב כאן את השאלה שתוצג על המסך הראשי ובטלפונים...",
        key=f"q_text_{rc}",
    )

    t_col1, t_col2 = st.columns([1, 1], gap="medium")
    with t_col1:
        use_custom_time = st.checkbox(
            "הגדר זמן מותאם אישית לשאלה זו (במקום הזמן הגלובלי)",
            value=(editing_q is not None and editing_q.get("time_limit") is not None),
            key=f"q_custom_time_chk_{rc}",
        )
        custom_time_val = None
        if use_custom_time:
            custom_time_val = int(
                st.number_input(
                    "זמן לשאלה זו (בשניות)",
                    min_value=5,
                    max_value=180,
                    value=int(editing_q["time_limit"]) if (editing_q and editing_q.get("time_limit")) else eq["global_time"],
                    step=5,
                    key=f"q_custom_time_val_{rc}",
                )
            )

    with t_col2:
        img_source = st.radio(
            "תמונה לשאלה (אופציונלי)",
            options=["ללא תמונה", "העלאת תמונה מהמחשב", "קישור לתמונה (URL)"],
            horizontal=True,
            key=f"q_img_src_{rc}",
        )
        existing_img = editing_q.get("image_data") if editing_q else None
        final_img_data = existing_img
        if img_source == "ללא תמונה":
            if editing_q and existing_img:
                keep_img = st.checkbox("שמור על התמונה הקיימת בשאלה", value=True, key=f"keep_img_{rc}")
                final_img_data = existing_img if keep_img else None
            else:
                final_img_data = None
        elif img_source == "העלאת תמונה מהמחשב":
            up_img = st.file_uploader("בחר תמונה", type=["png", "jpg", "jpeg", "webp"], key=f"q_img_up_{rc}")
            if up_img:
                final_img_data = uploaded_image_to_data_uri(up_img)
        else:
            url_val = st.text_input(
                "כתובת URL של התמונה",
                value=existing_img if (existing_img and str(existing_img).startswith("http")) else "",
                key=f"q_img_url_{rc}",
            )
            final_img_data = url_val.strip() or None

    render_html('<div class="sech">אפשרויות תשובה וסימון התשובה הנכונה</div>')
    options_list: list[str] = []
    correct_indices: list[int] = []

    if q_type == "true_false":
        options_list = ["נכון", "לא נכון"]
        default_tf = editing_q["correct_indices"][0] if (editing_q and editing_q["type"] == "true_false" and editing_q["correct_indices"]) else 0
        tf_choice = st.radio(
            "מהי התשובה הנכונה?",
            options=[0, 1],
            index=default_tf if default_tf in (0, 1) else 0,
            format_func=lambda i: options_list[i],
            horizontal=True,
            key=f"q_tf_corr_{rc}",
        )
        correct_indices = [tf_choice]
    else:
        default_count = len(editing_q["options"]) if (editing_q and editing_q["type"] != "true_false") else 4
        num_opts = int(
            st.slider(
                "מספר אפשרויות תשובה",
                min_value=2,
                max_value=16,
                value=max(2, min(16, default_count)),
                key=f"q_num_opts_{rc}",
            )
        )
        for i in range(num_opts):
            default_opt_text = (
                editing_q["options"][i]
                if (editing_q and i < len(editing_q["options"]))
                else ""
            )
            opt_txt = st.text_input(
                f"תשובה {get_option_letter(i)}",
                value=default_opt_text,
                key=f"q_opt_txt_{i}_{rc}",
            )
            options_list.append(opt_txt.strip())

        if q_type == "multiple_choice":
            default_single = (
                editing_q["correct_indices"][0]
                if (editing_q and editing_q["correct_indices"] and editing_q["correct_indices"][0] < num_opts)
                else 0
            )
            single_corr = st.radio(
                "סמן את התשובה הנכונה",
                options=list(range(num_opts)),
                index=default_single,
                format_func=lambda i: f"{get_option_letter(i)}. {options_list[i] or '(ריק)'}",
                horizontal=True,
                key=f"q_single_corr_{rc}",
            )
            correct_indices = [single_corr]
        else:
            st.write("סמן את כל התשובות הנכונות:")
            cols_per_row = min(4, num_opts)
            for row_start in range(0, num_opts, cols_per_row):
                chk_cols = st.columns(cols_per_row)
                for col_offset in range(cols_per_row):
                    i = row_start + col_offset
                    if i < num_opts:
                        with chk_cols[col_offset]:
                            is_def = bool(editing_q and i in editing_q["correct_indices"])
                            if st.checkbox(f"{get_option_letter(i)}. {options_list[i] or 'נכונה'}", value=is_def, key=f"q_multi_corr_{i}_{rc}"):
                                correct_indices.append(i)

    act_col1, act_col2 = st.columns([1.5, 1])
    with act_col1:
        btn_label = "עדכן שאלה זו" if editing_q else "הוסף שאלה לשאלון"
        if st.button(btn_label, type="primary", width="stretch", key="btn_commit_question"):
            if not q_text.strip():
                st.error("יש להזין נוסח לשאלה.")
            elif any(not o for o in options_list):
                st.error("יש למלא את כל אפשרויות התשובה.")
            elif not correct_indices:
                st.error("יש לסמן לפחות תשובה נכונה אחת.")
            else:
                new_q = {
                    "id": editing_q["id"] if editing_q else f"q-{uuid.uuid4().hex[:6]}",
                    "type": q_type,
                    "text": q_text.strip(),
                    "options": options_list,
                    "correct_indices": sorted(correct_indices),
                    "time_limit": custom_time_val,
                    "image_data": final_img_data,
                }
                if editing_q and edit_idx is not None:
                    eq["questions"][edit_idx] = new_q
                    st.session_state["edit_q_index"] = None
                    st.success("השאלה עודכנה ונשמרה!")
                else:
                    eq["questions"].append(new_q)
                    st.success("השאלה נוספה לשאלון!")
                store.save_quiz(eq)
                st.session_state["q_reset_counter"] += 1
                st.rerun()

    with act_col2:
        if editing_q and st.button("ביטול עריכת שאלה", width="stretch", key="btn_cancel_q_edit"):
            st.session_state["edit_q_index"] = None
            st.session_state["q_reset_counter"] += 1
            st.rerun()


# ==========================================
# מסך מנהל: לוח בקרה ומסך המקרן החי
# ==========================================
def render_admin_dashboard() -> None:
    screen("admin")
    top_c1, top_c2 = st.columns([4, 1])
    with top_c1:
        render_html(f'<div class="adminh">{logo_html()}<div class="t">ניהול משחקים ושאלונים</div></div>')
    with top_c2:
        if st.button("יציאה למסך הבית", width="stretch", key="admin_logout"):
            st.session_state["role"] = None
            st.session_state["host_room_code"] = None
            st.rerun()

    tab_play, tab_edit = st.tabs(["הפעלת משחק (מקרן)", "עורך השאלונים"])

    with tab_play:
        # אחרי רענון או סגירה בטעות המנחה חוזר מכאן לחדר שכבר פתוח
        for r in store.list_rooms():
            with st.container(key=f"quizrow_room_{r['code']}"):
                c_txt, c_go = st.columns([4.1, 1.3], gap="small", vertical_alignment="center")
                with c_txt:
                    render_html(f"""
                    <div class="qr-t">חדר {esc(r['code'])} פתוח</div>
                    <div class="qr-d">{esc(r['title'])}</div>
                    <div class="qr-m">{r['players']} משתתפים</div>
                    """)
                with c_go:
                    if st.button("חזרה לחדר", type="primary", width="stretch", key=f"back_room_{r['code']}"):
                        st.session_state["host_room_code"] = r["code"]
                        st.rerun()

        quizzes = store.list_quizzes()
        if not quizzes:
            st.info("אין עדיין שאלונים במערכת. צור שאלון בלשונית 'עורך השאלונים'.")
        for q in quizzes:
            q_count = len(q["questions"])
            with st.container(key=f"quizrow_{q['id']}"):
                c_txt, c_edit, c_go = st.columns([3, 1.1, 1.3], gap="small", vertical_alignment="center")
                with c_txt:
                    render_html(f"""
                    <div class="qr-t">{esc(q['title'])}</div>
                    <div class="qr-d">{esc(q.get('description', ''))}</div>
                    <div class="qr-m">{q_count} שאלות</div>
                    """)
                with c_edit:
                    if st.button("ערוך שאלון", icon=":material/edit:", width="stretch", key=f"go_edit_{q['id']}"):
                        start_editing_quiz(q)
                        st.toast("השאלון נטען ללשונית 'עורך השאלונים'.")
                with c_go:
                    if st.button(
                        "פתח חדר משחק",
                        type="primary",
                        disabled=(q_count == 0),
                        width="stretch",
                        key=f"launch_{q['id']}",
                    ):
                        code = store.create_room(q["id"])
                        if code:
                            st.session_state["host_room_code"] = code
                            st.rerun()

        st.session_state["app_url_input"] = st.text_input(
            "כתובת האפליקציה (להפקת קוד QR לסריקה מהנייד)",
            value=st.session_state["app_url_input"],
            placeholder="לדוגמה: https://my-course-quiz.streamlit.app",
            key="host_app_url_box",
        )

    with tab_edit:
        render_quiz_editor()


@st.fragment(run_every="1s")
def render_host_live_screen(code: str) -> None:
    room = store.get_room_snapshot(code)
    if not room:
        st.warning("החדר נסגר.")
        if st.button("חזרה ללוח הבקרה", key="host_missing_back"):
            st.session_state["host_room_code"] = None
            st.rerun()
        return

    quiz = room["quiz"]
    players = list(room["players"].values())
    state = room["state"]
    q_idx = room["current_q_idx"]
    questions = quiz["questions"]

    muted = bool(st.session_state.get("muted"))
    screen("host", f"st-{state.lower()} q{q_idx} p{room['podium_step'] if state == 'PODIUM' else 0} {'mute' if muted else ''}")

    # --- סרגל עליון: פרטי החדר והפעולה הבאה של המנחה, תמיד באותו מקום ---
    with st.container(key="hostbar"):
        b_info, b_action, b_sound, b_close = st.columns([5, 2, 0.95, 0.95], vertical_alignment="center")
        with b_info:
            render_html(f"""
            <div class="hb">{logo_html()}<span class="n">{esc(quiz['title'])}</span>
            <span class="m">קוד חדר <b>{esc(code)}</b></span><span class="m">{icon("users")} <b>{len(players)}</b> משתתפים</span></div>
            """)
        with b_action:
            if state == "LOBBY":
                if st.button("התחל משחק", type="primary", disabled=not players, width="stretch", key="host_start_game"):
                    store.start_game(code)
                    st.rerun(scope="fragment")
            elif state == "QUESTION":
                if st.button("עצור והצג תוצאות", width="stretch", key=f"host_stop_{q_idx}"):
                    store.force_end_question(code)
                    st.rerun(scope="fragment")
            elif state == "RESULTS":
                is_last = q_idx + 1 >= len(questions)
                next_label = "חשוף את המנצחים" if is_last else "לשאלה הבאה"
                if st.button(next_label, type="primary", width="stretch", key=f"host_next_{q_idx}"):
                    store.next_step(code)
                    st.rerun(scope="fragment")
            elif state == "PODIUM" and room["podium_step"] < 3:
                if st.button("חשוף את המקום הבא", type="primary", width="stretch", key="host_podium_next"):
                    store.advance_podium(code)
                    st.rerun(scope="fragment")
        with b_sound:
            if st.button("הפעל צליל" if muted else "השתק", width="stretch", key="host_sound"):
                st.session_state["muted"] = not muted
                st.rerun(scope="fragment")
        with b_close:
            if st.button("סגור חדר", width="stretch", key="host_close_room"):
                st.session_state["confirm_close"] = True

    if st.session_state.get("confirm_close"):
        with st.container(key="askclose"):
            render_html("""
            <div class="ask"><b>לסגור את החדר?</b><span>המשחק ייפסק לכל המשתתפים והניקוד יימחק. אי אפשר לשחזר.</span></div>
            """)
            if st.button("להמשיך במשחק", type="primary", width="stretch", key="close_no"):
                st.session_state["confirm_close"] = False
                st.rerun(scope="fragment")
            if st.button("לסגור את החדר", width="stretch", key="close_yes"):
                st.session_state["confirm_close"] = False
                store.close_room(code)
                st.session_state["host_room_code"] = None
                st.rerun()

    if state == "LOBBY":
        digits = "".join(f'<b style="--i:{k}">{esc(ch)}</b>' for k, ch in enumerate(str(code)))
        app_url = st.session_state.get("app_url_input", "").strip().rstrip("/")
        url_html = qr_html = ""
        if app_url:
            url_html = f'<div class="url">{esc(app_url.split("://")[-1])}</div>'
            qr_html = f'<div class="qrb"><img alt="קוד QR להצטרפות" src="{make_qr_uri(f"{app_url}/?room={code}")}">סרקו להצטרפות מהירה</div>'
        render_html(f"""
        <div class="lob"><div>
            <div class="h">היכנסו בדפדפן בנייד והזינו את קוד החדר:</div>
            {url_html}
            <div class="room-code-digits">{digits}</div>
        </div>{qr_html}</div>
        """)
        chips = "".join(f'<span class="chip">{esc(p["name"])}{helmet(p["name"])}</span>' for p in players)
        render_html(f"""
        <div class="plh">משתתפים בלובי ({len(players)})</div>
        <div class="pls {'many' if len(players) > 18 else ''}">{chips or '<em>ממתין לשחקנים שיצטרפו לחדר...</em>'}</div>
        """)

    elif state == "QUESTION":
        q = questions[q_idx]
        duration = int(q.get("time_limit") or quiz.get("global_time") or 20)
        remaining = max(0.0, duration - (time.time() - room["question_start_time"]))
        answered_count = sum(1 for p in players if q_idx in p["answers"])
        secs_html, bar_html = timer_parts(remaining, duration, gauge=True)

        render_html(f"""
        <div><div class="qtop">
            <span class="qn">שאלה {q_idx + 1} <small>מתוך {len(questions)}</small></span>
            <span class="qk {'multi' if q['type'] == 'multi_select' else ''}">{question_type_label(q['type'])}</span>
            <span class="qa">{answer_leds(answered_count, len(players))}<span>ענו <b>{answered_count}</b> מתוך <b>{len(players)}</b></span></span>{secs_html}
        </div>{bar_html}</div>
        """)

        cols, rows, size = options_layout(q["options"])
        img = q.get("image_data")
        img_html = f'<div class="pic"><img alt="" src="{html.escape(str(img), quote=True)}"></div>' if img else ""
        if img:
            cols, rows, size = (1, len(q["options"]), min(size, 26)) if len(q["options"]) <= 5 else (2, -(-len(q["options"]) // 2), 20)
        opts_html = "".join(
            f'<div class="o" style="--i:{i};--fx:{(1 if (i % cols) < cols / 2 else -1) * -140}px"><span class="lt">{get_option_letter(i)}</span><span>{esc(o)}</span></div>'
            for i, o in enumerate(q["options"])
        )
        render_html(f"""
        <div class="hwrap e{q_idx % 2}">
            <div class="hq {'long' if len(q['text']) > 75 else ''}">{esc(q['text'])}</div>
            <div class="hbody {'img' if img else ''}">
                <div class="ho" style="--c:{cols};--rows:{rows};--s:{size};--st:{40 if len(q["options"]) > 6 else 90}ms">{opts_html}</div>{img_html}
            </div>
        </div>
        """)

    elif state == "RESULTS":
        q = questions[q_idx]
        stats = compute_question_results(room, q_idx)
        correct_set = set(stats["correct_indices"])
        n_opts = len(q["options"])
        longest = max(len(o) for o in q["options"])

        render_html(f"""
        <div class="qtop nog"><span class="qn">שאלה {q_idx + 1} <small>מתוך {len(questions)}</small></span>
        <span class="qk">התשובה הנכונה מסומנת בירוק</span></div>
        """)
        render_html(f'<div class="hq {"long" if len(q["text"]) > 60 else ""}">{esc(q["text"])}</div>')

        rows_html = "".join(
            f"""<div class="dr {'c' if i in correct_set else ''}"><i style="width:{stats['percentages'][i]}%"></i>
            <div class="l"><span class="lt">{icon("check") if i in correct_set else get_option_letter(i)}</span><span>{esc(o)}</span>
            <span class="v">{stats['percentages'][i]}% ({stats['counts'][i]})</span></div></div>"""
            for i, o in enumerate(q["options"])
        )
        if n_opts > 12:
            layout = "--c:2;--g:6;--s:18;--h:3"
        elif n_opts > 6:
            layout = "--c:2;--g:10;--s:20;--h:8"
        else:
            layout = f"--c:1;--g:{13 if n_opts <= 4 else 9};--s:{26 if longest <= 60 else 20};--h:{13 if n_opts <= 4 else 7}"

        fast_html = "".join(
            f"""<div class="fr" style="--i:{r}"><span class="r r{r}">{r}</span>{helmet(item['name'])}<span class="nm">{esc(item['name'])}</span>
            <span class="p">{item['points']}+<small>{item['time_taken']:.2f} שנ'</small></span></div>"""
            for r, item in enumerate(stats["fastest_top5"], 1)
        ) or '<div class="none">אף משתתף לא ענה נכונה על שאלה זו הפעם.</div>'

        render_html(f"""
        <div class="res">
            <div class="pan"><h3>התפלגות המענה <small>({stats['total_respondents']} ענו)</small></h3><div class="dist" style="{layout}">{rows_html}</div></div>
            <div class="pan"><h3>{icon("bolt")}העונים נכונה המהירים ביותר</h3>{fast_html}</div>
        </div>
        """)

    elif state == "PODIUM":
        leaderboard = get_leaderboard(room)
        step = room["podium_step"]

        def podium_html(rank: int, reveal_step: int) -> str:
            if rank > len(leaderboard):
                return "<div></div>"
            shown = step >= reveal_step
            p = leaderboard[rank - 1]
            name = esc(p["name"]) if shown else ""
            score = f"{p['score']:,} נקודות" if shown else ""
            return (
                f'<div class="pd p{rank} {"show" if shown else "hid"}"><div class="who">{helmet(p["name"]) if shown else ""}<div class="nm">{name}</div>'
                f'<div class="sc">{score}</div></div><div class="bl">{rank if shown else "?"}</div></div>'
            )

        render_html("""
        <div class="podt">פודיום המנצחים!</div>
        <div class="pods">כל הכבוד לכל המשתתפים בקורס</div>
        """)
        render_html(f'<div class="pod">{podium_html(2, 2)}{podium_html(1, 3)}{podium_html(3, 1)}</div>')

        if step >= 3:
            with st.expander("טבלת הדירוג המלאה של כל המשתתפים", expanded=False):
                rows_html = "".join(
                    f'<div class="fr"><span class="r r{i}">{i}</span><span class="nm">{esc(p["name"])}</span><span class="p">{p["score"]:,}</span></div>'
                    for i, p in enumerate(leaderboard, 1)
                )
                render_html(f'<div class="lb">{rows_html}</div>')


# ==========================================
# מסך שחקן בטלפון הנייד
# ==========================================
def leave_game() -> None:
    code, pid = st.session_state.get("player_room_code"), st.session_state.get("player_id")
    room = store.get_room_snapshot(code) if code else None
    can_return = bool(room and pid in room["players"])
    st.session_state["resume"] = (code, pid) if can_return else None
    st.session_state["confirm_exit"] = False
    st.session_state["role"] = None
    st.session_state["player_room_code"] = None
    st.session_state["player_id"] = None
    st.query_params.from_dict({"room": code} if can_return else {})
    st.rerun()


def points_html(points: int) -> str:
    """ניקוד שרץ מאפס עד לתוצאה."""
    return f'+<span class="num" style="--to:{int(points)}" aria-label="{int(points)}"></span> <small>נקודות</small>'


def current_streak(player: dict, q_idx: int) -> int:
    """כמה תשובות נכונות ברצף, עד השאלה הנוכחית."""
    n = 0
    while q_idx - n >= 0 and (player["answers"].get(q_idx - n) or {}).get("is_correct"):
        n += 1
    return n


def feedback_card(kind: str, icon_name: str, title: str, points: str = "", answers: str = "", meta: str = "", emblem: str = "") -> None:
    render_html(f"""
    <div class="fbk {kind}"><div class="i">{emblem or icon(icon_name)}</div><div class="h">{title}</div>
    {f'<div class="p">{points}</div>' if points else ''}{f'<div class="a">{answers}</div>' if answers else ''}
    {f'<div class="m">{meta}</div>' if meta else ''}</div>
    """)


@st.fragment(run_every="1s")
def render_player_screen(code: str, player_id: str) -> None:
    room = store.get_room_snapshot(code)
    if not room or player_id not in room["players"]:
        screen("play")
        feedback_card("", "screen", "המשחק הסתיים או שהחדר נסגר", meta="אפשר לחזור למסך הבית ולהצטרף למשחק חדש.")
        if st.button("חזרה למסך הבית", type="primary", width="stretch", key="player_lost_home"):
            leave_game()
        return

    store.touch_player(code, player_id)
    player = room["players"][player_id]
    quiz = room["quiz"]
    state = room["state"]

    mood = ""
    if state == "RESULTS":
        mood = "ok" if (player["answers"].get(room["current_q_idx"]) or {}).get("is_correct") else "bad"
    elif state == "PODIUM" and room["podium_step"] >= 3:
        mood = "win" if player_id in [p["id"] for p in get_leaderboard(room)[:3]] else ""
    screen("play", f"st-{state.lower()} q{room['current_q_idx']} {mood} me-{code}.{player_id}")

    with st.container(key="pbar"):
        top1, top2 = st.columns([3, 1], vertical_alignment="center")
        with top1:
            render_html(f'<div class="pb">{helmet(player["name"])}<span class="nm">{esc(player["name"])}</span><span class="sc">{player["score"]:,} נק\'</span></div>')
        with top2:
            if st.button("יציאה", key="player_exit_btn"):
                st.session_state["confirm_exit"] = True

    if st.session_state.get("confirm_exit"):
        with st.container(key="askexit"):
            render_html("""
            <div class="ask"><b>לצאת מהמשחק?</b><span>השעון ממשיך לרוץ. הניקוד נשמר, ואפשר לחזור כל עוד החדר פתוח.</span></div>
            """)
            if st.button("להישאר במשחק", type="primary", width="stretch", key="exit_no"):
                st.session_state["confirm_exit"] = False
                st.rerun(scope="fragment")
            if st.button("לצאת", width="stretch", key="exit_yes"):
                leave_game()

    # --- לובי שחקן ---
    if state == "LOBBY":
        feedback_card(
            "live", "check", f"אתה בפנים, {esc(player['name'])}!", emblem=helmet(player["name"]),
            meta=f"<b>{esc(quiz['title'])}</b><br>קוד חדר {esc(code)}, {len(room['players'])} משתתפים",
        )
        render_html('<div class="wait">ממתין שהמנחה יתחיל את המשחק...</div>')

    # --- שאלה פעילה בנייד (שאלה + תשובות על מסך הטלפון) ---
    elif state == "QUESTION":
        q_idx = room["current_q_idx"]
        questions = quiz["questions"]
        q = questions[q_idx]
        duration = int(q.get("time_limit") or quiz.get("global_time") or 20)
        remaining = max(0.0, duration - (time.time() - room["question_start_time"]))
        secs_html, bar_html = timer_parts(remaining, duration)

        render_html(f"""
        <div><div class="ptop"><span class="qn">שאלה {q_idx + 1} <small>מתוך {len(questions)}</small></span>{secs_html}</div>{bar_html}</div>
        """)
        render_html(f'<div class="pq e{q_idx % 2}">{esc(q["text"])}</div>')
        if q.get("image_data"):
            st.image(q["image_data"], width="stretch")

        my_ans = player["answers"].get(q_idx)
        if my_ans is not None:
            chosen = "".join(
                f"<span>{get_option_letter(i)}. {esc(q['options'][i])}</span>" for i in my_ans["selected"] if i < len(q["options"])
            )
            feedback_card("live", "check", "התשובה שלך נקלטה!", answers=chosen, meta=f"זמן מענה: {my_ans['time_taken']:.2f} שנ'")
            render_html('<div class="wait">ממתין לסיום השאלה...</div>')
        else:
            is_multi = q["type"] == "multi_select"
            render_html(f'<div class="pk {"multi" if is_multi else ""}">{question_type_label(q["type"], is_player=True)}</div>')
            top_box = st.container(key="psendtop")
            selected: list[int] = []
            submitted = False
            with st.container(key="popts"):
                for idx, opt_text in enumerate(q["options"]):
                    label = f"**{get_option_letter(idx)}** {md_escape(opt_text)}"
                    if is_multi:
                        if st.checkbox(label, key=f"p_multi_{code}_{q_idx}_{idx}"):
                            selected.append(idx)
                    elif st.button(label, width="stretch", key=f"p_ans_{code}_{q_idx}_{idx}"):
                        selected, submitted = [idx], True
            if is_multi:
                # הכפתור תמיד פעיל: הסימונים נשלחים יחד עם הלחיצה, גם אם השרת עוד לא עדכן את המונה
                label = f"שלח תשובות ({len(selected)} נבחרו)" if selected else "שלח תשובות"
                with st.container(key="psend"):
                    end_click = st.button(label, type="primary", width="stretch", key=f"p_multi_submit_{code}_{q_idx}")
                with top_box:
                    top_click = st.button(label, type="primary", width="stretch", key=f"p_multi_submit_top_{code}_{q_idx}")
                submitted = end_click or top_click
                if submitted and not selected:
                    submitted = False
                    st.toast("עוד לא סימנת תשובה. סמן לפחות אחת ולחץ שוב.")
            if submitted:
                ok, msg = store.submit_answer(code, player_id, q_idx, selected)
                if not ok:
                    st.warning(msg)
                st.rerun(scope="fragment")

    # --- תוצאות ביניים בנייד ---
    elif state == "RESULTS":
        q_idx = room["current_q_idx"]
        q = quiz["questions"][q_idx]
        my_ans = player["answers"].get(q_idx)
        correct = "התשובה הנכונה:" + "".join(
            f"<span>{get_option_letter(i)}. {esc(q['options'][i])}</span>" for i in q["correct_indices"] if i < len(q["options"])
        )
        leaderboard = get_leaderboard(room)
        my_rank = next((i + 1 for i, p in enumerate(leaderboard) if p["id"] == player_id), "-")
        rank_txt = f"מיקום נוכחי: <b>{my_rank}</b> מתוך {len(leaderboard)}"
        timed = f"ענית תוך {my_ans['time_taken']:.2f} שנ'<br>{rank_txt}" if my_ans else rank_txt

        run = current_streak(player, q_idx)
        streak = f'<br><span class="streak">{icon("bolt")}{run} תשובות נכונות ברצף</span>' if run >= 2 else ""

        if my_ans and my_ans["is_correct"]:
            feedback_card("ok", "check", "כל הכבוד! תשובה נכונה", points_html(my_ans["points"]), meta=timed + streak)
        elif my_ans and my_ans.get("points", 0) > 0:
            feedback_card("half", "half", "תשובה חלקית", points_html(my_ans["points"]), correct, timed)
        elif my_ans:
            feedback_card("bad", "x", "לא מדויק הפעם", answers=correct, meta=rank_txt)
        else:
            feedback_card("bad", "clock", "נגמר הזמן!", answers=correct, meta=rank_txt)
        render_html('<div class="wait">הסתכלו על המסך המרכזי, ממתין שהמנחה יעבור לשאלה הבאה...</div>')

    # --- פודיום סיום בנייד ---
    elif state == "PODIUM":
        leaderboard = get_leaderboard(room)
        my_rank = next((i + 1 for i, p in enumerate(leaderboard) if p["id"] == player_id), len(leaderboard))

        if room["podium_step"] < 3:
            feedback_card("live", "screen", "חשיפת המנצחים על המסך הגדול!", meta="העיניים למסך המקרן, מיד נדע מי כבש את הפודיום...")
        else:
            headline = {1: "מקום ראשון!", 2: "מקום שני!", 3: "מקום שלישי!"}.get(my_rank, f"סיימת במקום {my_rank}")
            feedback_card(
                "half" if my_rank <= 3 else "", "cup", headline, f"{player['score']:,} <small>נקודות</small>",
                meta=f"מתוך {len(leaderboard)} משתתפים בקורס",
            )


# ==========================================
# נקודת כניסה ראשית
# ==========================================
def main() -> None:
    init_session_state()
    restore_from_query_params()
    render_stage()

    role = st.session_state["role"]
    if role == "admin":
        host_code = st.session_state.get("host_room_code")
        if host_code:
            render_host_live_screen(host_code)
        else:
            render_admin_dashboard()
    elif role == "player":
        p_code = st.session_state.get("player_room_code")
        p_id = st.session_state.get("player_id")
        if p_code and p_id:
            render_player_screen(p_code, p_id)
        else:
            render_home()
    else:
        render_home()


if __name__ == "__main__":
    main()
