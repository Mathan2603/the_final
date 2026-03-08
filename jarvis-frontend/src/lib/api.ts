const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || res.statusText);
  }
  return res.json();
}

function get<T>(path: string) {
  return request<T>(path);
}
function post<T>(path: string, body?: unknown) {
  return request<T>(path, { method: "POST", body: body ? JSON.stringify(body) : undefined });
}
function put<T>(path: string, body?: unknown) {
  return request<T>(path, { method: "PUT", body: body ? JSON.stringify(body) : undefined });
}
function del<T>(path: string) {
  return request<T>(path, { method: "DELETE" });
}

// Chat
export const chatApi = {
  list: (search?: string) => get<Chat[]>(`/api/chats${search ? `?search=${search}` : ""}`),
  create: (title: string) => post<Chat>("/api/chats", { title }),
  get: (id: string) => get<Chat>(`/api/chats/${id}`),
  update: (id: string, data: Partial<Chat>) => put<Chat>(`/api/chats/${id}`, data),
  delete: (id: string) => del<{ status: string }>(`/api/chats/${id}`),
  messages: (id: string) => get<Message[]>(`/api/chats/${id}/messages`),
  send: (id: string, content: string, model?: string) =>
    post<Message>(`/api/chats/${id}/messages`, { content, model }),
};

// Voice
export const voiceApi = {
  status: () => get<VoiceStatus>("/api/voice/status"),
  startListening: () => post<VoiceStatus>("/api/voice/start-listening"),
  stopListening: () => post<VoiceStatus>("/api/voice/stop-listening"),
};

// PC Automation
export const pcApi = {
  execute: (command: string, args: string[] = []) => post<CommandResult>("/api/pc/execute", { command, args }),
  systemInfo: () => get<Record<string, string>>("/api/pc/system-info"),
  history: () => get<CommandHistoryItem[]>("/api/pc/history"),
};

// Projects
export const projectApi = {
  list: () => get<Project[]>("/api/projects"),
  create: (name: string, description: string, tech_stack: string[]) =>
    post<Project>("/api/projects", { name, description, tech_stack }),
  get: (id: string) => get<Project>(`/api/projects/${id}`),
  delete: (id: string) => del<{ status: string }>(`/api/projects/${id}`),
  files: (id: string) => get<ProjectFile[]>(`/api/projects/${id}/files`),
  logs: (id: string) => get<ProjectLog[]>(`/api/projects/${id}/logs`),
  build: (id: string, instruction?: string) => post<BuildResult>(`/api/projects/${id}/build`, { instruction }),
  debug: (id: string) => post<DebugResult>(`/api/projects/${id}/debug`),
};

// Agents
export const agentApi = {
  execute: (task: string, context?: Record<string, unknown>) =>
    post<AgentResult>("/api/agents/execute", { task, context }),
  status: () => get<AgentStatus[]>("/api/agents/status"),
};

// Models
export const modelApi = {
  list: () => get<ModelInfo[]>("/api/models"),
  status: () => get<ModelStatus>("/api/models/status"),
  select: (task_type: string, model_id: string) => post<unknown>("/api/models/select", { task_type, model_id }),
};

// Monitoring
export const monitorApi = {
  system: () => get<SystemMetrics>("/api/monitoring/system"),
  dashboard: () => get<DashboardData>("/api/monitoring/dashboard"),
  processes: () => get<ProcessInfo[]>("/api/monitoring/processes"),
  network: () => get<NetworkInfo>("/api/monitoring/network"),
};

// Security
export const securityApi = {
  pending: () => get<PermissionRequest[]>("/api/security/pending"),
  auditLog: (limit?: number) => get<AuditEntry[]>(`/api/security/audit-log?limit=${limit || 50}`),
  ethicsCheck: (action: string, context?: string) => post<EthicsResult>("/api/security/ethics-check", { action, context }),
};

// Documents
export const documentApi = {
  list: () => get<Document[]>("/api/documents"),
  upload: (name: string, content: string, doc_type: string) =>
    post<Document>("/api/documents/upload", { name, content, doc_type }),
  summarize: (id: string) => post<{ summary: string }>(`/api/documents/${id}/summarize`),
  ask: (id: string, question: string) => post<{ answer: string }>(`/api/documents/${id}/ask`, { document_id: id, question }),
  delete: (id: string) => del<{ status: string }>(`/api/documents/${id}`),
};

// Research
export const researchApi = {
  search: (query: string, depth?: string) => post<ResearchReport>("/api/research/search", { query, depth }),
  deep: (query: string) => post<ResearchReport>("/api/research/deep", { query }),
  reports: () => get<ResearchReport[]>("/api/research/reports"),
};

// Plugins
export const pluginApi = {
  list: () => get<Plugin[]>("/api/plugins"),
  catalog: () => get<Plugin[]>("/api/plugins/catalog"),
  install: (name: string) => post<Plugin>("/api/plugins/install", { name }),
  uninstall: (id: string) => del<{ status: string }>(`/api/plugins/${id}`),
};

// Scheduler
export const schedulerApi = {
  list: () => get<ScheduledTask[]>("/api/scheduler/tasks"),
  create: (name: string, task_type: string, schedule: string, config?: Record<string, unknown>) =>
    post<ScheduledTask>("/api/scheduler/tasks", { name, task_type, schedule, config }),
  delete: (id: string) => del<{ status: string }>(`/api/scheduler/tasks/${id}`),
  run: (id: string) => post<unknown>(`/api/scheduler/tasks/${id}/run`),
};

// Memory
export const memoryApi = {
  list: (category?: string) => get<MemoryItem[]>(`/api/memory${category ? `?category=${category}` : ""}`),
  store: (category: string, key: string, value: string) =>
    post<MemoryItem>("/api/memory", { category, key, value }),
  categories: () => get<string[]>("/api/memory/categories"),
  timeline: (limit?: number) => get<TimelineEvent[]>(`/api/memory/timeline?limit=${limit || 50}`),
};

// Workflows
export const workflowApi = {
  list: () => get<Workflow[]>("/api/workflows"),
  templates: () => get<WorkflowTemplate[]>("/api/workflows/templates"),
  create: (name: string, description: string) => post<Workflow>("/api/workflows", { name, description, nodes: [], edges: [] }),
  execute: (id: string) => post<unknown>(`/api/workflows/${id}/execute`),
  delete: (id: string) => del<{ status: string }>(`/api/workflows/${id}`),
};

// Notifications
export const notificationApi = {
  list: (unreadOnly?: boolean) => get<Notification[]>(`/api/notifications${unreadOnly ? "?unread_only=true" : ""}`),
  count: () => get<{ unread: number }>("/api/notifications/count"),
  markRead: (id: string) => put<{ status: string }>(`/api/notifications/${id}/read`),
  markAllRead: () => put<{ status: string }>("/api/notifications/read-all"),
};

// Settings
export const settingsApi = {
  get: () => get<UserPreferences>("/api/settings"),
  update: (data: Partial<UserPreferences>) => put<UserPreferences>("/api/settings", data),
  reset: () => post<UserPreferences>("/api/settings/reset"),
};

// Deployment
export const deployApi = {
  deploy: (project_id: string, target: string) => post<DeployResult>("/api/deploy", { project_id, target }),
  status: (project_id: string) => get<DeployResult>(`/api/deploy/${project_id}/status`),
};

// Data Analysis
export const analysisApi = {
  analyze: (data: Record<string, unknown>[], query?: string) =>
    post<AnalysisResult>("/api/analysis/analyze", { data, query }),
  chart: (data: Record<string, unknown>[], chart_type: string, x_field: string, y_field: string) =>
    post<ChartData>("/api/analysis/chart", { data, chart_type, x_field, y_field }),
};

// Database
export const databaseApi = {
  query: (query: string) => post<QueryResult>("/api/database/query", { query }),
  list: () => get<DatabaseInfo[]>("/api/database/list"),
  schema: () => get<SchemaInfo>("/api/database/schema"),
};

// Learning
export const learningApi = {
  sessions: () => get<LearningSession[]>("/api/learning/sessions"),
  create: (topic: string, language?: string) => post<LearningSession>("/api/learning/sessions", { topic, language }),
  courses: () => get<Course[]>("/api/learning/courses"),
};

// Language Practice
export const languageApi = {
  available: () => get<LanguageInfo[]>("/api/language/available"),
  sessions: () => get<LanguageSession[]>("/api/language/sessions"),
  create: (target_language: string) => post<LanguageSession>("/api/language/sessions", { target_language }),
  practice: (session_id: string, user_input: string, practice_type?: string) =>
    post<PracticeResult>("/api/language/practice", { session_id, user_input, practice_type }),
  phrases: (language: string) => get<Phrase[]>(`/api/language/phrases/${language}`),
};

// Collaboration
export const collaborationApi = {
  review: (code: string, language?: string) => post<ReviewResult>("/api/collaboration/review", { code, language }),
  docs: (code: string, language?: string) => post<DocsResult>("/api/collaboration/docs", { code, language }),
  commitMessage: (diff: string) => post<CommitResult>("/api/collaboration/commit-message", { diff }),
};

// Marketplace
export const marketplaceApi = {
  catalog: (category?: string) => get<MarketplaceAgent[]>(`/api/marketplace${category ? `?category=${category}` : ""}`),
  install: (id: string) => post<unknown>(`/api/marketplace/install/${id}`),
  installed: () => get<MarketplaceAgent[]>("/api/marketplace/installed"),
  categories: () => get<string[]>("/api/marketplace/categories"),
};

// Performance
export const performanceApi = {
  metrics: () => get<PerformanceMetrics>("/api/performance/metrics"),
  analyze: () => get<PerformanceAnalysis>("/api/performance/analyze"),
  optimize: () => post<unknown>("/api/performance/optimize"),
};

// Self-Improvement
export const selfImproveApi = {
  analyze: () => get<SelfAnalysis>("/api/self-improve/analyze"),
  plan: () => get<ImprovementPlan>("/api/self-improve/plan"),
};

// Devices
export const deviceApi = {
  list: () => get<Device[]>("/api/devices"),
  types: () => get<DeviceType[]>("/api/devices/types/list"),
};

// Testing
export const testingApi = {
  generate: (code: string, language?: string) => post<TestResult>("/api/testing/generate", { code, language }),
  run: (code: string, language?: string) => post<TestResult>("/api/testing/run", { code, language }),
};

// WebSocket
export function createWebSocket(): WebSocket {
  const wsUrl = API_BASE.replace("http", "ws");
  return new WebSocket(`${wsUrl}/ws`);
}

// Types
export interface Chat { id: string; title: string; created_at: string; updated_at: string; pinned: boolean; archived: boolean; last_message?: string; }
export interface Message { id: string; chat_id: string; role: string; content: string; timestamp: string; metadata: Record<string, unknown>; }
export interface VoiceStatus { listening: boolean; wake_word: string; status: string; }
export interface CommandResult { status: string; stdout?: string; stderr?: string; command: string; }
export interface CommandHistoryItem { action: string; target: string; details: string; timestamp: string; }
export interface Project { id: string; name: string; description: string; path: string; status: string; tech_stack: string[]; created_at: string; updated_at: string; }
export interface ProjectFile { id: string; project_id: string; path: string; content: string; language: string; }
export interface ProjectLog { id: string; project_id: string; level: string; message: string; timestamp: string; }
export interface BuildResult { status: string; message: string; steps: string[]; }
export interface DebugResult { status: string; analysis: Record<string, unknown>; }
export interface AgentResult { task: string; agents_used: string[]; results: Record<string, unknown>[]; status: string; }
export interface AgentStatus { name: string; role: string; active: boolean; tasks_completed: number; }
export interface ModelInfo { id: string; name: string; type: string; size: string; description: string; status: string; is_default: boolean; }
export interface ModelStatus { total_models: number; task_assignments: Record<string, string>; default_chat: string; default_code: string; }
export interface SystemMetrics { cpu_percent: number; cpu_count: number; memory_percent: number; memory_used_gb: number; memory_total_gb: number; disk_percent: number; disk_used_gb: number; disk_total_gb: number; uptime_seconds: number; }
export interface DashboardData { system: SystemMetrics; processes: ProcessInfo[]; network: NetworkInfo; active_tasks: unknown[]; task_count: number; }
export interface ProcessInfo { pid: number; name: string; cpu_percent: number; memory_percent: number; }
export interface NetworkInfo { bytes_sent: number; bytes_recv: number; connections: number; }
export interface PermissionRequest { id: string; action: string; resource: string; status: string; }
export interface AuditEntry { id: string; action: string; resource: string; status: string; details: string; timestamp: string; }
export interface EthicsResult { allowed: boolean; reason: string; risk_level: string; }
export interface Document { id: string; name: string; doc_type: string; summary: string; uploaded_at: string; }
export interface ResearchReport { id: string; query: string; findings: string; summary: string; status: string; created_at: string; }
export interface Plugin { id: string; name: string; description: string; version: string; enabled: boolean; }
export interface ScheduledTask { id: string; name: string; task_type: string; schedule: string; enabled: boolean; last_run?: string; next_run?: string; }
export interface MemoryItem { id: string; category: string; key: string; value: string; importance: number; created_at: string; }
export interface TimelineEvent { id: string; event_type: string; title: string; description: string; timestamp: string; }
export interface Workflow { id: string; name: string; description: string; nodes: unknown[]; edges: unknown[]; enabled: boolean; }
export interface WorkflowTemplate { id: string; name: string; description: string; category: string; }
export interface Notification { id: string; type: string; title: string; message: string; read: boolean; priority: string; created_at: string; }
export interface UserPreferences { theme: string; language: string; voice_enabled: boolean; wake_word: string; default_model: string; code_model: string; font_size: number; }
export interface DeployResult { status: string; url?: string; logs: string[]; }
export interface AnalysisResult { status: string; results: Record<string, unknown>; }
export interface ChartData { status: string; chart: Record<string, unknown>; }
export interface QueryResult { status: string; results?: Record<string, unknown>[]; row_count?: number; message?: string; }
export interface DatabaseInfo { name: string; path: string; type: string; }
export interface SchemaInfo { status: string; tables: Record<string, unknown>; }
export interface LearningSession { id: string; topic: string; language: string; level: string; progress: number; }
export interface Course { id: string; title: string; language: string; lessons: number; }
export interface LanguageInfo { id: string; name: string; phrases: number; exercises: number; }
export interface LanguageSession { id: string; target_language: string; level: string; progress: number; }
export interface PracticeResult { feedback: string; score: number; corrections: string[]; }
export interface Phrase { phrase: string; translation: string; pronunciation?: string; }
export interface ReviewResult { issues: unknown[]; suggestions: string[]; score: number; }
export interface DocsResult { documentation: string; }
export interface CommitResult { message: string; }
export interface MarketplaceAgent { id: string; name: string; description: string; category: string; version: string; installed: boolean; }
export interface PerformanceMetrics { response_time_avg: number; throughput: number; error_rate: number; }
export interface PerformanceAnalysis { status: string; recommendations: string[]; }
export interface SelfAnalysis { modules: unknown[]; suggestions: string[]; }
export interface ImprovementPlan { steps: string[]; priority: string; }
export interface Device { id: string; name: string; type: string; status: string; ip?: string; }
export interface DeviceType { id: string; name: string; description: string; }
export interface TestResult { tests: unknown[]; passed: number; failed: number; }
