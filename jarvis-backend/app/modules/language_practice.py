"""JARVIS Language Practice Module - Practice English (Indian), Tamil, Hindi."""
import json
from app.database import get_db
from app.models import new_id, now_iso


LANGUAGE_DATA = {
    "english_indian": {
        "name": "English (Indian)",
        "greetings": ["Hello!", "Good morning!", "Namaste!", "How are you doing?"],
        "phrases": [
            {"phrase": "Could you please help me?", "translation": "Kya aap meri madad kar sakte hain?", "context": "Requesting help"},
            {"phrase": "I would like to order food", "translation": "Main khana order karna chahunga", "context": "Restaurant"},
            {"phrase": "What is the time?", "translation": "Kya samay hua hai?", "context": "Daily conversation"},
        ],
        "grammar_rules": [
            {"rule": "Present Continuous Tense", "example": "I am going to the market", "explanation": "Used for ongoing actions"},
            {"rule": "Past Simple Tense", "example": "I went to school yesterday", "explanation": "Used for completed past actions"},
        ],
        "exercises": [
            {"type": "fill_blank", "question": "I ___ going to the market.", "answer": "am", "hint": "present continuous"},
            {"type": "translate", "question": "Translate: Mera naam JARVIS hai", "answer": "My name is JARVIS"},
            {"type": "grammar", "question": "Correct: 'He go to school everyday'", "answer": "He goes to school everyday"},
        ]
    },
    "tamil": {
        "name": "Tamil",
        "greetings": ["Vanakkam!", "Kalai Vanakkam!", "Nalla irukeenga?"],
        "phrases": [
            {"phrase": "Vanakkam", "translation": "Hello/Greetings", "context": "Greeting"},
            {"phrase": "Nandri", "translation": "Thank you", "context": "Gratitude"},
            {"phrase": "Eppadi irukeenga?", "translation": "How are you?", "context": "Daily conversation"},
            {"phrase": "Enna vilai?", "translation": "What is the price?", "context": "Shopping"},
            {"phrase": "Enakku puriyadhu", "translation": "I don't understand", "context": "Communication"},
        ],
        "grammar_rules": [
            {"rule": "Subject-Object-Verb order", "example": "Naan saapadu saapiden (I food eat)", "explanation": "Tamil follows SOV word order"},
            {"rule": "Agglutinative suffixes", "example": "veedu (house), veetil (in the house)", "explanation": "Suffixes modify meaning"},
        ],
        "exercises": [
            {"type": "translate", "question": "Translate to Tamil: Thank you", "answer": "Nandri"},
            {"type": "fill_blank", "question": "___ irukeenga? (How are you?)", "answer": "Eppadi"},
            {"type": "vocabulary", "question": "What does 'Vanakkam' mean?", "answer": "Hello/Greetings"},
        ]
    },
    "hindi": {
        "name": "Hindi",
        "greetings": ["Namaste!", "Namaskar!", "Kaise ho?", "Aap kaise hain?"],
        "phrases": [
            {"phrase": "Namaste", "translation": "Hello/Greetings", "context": "Greeting"},
            {"phrase": "Dhanyavaad", "translation": "Thank you", "context": "Gratitude"},
            {"phrase": "Aap kaise hain?", "translation": "How are you?", "context": "Formal greeting"},
            {"phrase": "Mujhe samajh nahi aaya", "translation": "I didn't understand", "context": "Communication"},
            {"phrase": "Kitne ka hai?", "translation": "How much does it cost?", "context": "Shopping"},
        ],
        "grammar_rules": [
            {"rule": "Subject-Object-Verb order", "example": "Main khana khata hoon (I food eat)", "explanation": "Hindi follows SOV word order"},
            {"rule": "Gender in nouns", "example": "ladka (boy) - masculine, ladki (girl) - feminine", "explanation": "Nouns have grammatical gender"},
            {"rule": "Postpositions", "example": "ghar mein (in the house)", "explanation": "Hindi uses postpositions instead of prepositions"},
        ],
        "exercises": [
            {"type": "translate", "question": "Translate to Hindi: How are you?", "answer": "Aap kaise hain?"},
            {"type": "fill_blank", "question": "Mera ___ JARVIS hai (My name is JARVIS)", "answer": "naam"},
            {"type": "vocabulary", "question": "What does 'Dhanyavaad' mean?", "answer": "Thank you"},
        ]
    }
}


class LanguagePractice:
    """Language practice system for English (Indian), Tamil, and Hindi."""

    def create_session(self, target_language: str, level: str = "beginner") -> dict:
        """Create a new language practice session."""
        session_id = new_id()
        now = now_iso()
        lang_key = target_language.lower().replace(" ", "_").replace("(", "").replace(")", "")

        lang_data = LANGUAGE_DATA.get(lang_key, LANGUAGE_DATA.get("hindi"))
        exercises = json.dumps(lang_data.get("exercises", []))

        with get_db() as db:
            db.execute(
                "INSERT INTO language_sessions (id, target_language, level, progress, exercises, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (session_id, target_language, level, 0, exercises, now, now)
            )

        return {
            "id": session_id,
            "target_language": target_language,
            "language_name": lang_data.get("name", target_language),
            "level": level,
            "greeting": lang_data["greetings"][0] if lang_data.get("greetings") else "Hello!",
            "total_exercises": len(lang_data.get("exercises", [])),
            "created_at": now
        }

    def get_sessions(self) -> list[dict]:
        """Get all language sessions."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM language_sessions ORDER BY updated_at DESC").fetchall()
            return [{**dict(row), "exercises": json.loads(row["exercises"])} for row in rows]

    def practice(self, session_id: str, user_input: str, practice_type: str = "conversation") -> dict:
        """Practice language skills."""
        with get_db() as db:
            row = db.execute("SELECT * FROM language_sessions WHERE id = ?", (session_id,)).fetchone()
            if not row:
                return {"status": "error", "message": "Session not found"}

            lang = row["target_language"].lower().replace(" ", "_").replace("(", "").replace(")", "")
            lang_data = LANGUAGE_DATA.get(lang, LANGUAGE_DATA.get("hindi"))

            if practice_type == "conversation":
                return self._conversation_practice(user_input, lang_data)
            elif practice_type == "pronunciation":
                return self._pronunciation_feedback(user_input, lang_data)
            elif practice_type == "grammar":
                return self._grammar_correction(user_input, lang_data)
            else:
                return self._conversation_practice(user_input, lang_data)

    def _conversation_practice(self, user_input: str, lang_data: dict) -> dict:
        return {
            "type": "conversation",
            "user_input": user_input,
            "response": f"Great job! In {lang_data['name']}, that's a good attempt. Let me help you improve.",
            "corrections": [],
            "suggestions": [
                f"Try using: {lang_data['phrases'][0]['phrase']}",
                f"Practice: {lang_data['phrases'][1]['phrase']}"
            ] if lang_data.get("phrases") else [],
            "score": 80
        }

    def _pronunciation_feedback(self, user_input: str, lang_data: dict) -> dict:
        return {
            "type": "pronunciation",
            "user_input": user_input,
            "feedback": "Good pronunciation! Pay attention to the following sounds.",
            "areas_to_improve": [
                "Vowel sounds - practice longer vowels",
                "Consonant clusters - slow down and articulate clearly"
            ],
            "score": 75,
            "tips": ["Practice speaking slowly first", "Listen to native speakers", "Record yourself and compare"]
        }

    def _grammar_correction(self, user_input: str, lang_data: dict) -> dict:
        return {
            "type": "grammar",
            "user_input": user_input,
            "corrected": user_input,
            "corrections": [],
            "grammar_rules_applied": [rule["rule"] for rule in lang_data.get("grammar_rules", [])[:2]],
            "score": 85,
            "explanation": "Your grammar is mostly correct. Keep practicing the sentence structures."
        }

    def get_exercises(self, language: str) -> list[dict]:
        """Get exercises for a language."""
        lang_key = language.lower().replace(" ", "_").replace("(", "").replace(")", "")
        lang_data = LANGUAGE_DATA.get(lang_key, {})
        return lang_data.get("exercises", [])

    def get_phrases(self, language: str) -> list[dict]:
        """Get common phrases for a language."""
        lang_key = language.lower().replace(" ", "_").replace("(", "").replace(")", "")
        lang_data = LANGUAGE_DATA.get(lang_key, {})
        return lang_data.get("phrases", [])

    def get_available_languages(self) -> list[dict]:
        """Get list of available languages."""
        return [
            {"id": key, "name": data["name"], "phrases": len(data.get("phrases", [])),
             "exercises": len(data.get("exercises", []))}
            for key, data in LANGUAGE_DATA.items()
        ]


language_practice = LanguagePractice()
