import base64
import io
import json
import time
import uuid
from typing import Optional

import qrcode
from PIL import Image
import streamlit as st

from game_manager import (
    QUESTION_TYPES,
    compute_question_results,
    get_game_store,
    get_leaderboard,
)
from styles import esc, inject_styles, render_html

st.set_page_config(
    page_title="QuizGlass | חידון אינטראקטיבי לקורס",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_styles()
store = get_game_store()

HEBREW_LETTERS = ["א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט", "י", "יא", "יב", "יג", "יד", "טו", "טז"]


def get_option_letter(idx: int) -> str:
    return HEBREW_LETTERS[idx] if 0 <= idx < len(HEBREW_LETTERS) else str(idx + 1)


def render_question_type_banner(q_type: str, is_player: bool = False) -> None:
    if q_type == "multi_select":
        text = (
            "☑️ בחירה מרובה — סמנו את כל התשובות הנכונות ולחצו על 'שלח תשובות' למטה!"
            if is_player
            else "☑️ בחירה מרובה — יש יותר מתשובה נכונה אחת!"
        )
        cls = "q-type-multi"
    elif q_type == "true_false":
        text = "⚖️ נכון או לא נכון — בחרו תשובה אחת"
        cls = "q-type-tf"
    else:
        text = "🎯 שאלה אמריקאית — בחרו תשובה אחת נכונה"
        cls = "q-type-single"

    render_html(f'<div class="q-type-banner {cls}">{esc(text)}</div>')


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
        "app_url_input": DEFAULT_APP_URL,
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


def make_qr_bytes(url: str) -> bytes:
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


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


def render_timer_bar(remaining: float, duration: int) -> None:
    pct = max(0.0, min(100.0, (remaining / max(1, duration)) * 100.0))
    if pct > 50:
        gradient = "linear-gradient(90deg, #06b6d4, #10b981)"
    elif pct > 22:
        gradient = "linear-gradient(90deg, #f59e0b, #fbbf24)"
    else:
        gradient = "linear-gradient(90deg, #f43f5e, #fb7185)"

    render_html(f"""
    <div style="display:flex; justify-content:space-between; align-items:center; margin-top:4px;">
        <span style="font-weight:800; color:#e2e8f0;">⏱️ זמן שנותר</span>
        <span style="font-weight:900; font-size:1.35rem; color:#ffffff;">{int(remaining + 0.99) if remaining > 0 else 0} שנ'</span>
    </div>
    <div class="timer-wrapper">
        <div class="timer-fill" style="width:{pct:.1f}%; background:{gradient};"></div>
    </div>
    """)


# ==========================================
# מסך בית (כניסת שחקן / כניסת מנהל)
# ==========================================
def render_home() -> None:
    prefill_code = str(st.query_params.get("room", "")).strip()

    render_html("""
    <div class="glass-card" style="text-align:center; padding: 20px 18px;">
        <div class="badge-pill">⚡ פלטפורמת טריוויה חיה לקורס</div>
        <h1 class="hero-title">QuizGlass — חידון סיכום אינטראקטיבי</h1>
        <p class="hero-subtitle">הזינו את קוד החדר ושמכם כדי להצטרף למשחק ישירות מהנייד!</p>
    </div>
    """)

    col_player, col_admin = st.columns([1.35, 1], gap="large")

    with col_player:
        render_html("""
        <div class="join-hero-card">
            <div style="font-size:1.35rem; font-weight:900; color:#ffffff; margin-bottom:4px;">📱 הצטרפות שחקן למשחק</div>
            <div style="color:#e0f2fe; font-size:0.98rem; font-weight:500;">מלאו את שני השדות למטה ולחצו על "הצטרף למשחק"</div>
        </div>
        """)
        with st.container(border=True):
            join_code = st.text_input(
                "🔑 קוד חדר המשחק (4 ספרות שמופיעות על המסך)",
                value=prefill_code,
                placeholder="הקלד כאן קוד חדר (למשל 4821)...",
                key="home_join_code",
            )
            join_name = st.text_input(
                "👤 השם שלך (יוצג על המסך הראשי)",
                placeholder="הקלד כאן את שמך (לדוגמה: נועה לוי)...",
                key="home_join_name",
            )
            if st.button("הצטרף למשחק 🚀", type="primary", width="stretch", key="btn_join_game"):
                ok, msg, pid = store.join_room(join_code, join_name)
                if ok and pid:
                    clean_code = join_code.strip()
                    st.session_state["role"] = "player"
                    st.session_state["player_room_code"] = clean_code
                    st.session_state["player_id"] = pid
                    st.query_params["room"] = clean_code
                    st.query_params["pid"] = pid
                    st.rerun()
                else:
                    st.error(msg)

    with col_admin:
        with st.expander("🎛️ כניסת מנהל / מנחה", expanded=False):
            st.caption("בניית שאלונים, פתיחת חדר ושליטה במסך המקרן.")
            pwd = st.text_input(
                "סיסמת מנהל",
                type="password",
                placeholder="הזן סיסמה...",
                key="home_admin_pwd",
            )
            if st.button("כניסה לאזור המנהל 🔐", type="secondary", width="stretch", key="btn_admin_login"):
                if pwd == ADMIN_PASSWORD:
                    st.session_state["role"] = "admin"
                    st.rerun()
                else:
                    st.error("סיסמת מנהל שגויה.")
            st.caption("ברירת המחדל היא `1234` (ניתן לשנות דרך Secrets ב-Streamlit תחת `ADMIN_PASSWORD`).")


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
            if st.button("טען שאלון לעריכה ✏️", width="stretch", key="btn_load_edit"):
                start_editing_quiz(store.get_quiz(selected_id))
                st.rerun()

    with col_new:
        st.write("")
        st.write("")
        if st.button("➕ צור שאלון חדש", type="primary", width="stretch", key="btn_new_quiz"):
            start_editing_quiz(None)
            st.rerun()

    with col_up:
        uploaded_json = st.file_uploader(
            "ייבוא שאלון (JSON)",
            type=["json"],
            key="upload_quiz_json",
        )
        if uploaded_json is not None:
            if st.button("טען קובץ JSON 📥", width="stretch", key="btn_import_json"):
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
    render_html(f"""
    <div class="glass-card-compact">
        <h3 style="margin:0;">📝 עריכת שאלון: {esc(eq['title'])}</h3>
    </div>
    """)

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
        if st.button("💾 שמור שאלון במערכת", type="primary", width="stretch", key="btn_save_quiz"):
            if not eq["title"].strip():
                st.error("יש להזין שם לשאלון.")
            else:
                saved = store.save_quiz(eq)
                st.session_state["editing_quiz"] = saved
                st.success("השאלון נשמר בהצלחה!")
    with save_col2:
        json_bytes = json.dumps(eq, ensure_ascii=False, indent=2).encode("utf-8")
        st.download_button(
            "⬇️ הורד שאלון כקובץ JSON (לגיבוי/GitHub)",
            data=json_bytes,
            file_name=f"{eq['id']}.json",
            mime="application/json",
            width="stretch",
            key="btn_download_quiz",
        )
    with save_col3:
        if len(quizzes) > 1 and st.button("🗑️ מחק שאלון", width="stretch", key="btn_delete_quiz"):
            store.delete_quiz(eq["id"])
            st.session_state["editing_quiz"] = None
            st.rerun()

    st.markdown("### 📋 השאלות בשאלון")
    if not eq["questions"]:
        st.info("עדיין אין שאלות בשאלון הזה. הוסף שאלה ראשונה למטה!")
    else:
        for idx, q in enumerate(eq["questions"]):
            type_label = QUESTION_TYPES.get(q["type"], q["type"])
            time_label = f"{q['time_limit']} שנ' (מותאם)" if q.get("time_limit") else f"{eq['global_time']} שנ' (גלובלי)"
            with st.expander(f"שאלה {idx + 1}: {q['text'][:70]}  |  [{type_label} • {time_label}]", expanded=False):
                st.write(f"**טקסט מלא:** {q['text']}")
                for oi, opt in enumerate(q["options"]):
                    mark = "✅" if oi in q["correct_indices"] else "⬜"
                    st.write(f"{mark} {get_option_letter(oi)}. {opt}")

                b1, b2, b3, b4 = st.columns(4)
                with b1:
                    if st.button("✏️ ערוך", key=f"q_edit_{idx}", width="stretch"):
                        st.session_state["edit_q_index"] = idx
                        st.session_state["q_reset_counter"] += 1
                        st.rerun()
                with b2:
                    if idx > 0 and st.button("⬆️ למעלה", key=f"q_up_{idx}", width="stretch"):
                        eq["questions"][idx - 1], eq["questions"][idx] = eq["questions"][idx], eq["questions"][idx - 1]
                        store.save_quiz(eq)
                        st.rerun()
                with b3:
                    if idx < len(eq["questions"]) - 1 and st.button("⬇️ למטה", key=f"q_down_{idx}", width="stretch"):
                        eq["questions"][idx + 1], eq["questions"][idx] = eq["questions"][idx], eq["questions"][idx + 1]
                        store.save_quiz(eq)
                        st.rerun()
                with b4:
                    if st.button("🗑️ מחק", key=f"q_del_{idx}", width="stretch"):
                        eq["questions"].pop(idx)
                        if st.session_state["edit_q_index"] == idx:
                            st.session_state["edit_q_index"] = None
                        store.save_quiz(eq)
                        st.rerun()

    st.divider()
    edit_idx = st.session_state["edit_q_index"]
    rc = st.session_state["q_reset_counter"]
    editing_q = eq["questions"][edit_idx] if (edit_idx is not None and edit_idx < len(eq["questions"])) else None

    heading = f"✏️ עריכת שאלה {edit_idx + 1}" if editing_q else "➕ הוספת שאלה חדשה"
    render_html(f"""
    <div class="glass-card-compact">
        <h3 style="margin:0;">{heading}</h3>
    </div>
    """)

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

    st.markdown("#### אפשרויות תשובה וסימון התשובה הנכונה")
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
        btn_label = "💾 עדכן שאלה זו" if editing_q else "➕ הוסף שאלה לשאלון"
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
    top_c1, top_c2 = st.columns([4, 1])
    with top_c1:
        render_html("""
        <div style="padding: 4px 0;">
            <span class="badge-pill">🎛️ מצב מנהל</span>
            <span style="font-size:1.4rem; font-weight:900;">ניהול משחקים ושאלונים</span>
        </div>
        """)
    with top_c2:
        if st.button("יציאה למסך הבית", width="stretch", key="admin_logout"):
            st.session_state["role"] = None
            st.session_state["host_room_code"] = None
            st.rerun()

    tab_play, tab_edit = st.tabs(["🚀 הפעלת משחק (מקרן)", "✏️ עורך השאלונים"])

    with tab_play:
        st.session_state["app_url_input"] = st.text_input(
            "כתובת האפליקציה שלך ב-Streamlit (אופציונלי — להפקת ברקוד QR לסריקה אוטומטית מהנייד)",
            value=st.session_state["app_url_input"],
            placeholder="לדוגמה: https://my-course-quiz.streamlit.app",
            key="host_app_url_box",
        )

        quizzes = store.list_quizzes()
        if not quizzes:
            st.info("אין עדיין שאלונים במערכת. צור שאלון בלשונית 'עורך השאלונים'.")
        else:
            for q in quizzes:
                q_count = len(q["questions"])
                render_html(f"""
                <div class="glass-card-compact">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
                        <div>
                            <div style="font-size:1.25rem; font-weight:800;">{esc(q['title'])}</div>
                            <div style="color:#cbd5e1; font-size:0.95rem;">{esc(q.get('description', ''))}</div>
                        </div>
                        <div>
                            <span class="badge-pill">❓ {q_count} שאלות</span>
                            <span class="badge-pill">⏱️ {int(q.get('global_time', 20))} שנ' ברירת מחדל</span>
                        </div>
                    </div>
                </div>
                """)
                c_btn1, c_btn2 = st.columns([2, 1])
                with c_btn1:
                    if st.button(
                        f"🎮 פתח חדר משחק עבור '{q['title']}'",
                        type="primary",
                        disabled=(q_count == 0),
                        width="stretch",
                        key=f"launch_{q['id']}",
                    ):
                        code = store.create_room(q["id"])
                        if code:
                            st.session_state["host_room_code"] = code
                            st.session_state.pop(f"host_balloons_{code}", None)
                            st.rerun()
                with c_btn2:
                    if st.button("✏️ ערוך שאלון זה", width="stretch", key=f"go_edit_{q['id']}"):
                        start_editing_quiz(q)
                        st.info("השאלון נטען ללשונית 'עורך השאלונים' למעלה.")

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

    h1, h2, h3 = st.columns([2.5, 1.5, 1])
    with h1:
        render_html(f"""
        <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <span class="badge-pill">🖥️ מסך מנחה</span>
            <span style="font-size:1.3rem; font-weight:900;">{esc(quiz['title'])}</span>
        </div>
        """)
    with h2:
        render_html(f"""
        <div style="text-align:left; font-weight:800; font-size:1.05rem;">
            קוד חדר: <span style="color:#67e8f9; font-size:1.25rem;">{esc(code)}</span> &nbsp;|&nbsp; 👥 {len(players)} שחקנים
        </div>
        """)
    with h3:
        if st.button("סגור חדר ✖️", width="stretch", key="host_close_room"):
            store.close_room(code)
            st.session_state["host_room_code"] = None
            st.rerun()

    if state == "LOBBY":
        app_url = st.session_state.get("app_url_input", "").strip().rstrip("/")
        if app_url:
            c_code, c_qr = st.columns([1.6, 1], gap="large")
        else:
            c_code = st.container()
            c_qr = None

        with c_code:
            render_html(f"""
            <div class="room-code-box">
                <div style="font-size:1.2rem; font-weight:700; color:#e0e7ff; margin-bottom:6px;">
                    היכנסו בדפדפן בנייד והזינו את קוד החדר:
                </div>
                <div class="room-code-digits">{esc(code)}</div>
            </div>
            """)

        if c_qr is not None:
            with c_qr:
                join_link = f"{app_url}/?room={code}"
                qr_png = make_qr_bytes(join_link)
                render_html('<div class="glass-card-compact" style="text-align:center;"><b>סרקו להצטרפות מהירה:</b></div>')
                st.image(qr_png, width=200)

        chips_html = "".join(f'<span class="player-chip">👤 {esc(p["name"])}</span>' for p in players)
        if not chips_html:
            chips_html = '<p style="color:#94a3b8; font-size:1.05rem;">ממתין לשחקנים שיצטרפו לחדר...</p>'

        render_html(f"""
        <div class="glass-card">
            <h3 style="margin:0 0 8px 0;">👥 משתתפים בלובי ({len(players)})</h3>
            <div class="players-grid">{chips_html}</div>
        </div>
        """)

        if st.button(
            "🚀 התחל משחק עכשיו!",
            type="primary",
            disabled=(len(players) == 0),
            width="stretch",
            key="host_start_game",
        ):
            store.start_game(code)
            st.rerun(scope="fragment")

        if len(players) == 0:
            st.caption("כפתור ההתחלה ייפתח ברגע שלפחות שחקן אחד יצטרף ללובי.")

    elif state == "QUESTION":
        q_idx = room["current_q_idx"]
        questions = quiz["questions"]
        q = questions[q_idx]
        duration = int(q.get("time_limit") or quiz.get("global_time") or 20)
        elapsed = time.time() - room["question_start_time"]
        remaining = max(0.0, duration - elapsed)

        answered_count = sum(1 for p in players if q_idx in p["answers"])
        type_badge = QUESTION_TYPES.get(q["type"], "")

        render_html(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div>
                <span class="badge-pill">שאלה {q_idx + 1} מתוך {len(questions)}</span>
                <span class="badge-pill">{esc(type_badge)}</span>
            </div>
            <div style="font-weight:800; font-size:1.15rem; color:#a5f3fc;">
                📩 ענו עד כה: {answered_count} / {len(players)}
            </div>
        </div>
        """)

        render_timer_bar(remaining, duration)
        render_question_type_banner(q["type"], is_player=False)

        render_html(f"""
        <div class="question-banner">
            <p class="question-text-lg">{esc(q['text'])}</p>
        </div>
        """)

        if q.get("image_data"):
            img_c1, img_c2, img_c3 = st.columns([1, 2, 1])
            with img_c2:
                st.image(q["image_data"], width="stretch")

        opts = q["options"]
        if len(opts) > 6:
            num_cols = 4 if len(opts) > 9 else 3
            opt_cols = st.columns(num_cols, gap="small")
            for idx, opt_text in enumerate(opts):
                with opt_cols[idx % num_cols]:
                    render_html(f"""
                    <div class="host-option-card opt-theme-{idx % 4}" style="min-height:46px; padding:8px 12px; margin-bottom:8px; border-radius:14px; gap:10px;">
                        <span class="opt-letter" style="width:28px; height:28px; font-size:0.9rem; border-radius:8px;">{get_option_letter(idx)}</span>
                        <span class="opt-body" style="font-size:0.95rem; line-height:1.25;">{esc(opt_text)}</span>
                    </div>
                    """)
        else:
            opt_cols = st.columns(2, gap="medium")
            for idx, opt_text in enumerate(opts):
                with opt_cols[idx % 2]:
                    render_html(f"""
                    <div class="host-option-card opt-theme-{idx % 4}">
                        <span class="opt-letter">{get_option_letter(idx)}</span>
                        <span class="opt-body">{esc(opt_text)}</span>
                    </div>
                    """)

        if st.button("⏹️ עצור שאלה והצג תוצאות עכשיו", width="stretch", key=f"host_stop_{q_idx}"):
            store.force_end_question(code)
            st.rerun(scope="fragment")

    elif state == "RESULTS":
        q_idx = room["current_q_idx"]
        questions = quiz["questions"]
        q = questions[q_idx]
        stats = compute_question_results(room, q_idx)
        correct_set = set(stats["correct_indices"])

        correct_texts = " , ".join(
            f"{get_option_letter(i)}. {q['options'][i]}" for i in stats["correct_indices"] if i < len(q["options"])
        )

        render_html(f"""
        <div class="glass-card" style="border-color: rgba(52, 211, 153, 0.55);">
            <div class="badge-pill" style="background:rgba(16,185,129,0.25); border-color:rgba(52,211,153,0.5);">
                ✅ התשובה הנכונה לשאלה {q_idx + 1}
            </div>
            <div style="font-size:1.25rem; font-weight:700; color:#cbd5e1; margin-top:8px;">{esc(q['text'])}</div>
            <div style="font-size:1.55rem; font-weight:900; color:#6ee7b7; margin-top:8px;">{esc(correct_texts)}</div>
        </div>
        """)

        col_dist, col_fast = st.columns([1.15, 1], gap="large")

        with col_dist:
            dist_rows_html = ""
            for i, opt_text in enumerate(q["options"]):
                cnt = stats["counts"][i]
                pct = stats["percentages"][i]
                is_corr = i in correct_set
                bar_cls = "dist-bar-correct" if is_corr else "dist-bar-normal"
                icon = "✅ " if is_corr else ""
                dist_rows_html += f"""
                <div class="dist-row">
                    <div class="dist-label-line">
                        <span>{icon}{get_option_letter(i)}. {esc(opt_text)}</span>
                        <span>{cnt} ({pct}%)</span>
                    </div>
                    <div class="dist-track">
                        <div class="{bar_cls}" style="width:{pct}%;"></div>
                    </div>
                </div>
                """
            render_html(f"""
            <div class="glass-card">
                <h3 style="margin:0 0 14px 0;">📊 התפלגות המענה ({stats['total_respondents']} ענו)</h3>
                {dist_rows_html}
            </div>
            """)

        with col_fast:
            fast_list = stats["fastest_top5"]
            if not fast_list:
                fast_html = '<p style="color:#94a3b8;">אף משתתף לא ענה נכונה על שאלה זו הפעם.</p>'
            else:
                fast_html = ""
                medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
                for r_idx, item in enumerate(fast_list):
                    fast_html += f"""
                    <div class="fast-row">
                        <span style="font-weight:800; font-size:1.08rem;">{medals[r_idx]} {esc(item['name'])}</span>
                        <span style="color:#6ee7b7; font-weight:700;">{item['time_taken']:.2f} שנ' &nbsp;|&nbsp; +{item['points']} נק'</span>
                    </div>
                    """
            render_html(f"""
            <div class="glass-card">
                <h3 style="margin:0 0 14px 0;">⚡ 5 העונים נכונה המהירים ביותר</h3>
                {fast_html}
            </div>
            """)

        is_last = (q_idx + 1 >= len(questions))
        next_label = "🏆 חשוף את שלושת המנצחים (פודיום)!" if is_last else "➡️ עבור לשאלה הבאה"
        if st.button(next_label, type="primary", width="stretch", key=f"host_next_{q_idx}"):
            store.next_step(code)
            st.rerun(scope="fragment")

    elif state == "PODIUM":
        leaderboard = get_leaderboard(room)
        step = room["podium_step"]

        if step >= 3 and not st.session_state.get(f"host_balloons_{code}"):
            st.balloons()
            st.session_state[f"host_balloons_{code}"] = True

        render_html("""
        <div class="glass-card" style="text-align:center;">
            <div class="badge-pill">🏆 סיכום המשחק</div>
            <h1 class="hero-title">פודיום המנצחים!</h1>
            <p class="hero-subtitle">כל הכבוד לכל המשתתפים בקורס 🎉</p>
        </div>
        """)

        def podium_card_html(rank_idx: int, css_cls: str, medal: str, label: str) -> str:
            if rank_idx >= len(leaderboard):
                return ""
            p = leaderboard[rank_idx]
            return f"""
            <div class="podium-col">
                <div class="podium-card {css_cls}">
                    <div class="podium-medal">{medal}</div>
                    <div style="font-size:0.95rem; font-weight:700; color:#e2e8f0; margin-bottom:4px;">{label}</div>
                    <div class="podium-name">{esc(p['name'])}</div>
                    <div class="podium-score">{p['score']:,} נקודות</div>
                </div>
            </div>
            """

        blocks = []
        if step >= 2:
            blocks.append(podium_card_html(1, "podium-2", "🥈", "מקום שני"))
        if step >= 3:
            blocks.append(podium_card_html(0, "podium-1", "🥇", "מקום ראשון — האלוף!"))
        if step >= 1:
            blocks.append(podium_card_html(2, "podium-3", "🥉", "מקום שלישי"))

        render_html(f'<div class="podium-container">{"".join(blocks)}</div>')

        if step < 3:
            if st.button("⏭️ חשוף את המקום הבא מיד", type="primary", width="stretch", key="host_podium_next"):
                store.advance_podium(code)
                st.rerun(scope="fragment")
        else:
            with st.expander("📊 טבלת הדירוג המלאה של כל המשתתפים", expanded=False):
                rows_html = ""
                for idx, p in enumerate(leaderboard):
                    rows_html += f"""
                    <div class="fast-row">
                        <span style="font-weight:800;">#{idx + 1} &nbsp; {esc(p['name'])}</span>
                        <span style="color:#fde68a; font-weight:800;">{p['score']:,} נק'</span>
                    </div>
                    """
                render_html(rows_html)


# ==========================================
# מסך שחקן בטלפון הנייד
# ==========================================
@st.fragment(run_every="1s")
def render_player_screen(code: str, player_id: str) -> None:
    room = store.get_room_snapshot(code)
    if not room or player_id not in room["players"]:
        render_html("""
        <div class="glass-card" style="text-align:center;">
            <h2>המשחק הסתיים או שהחדר נסגר</h2>
            <p style="color:#cbd5e1;">אפשר לחזור למסך הבית ולהצטרף למשחק חדש.</p>
        </div>
        """)
        if st.button("חזרה למסך הבית 🏠", type="primary", width="stretch", key="player_lost_home"):
            st.session_state["role"] = None
            st.session_state["player_room_code"] = None
            st.session_state["player_id"] = None
            st.query_params.clear()
            st.rerun()
        return

    player = room["players"][player_id]
    quiz = room["quiz"]
    state = room["state"]

    # סרגל מידע קומפקטי לנייד
    top1, top2 = st.columns([3, 1])
    with top1:
        render_html(f"""
        <div class="glass-card-compact" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <span style="font-weight:900; font-size:1.1rem;">👤 {esc(player['name'])}</span>
            <span class="badge-pill" style="margin:0;">⭐ {player['score']:,} נק'</span>
        </div>
        """)
    with top2:
        if st.button("יציאה 🚪", width="stretch", key="player_exit_btn"):
            st.session_state["role"] = None
            st.session_state["player_room_code"] = None
            st.session_state["player_id"] = None
            st.query_params.clear()
            st.rerun()

    # --- לובי שחקן ---
    if state == "LOBBY":
        render_html(f"""
        <div class="glass-card" style="text-align:center; padding: 36px 20px;">
            <div style="font-size:3rem; margin-bottom:10px;">⏳</div>
            <h2 style="margin:0 0 10px 0; font-weight:900;">אתה בפנים, {esc(player['name'])}!</h2>
            <p style="color:#cbd5e1; font-size:1.1rem; margin:0 0 14px 0;">
                מחובר לחידון: <b>{esc(quiz['title'])}</b> (קוד חדר {esc(code)})
            </p>
            <div class="badge-pill">ממתין שהמנחה יתחיל את המשחק...</div>
            <p style="color:#94a3b8; margin-top:16px;">כרגע בחדר: {len(room['players'])} משתתפים</p>
        </div>
        """)

    # --- שאלה פעילה בנייד (שאלה + תשובות על מסך הטלפון) ---
    elif state == "QUESTION":
        q_idx = room["current_q_idx"]
        questions = quiz["questions"]
        q = questions[q_idx]
        duration = int(q.get("time_limit") or quiz.get("global_time") or 20)
        elapsed = time.time() - room["question_start_time"]
        remaining = max(0.0, duration - elapsed)

        render_html(f"""
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <span class="badge-pill">שאלה {q_idx + 1} מתוך {len(questions)}</span>
            <span class="badge-pill">{esc(QUESTION_TYPES.get(q['type'], ''))}</span>
        </div>
        """)
        render_timer_bar(remaining, duration)
        render_question_type_banner(q["type"], is_player=True)

        render_html(f"""
        <div class="question-banner" style="padding:20px 18px; margin:10px 0 16px 0;">
            <p class="question-text-lg" style="font-size:1.35rem;">{esc(q['text'])}</p>
        </div>
        """)

        if q.get("image_data"):
            st.image(q["image_data"], width="stretch")

        my_ans = player["answers"].get(q_idx)
        if my_ans is not None:
            chosen_txt = " , ".join(
                f"{get_option_letter(i)}. {q['options'][i]}" for i in my_ans["selected"] if i < len(q["options"])
            )
            render_html(f"""
            <div class="glass-card" style="text-align:center; border-color: rgba(103, 232, 249, 0.55);">
                <div style="font-size:2.4rem; margin-bottom:6px;">⚡</div>
                <h3 style="margin:0 0 8px 0;">התשובה שלך נקלטה!</h3>
                <p style="color:#a5f3fc; font-weight:700; margin:0 0 8px 0;">בחרת: {esc(chosen_txt)}</p>
                <p style="color:#cbd5e1; margin:0;">זמן מענה: {my_ans['time_taken']:.2f} שנ' • ממתין לסיום השאלה...</p>
            </div>
            """)
        else:
            opts = q["options"]
            if q["type"] in ("multiple_choice", "true_false"):
                for idx, opt_text in enumerate(opts):
                    if st.button(
                        f"{get_option_letter(idx)}.  {opt_text}",
                        type="secondary",
                        width="stretch",
                        key=f"p_ans_{code}_{q_idx}_{idx}",
                    ):
                        ok, msg = store.submit_answer(code, player_id, q_idx, [idx])
                        if not ok:
                            st.warning(msg)
                        st.rerun(scope="fragment")
            else:
                selected_multi = []
                for idx, opt_text in enumerate(opts):
                    if st.checkbox(
                        f"{get_option_letter(idx)}. {opt_text}",
                        key=f"p_multi_{code}_{q_idx}_{idx}",
                    ):
                        selected_multi.append(idx)
                submit_label = (
                    f"שלח {len(selected_multi)} תשובות שנבחרו ✅"
                    if selected_multi
                    else "סמן תשובות למעלה ולחץ כאן לשליחה ✅"
                )
                if st.button(
                    submit_label,
                    type="primary",
                    width="stretch",
                    key=f"p_multi_submit_{code}_{q_idx}",
                ):
                    ok, msg = store.submit_answer(code, player_id, q_idx, selected_multi)
                    if not ok:
                        st.warning(msg)
                    st.rerun(scope="fragment")

    # --- תוצאות ביניים בנייד ---
    elif state == "RESULTS":
        q_idx = room["current_q_idx"]
        q = quiz["questions"][q_idx]
        my_ans = player["answers"].get(q_idx)
        correct_texts = " , ".join(
            f"{get_option_letter(i)}. {q['options'][i]}" for i in q["correct_indices"] if i < len(q["options"])
        )

        leaderboard = get_leaderboard(room)
        my_rank = next((i + 1 for i, p in enumerate(leaderboard) if p["id"] == player_id), "-")

        if my_ans and my_ans["is_correct"]:
            render_html(f"""
            <div class="feedback-correct">
                <div style="font-size:3rem; margin-bottom:6px;">🎉</div>
                <h2 style="margin:0 0 6px 0; font-weight:900;">כל הכבוד! תשובה נכונה</h2>
                <div style="font-size:1.5rem; font-weight:900; color:#6ee7b7;">+{my_ans['points']} נקודות</div>
                <p style="color:#e2e8f0; margin-top:8px;">
                    ענית תוך {my_ans['time_taken']:.2f} שנ' &nbsp;|&nbsp; מיקום נוכחי: #{my_rank} מתוך {len(leaderboard)}
                </p>
            </div>
            """)
        elif my_ans and my_ans.get("points", 0) > 0:
            render_html(f"""
            <div class="glass-card" style="text-align:center; background:linear-gradient(135deg, rgba(245,158,11,0.28), rgba(180,83,9,0.14)); border-color: rgba(251, 191, 36, 0.55);">
                <div style="font-size:3rem; margin-bottom:6px;">👍</div>
                <h2 style="margin:0 0 6px 0; font-weight:900;">תשובה חלקית</h2>
                <div style="font-size:1.5rem; font-weight:900; color:#fde68a;">+{my_ans['points']} נקודות</div>
                <p style="color:#fef3c7; font-weight:700; margin:8px 0;">התשובה הנכונה: {esc(correct_texts)}</p>
                <p style="color:#e2e8f0; margin:0;">
                    ענית תוך {my_ans['time_taken']:.2f} שנ' &nbsp;|&nbsp; מיקום נוכחי: #{my_rank} מתוך {len(leaderboard)}
                </p>
            </div>
            """)
        elif my_ans:
            render_html(f"""
            <div class="feedback-wrong">
                <div style="font-size:3rem; margin-bottom:6px;">😅</div>
                <h2 style="margin:0 0 6px 0; font-weight:900;">לא מדויק הפעם (+0 נק')</h2>
                <p style="color:#fecdd3; font-weight:700; margin:8px 0;">התשובה הנכונה: {esc(correct_texts)}</p>
                <p style="color:#e2e8f0; margin:0;">מיקום נוכחי: #{my_rank} מתוך {len(leaderboard)}</p>
            </div>
            """)
        else:
            render_html(f"""
            <div class="feedback-wrong">
                <div style="font-size:3rem; margin-bottom:6px;">⏰</div>
                <h2 style="margin:0 0 6px 0; font-weight:900;">נגמר הזמן! (+0 נק')</h2>
                <p style="color:#fecdd3; font-weight:700; margin:8px 0;">התשובה הנכונה: {esc(correct_texts)}</p>
                <p style="color:#e2e8f0; margin:0;">מיקום נוכחי: #{my_rank} מתוך {len(leaderboard)}</p>
            </div>
            """)

        render_html("""
        <div class="glass-card-compact" style="text-align:center; margin-top:16px;">
            <span style="color:#cbd5e1;">👀 הסתכלו על המסך המרכזי — ממתין שהמנחה יעבור לשאלה הבאה...</span>
        </div>
        """)

    # --- פודיום סיום בנייד ---
    elif state == "PODIUM":
        step = room["podium_step"]
        leaderboard = get_leaderboard(room)
        my_rank = next((i + 1 for i, p in enumerate(leaderboard) if p["id"] == player_id), len(leaderboard))

        if step < 3:
            render_html("""
            <div class="glass-card" style="text-align:center; padding:34px 20px;">
                <div style="font-size:3rem; margin-bottom:8px;">🥁</div>
                <h2 style="margin:0 0 8px 0; font-weight:900;">חשיפת המנצחים על המסך הגדול!</h2>
                <p style="color:#cbd5e1; margin:0;">העיניים למסך המקרן — מיד נדע מי כבש את הפודיום...</p>
            </div>
            """)
        else:
            if my_rank <= 3 and not st.session_state.get(f"player_balloons_{code}"):
                st.balloons()
                st.session_state[f"player_balloons_{code}"] = True

            medal_map = {1: "🥇 מקום ראשון!", 2: "🥈 מקום שני!", 3: "🥉 מקום שלישי!"}
            headline = medal_map.get(my_rank, f"סיימת במקום #{my_rank}")
            render_html(f"""
            <div class="glass-card" style="text-align:center; padding:34px 20px;">
                <div style="font-size:3.2rem; margin-bottom:8px;">🏆</div>
                <h1 class="hero-title" style="font-size:2.1rem;">{headline}</h1>
                <p style="font-size:1.3rem; font-weight:800; color:#fde68a; margin:8px 0;">
                    ניקוד סופי: {player['score']:,} נקודות
                </p>
                <p style="color:#cbd5e1; margin:0;">מתוך {len(leaderboard)} משתתפים בקורס 🎉</p>
            </div>
            """)


# ==========================================
# נקודת כניסה ראשית
# ==========================================
def main() -> None:
    init_session_state()
    restore_from_query_params()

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
