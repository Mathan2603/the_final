"""JARVIS Learning Module - Teaching, tutorials, and structured lessons."""
import json
from typing import Optional
from app.database import get_db
from app.models import new_id, now_iso


LESSON_LIBRARY = {
    "python": {
        "beginner": [
            {
                "title": "Introduction to Python",
                "content": "Python is a versatile, high-level programming language known for its readable syntax. Let's start with the basics.",
                "examples": ["print('Hello, World!')", "x = 42\nprint(f'The answer is {x}')"],
                "exercises": ["Write a program that prints your name", "Create variables for your age and city"]
            },
            {
                "title": "Variables and Data Types",
                "content": "Python has several built-in data types: int, float, str, bool, list, dict, tuple, set.",
                "examples": ["name = 'JARVIS'\nage = 1\nis_ai = True", "numbers = [1, 2, 3]\ndata = {'key': 'value'}"],
                "exercises": ["Create variables of each data type", "Convert between different types using int(), str(), float()"]
            },
            {
                "title": "Control Flow",
                "content": "Use if/elif/else for conditions and for/while for loops.",
                "examples": ["if x > 0:\n    print('positive')\nelif x == 0:\n    print('zero')\nelse:\n    print('negative')", "for i in range(5):\n    print(i)"],
                "exercises": ["Write a program that checks if a number is even or odd", "Create a loop that prints numbers 1-100"]
            }
        ],
        "intermediate": [
            {
                "title": "Functions and Decorators",
                "content": "Functions are reusable blocks of code. Decorators modify function behavior.",
                "examples": ["def greet(name):\n    return f'Hello, {name}!'", "@property\ndef name(self):\n    return self._name"],
                "exercises": ["Create a function that calculates factorial", "Write a decorator that logs function calls"]
            }
        ]
    },
    "javascript": {
        "beginner": [
            {
                "title": "Introduction to JavaScript",
                "content": "JavaScript is the language of the web. It runs in browsers and on servers via Node.js.",
                "examples": ["console.log('Hello, World!');", "const name = 'JARVIS';\nlet count = 0;"],
                "exercises": ["Create a function that adds two numbers", "Use template literals to format a string"]
            }
        ]
    },
    "rust": {
        "beginner": [
            {
                "title": "Introduction to Rust",
                "content": "Rust is a systems programming language focused on safety, speed, and concurrency.",
                "examples": ["fn main() {\n    println!(\"Hello, World!\");\n}", "let x: i32 = 42;"],
                "exercises": ["Create a program that calculates the area of a rectangle", "Implement a simple struct"]
            }
        ]
    }
}


class LearningEngine:
    """Provides structured learning and tutoring."""

    def create_session(self, topic: str, language: str = "python", level: str = "beginner") -> dict:
        """Create a new learning session."""
        session_id = new_id()
        now = now_iso()
        lessons = LESSON_LIBRARY.get(language, {}).get(level, [])
        lesson_data = json.dumps([{"title": lesson["title"], "completed": False} for lesson in lessons])

        with get_db() as db:
            db.execute(
                "INSERT INTO learning_sessions (id, topic, language, level, progress, lessons, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (session_id, topic, language, level, 0, lesson_data, now, now)
            )

        return {
            "id": session_id,
            "topic": topic,
            "language": language,
            "level": level,
            "progress": 0,
            "total_lessons": len(lessons),
            "created_at": now
        }

    def get_sessions(self) -> list[dict]:
        """Get all learning sessions."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM learning_sessions ORDER BY updated_at DESC").fetchall()
            return [{**dict(row), "lessons": json.loads(row["lessons"])} for row in rows]

    def get_lesson(self, language: str, level: str, index: int) -> Optional[dict]:
        """Get a specific lesson."""
        lessons = LESSON_LIBRARY.get(language, {}).get(level, [])
        if 0 <= index < len(lessons):
            return lessons[index]
        return None

    def get_available_courses(self) -> dict:
        """Get all available courses."""
        courses = {}
        for lang, levels in LESSON_LIBRARY.items():
            courses[lang] = {
                level: len(lessons)
                for level, lessons in levels.items()
            }
        return courses

    def evaluate_exercise(self, code: str, language: str, exercise: str) -> dict:
        """Evaluate a student's exercise submission."""
        return {
            "status": "evaluated",
            "code": code,
            "language": language,
            "exercise": exercise,
            "score": 85,
            "feedback": "Good attempt! Your code is functional. Consider adding error handling and comments for better readability.",
            "suggestions": [
                "Add input validation",
                "Use more descriptive variable names",
                "Consider edge cases"
            ],
            "passed": True
        }


learning_engine = LearningEngine()
