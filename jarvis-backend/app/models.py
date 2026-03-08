"""JARVIS Pydantic Models for API requests/responses."""
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
import uuid


def new_id() -> str:
    return str(uuid.uuid4())


def now_iso() -> str:
    return datetime.utcnow().isoformat()


# ============ Chat Models ============
class ChatCreate(BaseModel):
    title: str = "New Chat"

class ChatUpdate(BaseModel):
    title: Optional[str] = None
    pinned: Optional[bool] = None
    archived: Optional[bool] = None

class ChatResponse(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    pinned: bool = False
    archived: bool = False
    last_message: Optional[str] = None

class MessageCreate(BaseModel):
    content: str
    role: str = "user"
    metadata: dict[str, Any] = {}

class MessageResponse(BaseModel):
    id: str
    chat_id: str
    role: str
    content: str
    timestamp: str
    metadata: dict[str, Any] = {}

class ChatSendMessage(BaseModel):
    content: str
    model: Optional[str] = None

# ============ Project Models ============
class ProjectCreate(BaseModel):
    name: str
    description: str = ""
    tech_stack: list[str] = []

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: str
    path: str
    status: str
    tech_stack: list[str]
    created_at: str
    updated_at: str

class ProjectBuildRequest(BaseModel):
    instruction: str = ""

class ProjectFileResponse(BaseModel):
    id: str
    project_id: str
    path: str
    content: str
    language: str

class ProjectLogResponse(BaseModel):
    id: str
    project_id: str
    level: str
    message: str
    timestamp: str

# ============ Voice Models ============
class VoiceTranscribeRequest(BaseModel):
    audio_data: str  # base64 encoded
    language: str = "en"

class VoiceSynthesizeRequest(BaseModel):
    text: str
    voice: str = "default"
    speed: float = 1.0

class VoiceCommandResponse(BaseModel):
    text: str
    command: Optional[str] = None
    confidence: float = 0.0

# ============ PC Automation Models ============
class PCCommand(BaseModel):
    command: str
    args: list[str] = []
    sudo: bool = False

class PCAppAction(BaseModel):
    action: str  # open, close, focus
    app_name: str
    args: list[str] = []

class PCFileOperation(BaseModel):
    operation: str  # create, delete, move, copy, read, write
    path: str
    destination: Optional[str] = None
    content: Optional[str] = None

class PCSystemControl(BaseModel):
    action: str  # volume_up, volume_down, mute, brightness, shutdown, restart, sleep
    value: Optional[int] = None

# ============ Agent Models ============
class AgentTask(BaseModel):
    task: str
    context: dict[str, Any] = {}
    agent_type: Optional[str] = None

class AgentResponse(BaseModel):
    agent: str
    result: str
    steps: list[str] = []
    status: str = "completed"
    artifacts: dict[str, Any] = {}

# ============ Model Management ============
class ModelInfo(BaseModel):
    id: str
    name: str
    type: str  # chat, code, embedding, vision
    size: str = ""
    status: str = "available"
    is_default: bool = False

class ModelSelectRequest(BaseModel):
    task_type: str  # chat, code, embedding, vision
    model_id: str

# ============ Monitoring Models ============
class SystemMetrics(BaseModel):
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float
    uptime_seconds: float

class TaskStatus(BaseModel):
    id: str
    name: str
    status: str
    progress: float = 0
    started_at: Optional[str] = None

# ============ Security Models ============
class SecurityPermission(BaseModel):
    action: str
    resource: str
    reason: str = ""

class SecurityApproval(BaseModel):
    permission_id: str
    approved: bool
    reason: str = ""

class AuditLogEntry(BaseModel):
    id: str
    action: str
    resource: str
    status: str
    details: str
    timestamp: str

# ============ Document Models ============
class DocumentUpload(BaseModel):
    name: str
    content: str  # base64 or text
    doc_type: str = "text"

class DocumentAnalysis(BaseModel):
    document_id: str
    analysis_type: str = "summary"  # summary, qa, extract

class DocumentQuestion(BaseModel):
    document_id: str
    question: str

# ============ Research Models ============
class ResearchRequest(BaseModel):
    query: str
    depth: str = "standard"  # quick, standard, deep
    sources: list[str] = []

class ResearchReport(BaseModel):
    id: str
    query: str
    sources: list[dict[str, str]]
    findings: str
    summary: str
    status: str
    created_at: str
    completed_at: Optional[str] = None

# ============ Plugin Models ============
class PluginInstall(BaseModel):
    name: str
    source: str = ""
    config: dict[str, Any] = {}

class PluginResponse(BaseModel):
    id: str
    name: str
    description: str
    version: str
    author: str
    enabled: bool
    config: dict[str, Any]
    installed_at: str

class PluginConfig(BaseModel):
    enabled: Optional[bool] = None
    config: Optional[dict[str, Any]] = None

# ============ Scheduler Models ============
class ScheduledTaskCreate(BaseModel):
    name: str
    task_type: str  # report, monitor, research, backup, custom
    schedule: str  # cron expression
    config: dict[str, Any] = {}

class ScheduledTaskResponse(BaseModel):
    id: str
    name: str
    task_type: str
    schedule: str
    config: dict[str, Any]
    enabled: bool
    last_run: Optional[str]
    next_run: Optional[str]
    created_at: str

# ============ Memory Models ============
class MemoryStore(BaseModel):
    category: str
    key: str
    value: str
    importance: float = 0.5

class MemoryResponse(BaseModel):
    id: str
    category: str
    key: str
    value: str
    importance: float
    created_at: str
    accessed_at: str
    access_count: int

class TimelineEvent(BaseModel):
    id: str
    event_type: str
    title: str
    description: str
    metadata: dict[str, Any]
    timestamp: str

# ============ Workflow Models ============
class WorkflowNode(BaseModel):
    id: str
    type: str
    label: str
    x: float = 0
    y: float = 0
    config: dict[str, Any] = {}

class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    label: str = ""

class WorkflowCreate(BaseModel):
    name: str
    description: str = ""
    nodes: list[WorkflowNode] = []
    edges: list[WorkflowEdge] = []

class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: str
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]
    enabled: bool
    created_at: str
    updated_at: str

# ============ Notification Models ============
class NotificationResponse(BaseModel):
    id: str
    type: str
    title: str
    message: str
    read: bool
    priority: str
    created_at: str

# ============ User Preferences Models ============
class UserPreferences(BaseModel):
    theme: Optional[str] = None
    language: Optional[str] = None
    voice_enabled: Optional[bool] = None
    wake_word: Optional[str] = None
    default_model: Optional[str] = None
    code_model: Optional[str] = None
    font_size: Optional[int] = None
    sidebar_collapsed: Optional[bool] = None
    notifications_enabled: Optional[bool] = None
    auto_save: Optional[bool] = None
    keyboard_shortcuts: Optional[dict[str, str]] = None
    custom_settings: Optional[dict[str, Any]] = None

# ============ Deployment Models ============
class DeployRequest(BaseModel):
    project_id: str
    target: str = "docker"  # docker, cloud, ci_cd
    config: dict[str, Any] = {}

class DeployResponse(BaseModel):
    status: str
    url: Optional[str] = None
    logs: list[str] = []

# ============ Data Analysis Models ============
class AnalysisRequest(BaseModel):
    data: list[dict[str, Any]] = []
    data_source: Optional[str] = None
    analysis_type: str = "summary"  # summary, trend, correlation, custom
    query: Optional[str] = None

class ChartRequest(BaseModel):
    data: list[dict[str, Any]]
    chart_type: str = "line"  # line, bar, pie, scatter, area
    x_field: str = ""
    y_field: str = ""
    title: str = ""

# ============ Database Intelligence Models ============
class DBQueryRequest(BaseModel):
    query: str
    database: str = "default"

class DBCreateRequest(BaseModel):
    name: str
    schema_def: dict[str, Any]

# ============ Learning Models ============
class LearningSessionCreate(BaseModel):
    topic: str
    language: str = "python"
    level: str = "beginner"

class LessonResponse(BaseModel):
    title: str
    content: str
    examples: list[str] = []
    exercises: list[str] = []

# ============ Language Practice Models ============
class LanguageSessionCreate(BaseModel):
    target_language: str  # tamil, hindi, english_indian
    level: str = "beginner"

class LanguagePracticeRequest(BaseModel):
    session_id: str
    user_input: str
    practice_type: str = "conversation"  # conversation, pronunciation, grammar

# ============ Collaboration Models ============
class CodeReviewRequest(BaseModel):
    code: str
    language: str = "python"
    context: str = ""

class CommitMessageRequest(BaseModel):
    diff: str
    context: str = ""

# ============ Marketplace Models ============
class MarketplaceAgent(BaseModel):
    id: str
    name: str
    description: str
    category: str
    version: str
    author: str
    downloads: int
    rating: float
    installed: bool

# ============ Performance Models ============
class PerformanceMetrics(BaseModel):
    response_time_avg: float = 0
    throughput: float = 0
    error_rate: float = 0
    cache_hit_rate: float = 0
    active_connections: int = 0

# ============ Ethics Models ============
class EthicsCheck(BaseModel):
    action: str
    context: str = ""

class EthicsResponse(BaseModel):
    allowed: bool
    reason: str
    risk_level: str = "low"  # low, medium, high, critical

# ============ Multi-Modal Models ============
class MultiModalInput(BaseModel):
    input_type: str  # image, audio, document, screenshot
    data: str  # base64 encoded
    prompt: str = ""

# ============ Self-Improvement Models ============
class SelfAnalysisResponse(BaseModel):
    inefficiencies: list[str] = []
    suggestions: list[str] = []
    optimizations: list[dict[str, str]] = []

# ============ Multi-Device Models ============
class DeviceInfo(BaseModel):
    id: str
    name: str
    type: str  # phone, server, iot, desktop
    status: str = "offline"
    ip: Optional[str] = None

class DeviceCommand(BaseModel):
    device_id: str
    command: str
    args: dict[str, Any] = {}
