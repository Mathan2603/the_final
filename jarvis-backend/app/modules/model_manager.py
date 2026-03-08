"""JARVIS Model Manager - Dynamic model selection and management."""
from typing import Optional


AVAILABLE_MODELS = {
    "llama": {
        "id": "llama",
        "name": "Llama 3.1",
        "type": "chat",
        "size": "8B",
        "description": "General conversation and reasoning",
        "provider": "ollama",
        "status": "available",
        "is_default": True
    },
    "deepseek-coder": {
        "id": "deepseek-coder",
        "name": "DeepSeek Coder V2",
        "type": "code",
        "size": "6.7B",
        "description": "Code generation and analysis",
        "provider": "ollama",
        "status": "available",
        "is_default": False
    },
    "nomic-embed": {
        "id": "nomic-embed",
        "name": "Nomic Embed Text",
        "type": "embedding",
        "size": "137M",
        "description": "Text embeddings for RAG and search",
        "provider": "ollama",
        "status": "available",
        "is_default": False
    },
    "llava": {
        "id": "llava",
        "name": "LLaVA",
        "type": "vision",
        "size": "7B",
        "description": "Vision and image understanding",
        "provider": "ollama",
        "status": "available",
        "is_default": False
    },
    "mistral": {
        "id": "mistral",
        "name": "Mistral 7B",
        "type": "chat",
        "size": "7B",
        "description": "Fast general-purpose model",
        "provider": "ollama",
        "status": "available",
        "is_default": False
    },
    "codellama": {
        "id": "codellama",
        "name": "Code Llama",
        "type": "code",
        "size": "7B",
        "description": "Meta's code generation model",
        "provider": "ollama",
        "status": "available",
        "is_default": False
    },
    "phi3": {
        "id": "phi3",
        "name": "Phi-3 Mini",
        "type": "chat",
        "size": "3.8B",
        "description": "Compact but powerful reasoning model",
        "provider": "ollama",
        "status": "available",
        "is_default": False
    }
}

# Task-type to default model mapping
TASK_MODEL_MAP = {
    "chat": "llama",
    "code": "deepseek-coder",
    "embedding": "nomic-embed",
    "vision": "llava",
    "reasoning": "llama",
    "research": "llama",
    "debug": "deepseek-coder"
}


class ModelManager:
    """Manages AI model selection and configuration."""

    def __init__(self):
        self.models = dict(AVAILABLE_MODELS)
        self.task_map = dict(TASK_MODEL_MAP)
        self.active_models: dict[str, str] = {}

    def get_models(self) -> list[dict]:
        """Get all available models."""
        return list(self.models.values())

    def get_model(self, model_id: str) -> Optional[dict]:
        """Get a specific model."""
        return self.models.get(model_id)

    def select_model_for_task(self, task_type: str) -> dict:
        """Automatically select the best model for a task type."""
        model_id = self.task_map.get(task_type, "llama")
        model = self.models.get(model_id, self.models["llama"])
        self.active_models[task_type] = model_id
        return {
            "task_type": task_type,
            "selected_model": model,
            "reason": f"'{model['name']}' is optimized for {task_type} tasks"
        }

    def set_task_model(self, task_type: str, model_id: str) -> dict:
        """Set the model for a specific task type."""
        if model_id not in self.models:
            return {"status": "error", "message": f"Model '{model_id}' not found"}
        self.task_map[task_type] = model_id
        return {
            "status": "success",
            "task_type": task_type,
            "model": self.models[model_id]
        }

    def get_active_models(self) -> dict:
        """Get currently active models per task type."""
        return {
            task: self.models.get(model_id, {})
            for task, model_id in self.task_map.items()
        }

    def get_model_status(self) -> dict:
        """Get overall model status."""
        return {
            "total_models": len(self.models),
            "task_assignments": self.task_map,
            "active_sessions": self.active_models,
            "default_chat": self.task_map.get("chat", "llama"),
            "default_code": self.task_map.get("code", "deepseek-coder")
        }


model_manager = ModelManager()
