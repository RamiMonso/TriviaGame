import copy
import json
import random
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

import streamlit as st

QUIZZES_DIR = Path("quizzes")

QUESTION_TYPES = {
    "multiple_choice": "שאלה אמריקאית (תשובה אחת נכונה)",
    "true_false": "נכון / לא נכון",
    "multi_select": "בחירה מרובה (כמה תשובות נכונות)",
}

DEFAULT_SAMPLE_QUIZ = {
    "id": "demo-course-quiz",
    "title": "שאלון סיכום קורס לדוגמה",
    "description": "שאלון מוכן לבדיקה המדגים את כל סוגי השאלות והזמנים.",
    "global_time": 20,
    "questions": [
        {
            "id": "q1",
            "type": "multiple_choice",
            "text": "איזה עיקרון מבטיח שהצוות יזהה תקלות מוקדם ככל האפשר?",
            "options": [
                "דחיית בדיקות לסוף הפרויקט",
                "משוב מהיר ובדיקות רציפות (Shift Left)",
                "הימנעות מתיעוד תהליכים",
                "התעלמות מהערות המשתמשים",
            ],
            "correct_indices": [1],
            "time_limit": None,
            "image_data": None,
        },
        {
            "id": "q2",
            "type": "true_false",
            "text": "נכון או לא נכון: תקשורת פתוחה ושקופה בצוות מקטינה טעויות חוזרות.",
            "options": ["נכון", "לא נכון"],
            "correct_indices": [0],
            "time_limit": 15,
            "image_data": None,
        },
        {
            "id": "q3",
            "type": "multi_select",
            "text": "אילו מהבאים נחשבים להרגלים מנצחים בסיכום תהליך למידה? (בחרו את כל התשובות הנכונות)",
            "options": [
                "הפקת לקחים מסודרת",
                "תרגול מעשי של החומר",
                "שינון בלי הבנה",
                "שיתוף ידע עם עמיתים",
            ],
            "correct_indices": [0, 1, 3],
            "time_limit": 30,
            "image_data": None,
        },
    ],
}


# מסך פתוח מתרענן בכל שנייה. בלי רענון לאורך הזמן הזה המשתתף נחשב מנותק
AWAY_AFTER_SECONDS = 6


class GameStore:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.quizzes: dict[str, dict] = {}
        self.rooms: dict[str, dict] = {}
        self._load_initial_quizzes()

    def _load_initial_quizzes(self) -> None:
        QUIZZES_DIR.mkdir(parents=True, exist_ok=True)
        loaded_any = False
        for path in sorted(QUIZZES_DIR.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if self._is_valid_quiz(data):
                    qid = str(data["id"])
                    self.quizzes[qid] = data
                    loaded_any = True
            except Exception:
                continue

        if not loaded_any:
            demo = copy.deepcopy(DEFAULT_SAMPLE_QUIZ)
            self.quizzes[demo["id"]] = demo
            try:
                (QUIZZES_DIR / f"{demo['id']}.json").write_text(
                    json.dumps(demo, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            except Exception:
                pass

    @staticmethod
    def _is_valid_quiz(data: dict) -> bool:
        return (
            isinstance(data, dict)
            and isinstance(data.get("title"), str)
            and isinstance(data.get("questions"), list)
            and bool(data.get("id"))
        )

    def list_quizzes(self) -> list[dict]:
        with self.lock:
            return [copy.deepcopy(q) for q in self.quizzes.values()]

    def get_quiz(self, quiz_id: str) -> Optional[dict]:
        with self.lock:
            q = self.quizzes.get(quiz_id)
            return copy.deepcopy(q) if q else None

    def save_quiz(self, quiz_data: dict) -> dict:
        with self.lock:
            saved = copy.deepcopy(quiz_data)
            if not saved.get("id"):
                saved["id"] = f"quiz-{uuid.uuid4().hex[:8]}"
            self.quizzes[saved["id"]] = saved
            try:
                QUIZZES_DIR.mkdir(parents=True, exist_ok=True)
                (QUIZZES_DIR / f"{saved['id']}.json").write_text(
                    json.dumps(saved, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            except Exception:
                pass
            return copy.deepcopy(saved)

    def delete_quiz(self, quiz_id: str) -> None:
        with self.lock:
            self.quizzes.pop(quiz_id, None)
            try:
                target = QUIZZES_DIR / f"{quiz_id}.json"
                if target.exists():
                    target.unlink()
            except Exception:
                pass

    def import_quiz_json(self, raw_bytes: bytes) -> tuple[bool, str, Optional[dict]]:
        try:
            data = json.loads(raw_bytes.decode("utf-8"))
        except Exception:
            return False, "הקובץ אינו קובץ JSON תקין.", None

        if not isinstance(data, dict) or not data.get("title") or not isinstance(data.get("questions"), list):
            return False, "מבנה השאלון בקובץ אינו תקין.", None

        if not data.get("id"):
            data["id"] = f"quiz-{uuid.uuid4().hex[:8]}"
        if "global_time" not in data:
            data["global_time"] = 20

        saved = self.save_quiz(data)
        return True, "השאלון נטען בהצלחה!", saved

    # --- ניהול חדרים ---

    def create_room(self, quiz_id: str) -> Optional[str]:
        with self.lock:
            quiz = self.quizzes.get(quiz_id)
            if not quiz or not quiz.get("questions"):
                return None

            code = None
            for _ in range(50):
                candidate = str(random.randint(1000, 9999))
                if candidate not in self.rooms:
                    code = candidate
                    break
            if not code:
                code = str(random.randint(10000, 99999))

            self.rooms[code] = {
                "code": code,
                "quiz": copy.deepcopy(quiz),
                "state": "LOBBY",  # LOBBY | QUESTION | RESULTS | PODIUM
                "current_q_idx": 0,
                "question_start_time": 0.0,
                "question_end_time": None,
                "players": {},
                "podium_step": 0,
                "podium_last_step_time": 0.0,
                "created_at": time.time(),
            }
            return code

    def list_rooms(self) -> list[dict]:
        """חדרים פתוחים, מהחדש לישן."""
        with self.lock:
            rows = [
                {"code": r["code"], "title": r["quiz"]["title"], "state": r["state"], "players": len(r["players"])}
                for r in sorted(self.rooms.values(), key=lambda r: -r["created_at"])
            ]
        return rows

    def touch_player(self, code: str, pid: str) -> None:
        """מסמן שהמסך של המשתתף פתוח כרגע."""
        with self.lock:
            player = self.rooms.get(code, {}).get("players", {}).get(pid)
            if player:
                player["last_seen"] = time.time()

    def find_away_player(self, code: str, name: str) -> Optional[str]:
        """משתתף בשם הזה שהמסך שלו אינו פתוח כרגע, ולכן אפשר להציע לו לחזור."""
        wanted = " ".join(name.strip().split())[:24].lower()
        with self.lock:
            for p in self.rooms.get(code.strip(), {}).get("players", {}).values():
                if wanted and p["name"].lower() == wanted and time.time() - p.get("last_seen", 0) > AWAY_AFTER_SECONDS:
                    return p["id"]
        return None

    def close_room(self, code: str) -> None:
        with self.lock:
            self.rooms.pop(code, None)

    def _sync_room_unlocked(self, room: dict) -> None:
        now = time.time()
        state = room["state"]

        if state == "QUESTION":
            q_idx = room["current_q_idx"]
            questions = room["quiz"]["questions"]
            if q_idx >= len(questions):
                room["state"] = "PODIUM"
                room["podium_step"] = 1
                room["podium_last_step_time"] = now
                return

            q = questions[q_idx]
            duration = int(q.get("time_limit") or room["quiz"].get("global_time") or 20)
            elapsed = now - room["question_start_time"]

            players = room["players"]
            all_answered = (
                len(players) > 0
                and all(q_idx in p["answers"] for p in players.values())
            )

            if elapsed >= duration or all_answered:
                room["state"] = "RESULTS"
                room["question_end_time"] = now

        elif state == "PODIUM":
            if room["podium_step"] < 3 and (now - room["podium_last_step_time"] >= 2.8):
                room["podium_step"] += 1
                room["podium_last_step_time"] = now

    def get_room_snapshot(self, code: str) -> Optional[dict]:
        with self.lock:
            room = self.rooms.get(code)
            if not room:
                return None
            self._sync_room_unlocked(room)
            # נקרא פעם בשנייה מכל טלפון. השאלון לא משתנה במהלך משחק, ולכן מעתיקים רק את מה שמשתנה
            snap = dict(room)
            snap["players"] = {pid: {**p, "answers": dict(p["answers"])} for pid, p in room["players"].items()}
            return snap

    def join_room(
        self, code: str, name: str, existing_pid: Optional[str] = None
    ) -> tuple[bool, str, Optional[str]]:
        clean_code = code.strip()
        clean_name = " ".join(name.strip().split())

        with self.lock:
            room = self.rooms.get(clean_code)
            if not room:
                return False, "קוד החדר לא נמצא. בדוק את הקוד ונסה שוב.", None

            if existing_pid and existing_pid in room["players"]:
                return True, "התחברת מחדש למשחק!", existing_pid

            if not clean_name:
                return False, "אנא הזן שם שחקן כדי להיכנס.", None

            if len(clean_name) > 24:
                clean_name = clean_name[:24]

            if room["state"] == "PODIUM":
                return False, "המשחק בחדר זה כבר הסתיים.", None

            for p in room["players"].values():
                if p["name"].lower() == clean_name.lower():
                    return False, "השם הזה כבר קיים בחדר. בחר שם אחר או הוסף אות/מספר.", None

            pid = uuid.uuid4().hex[:10]
            room["players"][pid] = {
                "id": pid,
                "name": clean_name,
                "score": 0,
                "total_time": 0.0,
                "answers": {},
                "joined_at": time.time(),
            }
            return True, "הצטרפת בהצלחה!", pid

    def start_game(self, code: str) -> bool:
        with self.lock:
            room = self.rooms.get(code)
            if not room or room["state"] != "LOBBY":
                return False
            if not room["quiz"]["questions"]:
                return False
            room["state"] = "QUESTION"
            room["current_q_idx"] = 0
            room["question_start_time"] = time.time()
            room["question_end_time"] = None
            return True

    def force_end_question(self, code: str) -> bool:
        with self.lock:
            room = self.rooms.get(code)
            if not room or room["state"] != "QUESTION":
                return False
            room["state"] = "RESULTS"
            room["question_end_time"] = time.time()
            return True

    def next_step(self, code: str) -> bool:
        with self.lock:
            room = self.rooms.get(code)
            if not room or room["state"] != "RESULTS":
                return False
            total_q = len(room["quiz"]["questions"])
            if room["current_q_idx"] + 1 < total_q:
                room["current_q_idx"] += 1
                room["state"] = "QUESTION"
                room["question_start_time"] = time.time()
                room["question_end_time"] = None
            else:
                room["state"] = "PODIUM"
                room["podium_step"] = 1
                room["podium_last_step_time"] = time.time()
            return True

    def advance_podium(self, code: str, step: Optional[int] = None) -> None:
        with self.lock:
            room = self.rooms.get(code)
            if not room or room["state"] != "PODIUM":
                return
            if step is not None:
                room["podium_step"] = max(1, min(3, step))
            elif room["podium_step"] < 3:
                room["podium_step"] += 1
            room["podium_last_step_time"] = time.time()

    def submit_answer(
        self, code: str, player_id: str, q_idx: int, selected_indices: list[int]
    ) -> tuple[bool, str]:
        with self.lock:
            room = self.rooms.get(code)
            if not room:
                return False, "החדר נסגר."
            self._sync_room_unlocked(room)

            if room["state"] != "QUESTION" or room["current_q_idx"] != q_idx:
                return False, "הזמן לשאלה זו כבר הסתיים."

            player = room["players"].get(player_id)
            if not player:
                return False, "השחקן לא נמצא בחדר."

            if q_idx in player["answers"]:
                return False, "כבר שלחת תשובה לשאלה זו."

            if not selected_indices:
                return False, "יש לבחור לפחות תשובה אחת."

            q = room["quiz"]["questions"][q_idx]
            duration = int(q.get("time_limit") or room["quiz"].get("global_time") or 20)
            time_taken = max(0.05, min(float(duration), time.time() - room["question_start_time"]))

            clean_selected = sorted(set(int(i) for i in selected_indices))
            selected_set = set(clean_selected)
            correct_set = set(int(i) for i in q["correct_indices"])
            is_correct = selected_set == correct_set

            ratio = max(0.0, min(1.0, 1.0 - (time_taken / float(duration))))
            speed_points = 500 + 500 * ratio

            if is_correct:
                points = round(speed_points)
                is_partial = False
            elif q.get("type") == "multi_select" and correct_set:
                correct_selected = len(selected_set & correct_set)
                wrong_selected = len(selected_set - correct_set)
                partial_ratio = max(0.0, (correct_selected - wrong_selected) / float(len(correct_set)))
                points = round(partial_ratio * speed_points)
                is_partial = points > 0
            else:
                points = 0
                is_partial = False

            player["answers"][q_idx] = {
                "selected": clean_selected,
                "is_correct": is_correct,
                "is_partial": is_partial,
                "time_taken": round(time_taken, 2),
                "points": points,
            }
            player["score"] += points
            if is_correct:
                player["total_time"] += time_taken

            self._sync_room_unlocked(room)
            return True, "תשובתך נקלטה!"


@st.cache_resource
def get_game_store() -> GameStore:
    # להעלות את המספר כשמוסיפים יכולות ל-GameStore, כדי שהשרת לא ימשיך עם מופע ישן מהזיכרון
    store_version = 2  # noqa: F841
    return GameStore()


def compute_question_results(room: dict, q_idx: int) -> dict:
    q = room["quiz"]["questions"][q_idx]
    options = q["options"]
    counts = [0] * len(options)
    total_respondents = 0
    correct_responders = []

    for player in room["players"].values():
        ans = player["answers"].get(q_idx)
        if not ans:
            continue
        total_respondents += 1
        for idx in ans["selected"]:
            if 0 <= idx < len(counts):
                counts[idx] += 1
        if ans["is_correct"]:
            correct_responders.append(
                {
                    "id": player["id"],
                    "name": player["name"],
                    "time_taken": ans["time_taken"],
                    "points": ans["points"],
                }
            )

    correct_responders.sort(key=lambda item: (item["time_taken"], -item["points"], item["name"]))
    percentages = [
        round((c / total_respondents) * 100) if total_respondents > 0 else 0
        for c in counts
    ]

    return {
        "counts": counts,
        "percentages": percentages,
        "total_respondents": total_respondents,
        "fastest_top5": correct_responders[:5],
        "correct_indices": [int(i) for i in q["correct_indices"]],
    }


def get_leaderboard(room: dict) -> list[dict]:
    players = list(room["players"].values())
    players.sort(key=lambda p: (-p["score"], p["total_time"], p["joined_at"]))
    return players
