"""JARVIS Chat Module - Conversation management with AI."""
import json
from typing import Optional
from app.database import get_db
from app.models import new_id, now_iso


def create_chat(title: str = "New Chat") -> dict:
    chat_id = new_id()
    now = now_iso()
    with get_db() as db:
        db.execute(
            "INSERT INTO chats (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (chat_id, title, now, now)
        )
    return {"id": chat_id, "title": title, "created_at": now, "updated_at": now, "pinned": False, "archived": False}


def get_chats(search: Optional[str] = None, archived: bool = False) -> list[dict]:
    with get_db() as db:
        if search:
            rows = db.execute(
                "SELECT * FROM chats WHERE archived = ? AND title LIKE ? ORDER BY updated_at DESC",
                (int(archived), f"%{search}%")
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT * FROM chats WHERE archived = ? ORDER BY updated_at DESC",
                (int(archived),)
            ).fetchall()
        chats = []
        for row in rows:
            chat = dict(row)
            chat["pinned"] = bool(chat["pinned"])
            chat["archived"] = bool(chat["archived"])
            last_msg = db.execute(
                "SELECT content FROM messages WHERE chat_id = ? ORDER BY timestamp DESC LIMIT 1",
                (chat["id"],)
            ).fetchone()
            chat["last_message"] = last_msg["content"][:100] if last_msg else None
            chats.append(chat)
        return chats


def get_chat(chat_id: str) -> Optional[dict]:
    with get_db() as db:
        row = db.execute("SELECT * FROM chats WHERE id = ?", (chat_id,)).fetchone()
        if row:
            chat = dict(row)
            chat["pinned"] = bool(chat["pinned"])
            chat["archived"] = bool(chat["archived"])
            return chat
    return None


def update_chat(chat_id: str, title: Optional[str] = None, pinned: Optional[bool] = None, archived: Optional[bool] = None) -> Optional[dict]:
    with get_db() as db:
        updates = []
        params = []
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if pinned is not None:
            updates.append("pinned = ?")
            params.append(int(pinned))
        if archived is not None:
            updates.append("archived = ?")
            params.append(int(archived))
        if updates:
            updates.append("updated_at = ?")
            params.append(now_iso())
            params.append(chat_id)
            db.execute(f"UPDATE chats SET {', '.join(updates)} WHERE id = ?", params)
    return get_chat(chat_id)


def delete_chat(chat_id: str) -> bool:
    with get_db() as db:
        db.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
        return True


def get_messages(chat_id: str) -> list[dict]:
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM messages WHERE chat_id = ? ORDER BY timestamp ASC",
            (chat_id,)
        ).fetchall()
        return [
            {**dict(row), "metadata": json.loads(row["metadata"])}
            for row in rows
        ]


def add_message(chat_id: str, role: str, content: str, metadata: dict = None) -> dict:
    msg_id = new_id()
    now = now_iso()
    meta_json = json.dumps(metadata or {})
    with get_db() as db:
        db.execute(
            "INSERT INTO messages (id, chat_id, role, content, timestamp, metadata) VALUES (?, ?, ?, ?, ?, ?)",
            (msg_id, chat_id, role, content, now, meta_json)
        )
        db.execute("UPDATE chats SET updated_at = ? WHERE id = ?", (now, chat_id))
    return {"id": msg_id, "chat_id": chat_id, "role": role, "content": content, "timestamp": now, "metadata": metadata or {}}


def generate_ai_response(chat_id: str, user_message: str, model: Optional[str] = None) -> dict:
    """Generate AI response. In production, this connects to Ollama/local models."""
    messages = get_messages(chat_id)
    # Build context from recent messages for future model integration
    _context = "\n".join([f"{m['role']}: {m['content']}" for m in messages[-10:]])  # noqa: F841

    # Determine response based on message content
    lower_msg = user_message.lower()

    if any(word in lower_msg for word in ["hello", "hi", "hey", "greetings"]):
        response = "Hello! I'm JARVIS, your advanced AI assistant. I can help you with coding, research, PC automation, project building, and much more. What would you like to work on today?"
    elif any(word in lower_msg for word in ["create", "build", "make"]) and any(word in lower_msg for word in ["project", "app", "website", "application"]):
        response = """I'll help you build that! Let me plan the architecture:

**Project Plan:**
1. Setting up project structure
2. Creating the necessary files and components
3. Installing dependencies
4. Configuring the build system
5. Running initial tests

I'm ready to start building. The Planner and Coder agents are activated. Shall I proceed with the implementation?"""
    elif any(word in lower_msg for word in ["debug", "fix", "error", "bug"]):
        response = """I'll analyze the issue. The Debugger Agent is activated.

**Debugging Steps:**
1. Analyzing the error context
2. Identifying potential root causes
3. Generating fix suggestions
4. Testing the proposed solutions

Please share the error message or code snippet, and I'll help resolve it."""
    elif any(word in lower_msg for word in ["research", "find", "search", "look up"]):
        response = """The Research Agent is now active. I'll conduct a thorough investigation.

**Research Plan:**
1. Gathering information from multiple sources
2. Analyzing and cross-referencing data
3. Synthesizing findings
4. Preparing a structured report

What specific topic would you like me to research?"""
    elif any(word in lower_msg for word in ["explain", "what is", "how does", "teach"]):
        response = """I'd be happy to explain! Let me break this down for you in a clear and structured way.

The Learning Mode is active. I can provide:
- Detailed explanations with examples
- Code demonstrations
- Interactive exercises
- Step-by-step tutorials

What specific concept would you like me to explain?"""
    elif any(word in lower_msg for word in ["open", "close", "launch", "run"]) and any(word in lower_msg for word in ["app", "application", "program", "browser"]):
        response = """PC Automation module activated. I can control your system:

- Open/close applications
- Manage files and folders
- Control system settings
- Execute commands

I'll execute the requested action. Please confirm to proceed."""
    else:
        response = """I've analyzed your request. Here's my response:

Based on your input, I can assist with this in several ways. My available capabilities include:

- **Code Generation**: I can write, review, and optimize code
- **Project Building**: Autonomous project creation and debugging
- **Research**: Deep analysis from multiple sources
- **PC Automation**: System control and task automation
- **Document Analysis**: Process and summarize documents

How would you like me to proceed with your request?"""

    return add_message(chat_id, "assistant", response, {"model": model or "llama"})
