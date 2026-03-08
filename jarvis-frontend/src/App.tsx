import { useState, useEffect, useRef, useCallback } from "react";
import {
  MessageSquare, Plus, Search, Settings, Mic, MicOff, Monitor,
  Shield, FileText, Globe, Puzzle, Clock, Brain, GitBranch,
  Bell, Rocket, Database, GraduationCap, Languages, Users,
  Store, Cpu, Zap, TestTube, Wifi, BarChart3, Bot,
  Trash2, Pin, ChevronLeft, Menu,
  Terminal, FolderOpen, Activity, Workflow, Sun, Moon,
  ArrowUp, Loader2, Volume2
} from "lucide-react";
import {
  chatApi, monitorApi, modelApi, agentApi, projectApi,
  notificationApi, settingsApi, languageApi,
  type Chat, type Message, type SystemMetrics, type ModelInfo,
  type AgentStatus, type UserPreferences,
} from "./lib/api";

type Page = "chat" | "projects" | "monitoring" | "security" | "documents" |
  "research" | "plugins" | "scheduler" | "memory" | "workflows" |
  "notifications" | "settings" | "models" | "agents" | "voice" |
  "pc" | "deploy" | "analysis" | "database" | "learning" |
  "language" | "collaboration" | "marketplace" | "performance" |
  "devices" | "testing" | "self-improve";

const NAV_ITEMS: { id: Page; icon: typeof MessageSquare; label: string }[] = [
  { id: "chat", icon: MessageSquare, label: "Chat" },
  { id: "projects", icon: FolderOpen, label: "Projects" },
  { id: "agents", icon: Bot, label: "Agents" },
  { id: "models", icon: Cpu, label: "Models" },
  { id: "monitoring", icon: Activity, label: "Monitoring" },
  { id: "voice", icon: Volume2, label: "Voice" },
  { id: "pc", icon: Monitor, label: "PC Control" },
  { id: "security", icon: Shield, label: "Security" },
  { id: "documents", icon: FileText, label: "Documents" },
  { id: "research", icon: Globe, label: "Research" },
  { id: "plugins", icon: Puzzle, label: "Plugins" },
  { id: "scheduler", icon: Clock, label: "Scheduler" },
  { id: "memory", icon: Brain, label: "Memory" },
  { id: "workflows", icon: Workflow, label: "Workflows" },
  { id: "notifications", icon: Bell, label: "Notifications" },
  { id: "deploy", icon: Rocket, label: "Deploy" },
  { id: "analysis", icon: BarChart3, label: "Analysis" },
  { id: "database", icon: Database, label: "Database" },
  { id: "learning", icon: GraduationCap, label: "Learning" },
  { id: "language", icon: Languages, label: "Language" },
  { id: "collaboration", icon: GitBranch, label: "Collaboration" },
  { id: "marketplace", icon: Store, label: "Marketplace" },
  { id: "performance", icon: Zap, label: "Performance" },
  { id: "devices", icon: Wifi, label: "Devices" },
  { id: "testing", icon: TestTube, label: "Testing" },
  { id: "self-improve", icon: Users, label: "Self-Improve" },
  { id: "settings", icon: Settings, label: "Settings" },
];

function formatTime(iso: string) {
  return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function ChatPage() {
  const [chats, setChats] = useState<Chat[]>([]);
  const [activeChat, setActiveChat] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const messagesEnd = useRef<HTMLDivElement>(null);

  const loadChats = useCallback(async () => {
    try { setChats(await chatApi.list(searchQuery || undefined)); } catch { /* ignore */ }
  }, [searchQuery]);

  useEffect(() => { loadChats(); }, [loadChats]);
  useEffect(() => {
    if (activeChat) chatApi.messages(activeChat).then(setMessages).catch(() => {});
  }, [activeChat]);
  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const createChat = async () => {
    const chat = await chatApi.create("New Chat");
    setChats((prev) => [chat, ...prev]);
    setActiveChat(chat.id);
    setMessages([]);
  };

  const sendMessage = async () => {
    if (!input.trim() || !activeChat || sending) return;
    setSending(true);
    const userMsg: Message = {
      id: Date.now().toString(), chat_id: activeChat, role: "user",
      content: input, timestamp: new Date().toISOString(), metadata: {},
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    try {
      const response = await chatApi.send(activeChat, input);
      setMessages((prev) => [...prev, response]);
      loadChats();
    } catch {
      setMessages((prev) => [...prev, {
        id: "err", chat_id: activeChat, role: "assistant",
        content: "Sorry, I encountered an error.", timestamp: new Date().toISOString(), metadata: {},
      }]);
    }
    setSending(false);
  };

  const deleteChat = async (id: string) => {
    await chatApi.delete(id);
    setChats((prev) => prev.filter((c) => c.id !== id));
    if (activeChat === id) { setActiveChat(null); setMessages([]); }
  };

  return (
    <div className="flex h-full">
      <div className="w-72 border-r border-zinc-700 flex flex-col bg-zinc-900">
        <div className="p-3 border-b border-zinc-700">
          <button onClick={createChat}
            className="w-full flex items-center gap-2 px-3 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium transition-colors">
            <Plus size={16} /> New Chat
          </button>
          <div className="mt-2 relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-400" />
            <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search chats..."
              className="w-full pl-8 pr-3 py-1.5 rounded-md bg-zinc-800 border border-zinc-600 text-sm text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-blue-500" />
          </div>
        </div>
        <div className="flex-1 overflow-y-auto">
          {chats.map((chat) => (
            <div key={chat.id} onClick={() => setActiveChat(chat.id)}
              className={`group flex items-center gap-2 px-3 py-2.5 cursor-pointer border-b border-zinc-800 hover:bg-zinc-800 transition-colors ${activeChat === chat.id ? "bg-zinc-800 border-l-2 border-l-blue-500" : ""}`}>
              <MessageSquare size={14} className="text-zinc-400 shrink-0" />
              <div className="flex-1 min-w-0">
                <div className="text-sm text-zinc-200 truncate">{chat.title}</div>
              </div>
              <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100">
                <button onClick={(e) => { e.stopPropagation(); chatApi.update(chat.id, { pinned: !chat.pinned }); }}
                  className="p-1 hover:bg-zinc-700 rounded"><Pin size={12} className="text-zinc-400" /></button>
                <button onClick={(e) => { e.stopPropagation(); deleteChat(chat.id); }}
                  className="p-1 hover:bg-zinc-700 rounded"><Trash2 size={12} className="text-red-400" /></button>
              </div>
            </div>
          ))}
          {chats.length === 0 && (
            <div className="p-6 text-center text-zinc-500 text-sm">No chats yet. Create one!</div>
          )}
        </div>
      </div>
      <div className="flex-1 flex flex-col bg-zinc-950">
        {activeChat ? (
          <>
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.length === 0 && (
                <div className="flex flex-col items-center justify-center h-full text-zinc-500">
                  <Bot size={48} className="mb-4 text-blue-500" />
                  <h2 className="text-xl font-semibold text-zinc-300 mb-2">JARVIS AI Assistant</h2>
                  <p className="text-sm">Send a message to start the conversation</p>
                </div>
              )}
              {messages.map((msg) => (
                <div key={msg.id} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                  <div className={`max-w-2xl px-4 py-3 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap ${msg.role === "user" ? "bg-blue-600 text-white rounded-br-md" : "bg-zinc-800 text-zinc-200 rounded-bl-md"}`}>
                    {msg.role !== "user" && <div className="text-xs text-blue-400 font-semibold mb-1">JARVIS</div>}
                    {msg.content}
                    <div className={`text-xs mt-1 ${msg.role === "user" ? "text-blue-200" : "text-zinc-500"}`}>
                      {formatTime(msg.timestamp)}
                    </div>
                  </div>
                </div>
              ))}
              {sending && (
                <div className="flex justify-start">
                  <div className="bg-zinc-800 px-4 py-3 rounded-2xl rounded-bl-md">
                    <Loader2 size={16} className="animate-spin text-blue-400" />
                  </div>
                </div>
              )}
              <div ref={messagesEnd} />
            </div>
            <div className="p-4 border-t border-zinc-800">
              <div className="flex items-end gap-2 max-w-4xl mx-auto">
                <textarea value={input} onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); } }}
                  placeholder="Message JARVIS..." rows={1}
                  className="flex-1 px-4 py-3 rounded-xl bg-zinc-800 border border-zinc-600 text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-blue-500 resize-none text-sm" />
                <button onClick={sendMessage} disabled={sending || !input.trim()}
                  className="p-3 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:bg-zinc-700 disabled:text-zinc-500 text-white transition-colors">
                  {sending ? <Loader2 size={18} className="animate-spin" /> : <ArrowUp size={18} />}
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-zinc-500">
            <Bot size={64} className="mb-6 text-blue-500 opacity-50" />
            <h2 className="text-2xl font-bold text-zinc-300 mb-2">Welcome to JARVIS</h2>
            <p className="text-sm mb-6">Your advanced AI assistant for coding, research, and automation</p>
            <button onClick={createChat}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm transition-colors">
              <Plus size={16} /> Start a New Chat
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

function MonitoringPage() {
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
  useEffect(() => {
    monitorApi.system().then(setMetrics).catch(() => {});
    const i = setInterval(() => { monitorApi.system().then(setMetrics).catch(() => {}); }, 5000);
    return () => clearInterval(i);
  }, []);

  if (!metrics) return (
    <div className="flex items-center justify-center h-full">
      <Loader2 className="animate-spin text-blue-500" size={32} />
    </div>
  );

  const Bar = ({ label, value, unit, color }: { label: string; value: number; unit: string; color: string }) => (
    <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700">
      <div className="text-sm text-zinc-400 mb-2">{label}</div>
      <div className="text-2xl font-bold text-zinc-100">{value.toFixed(1)}{unit}</div>
      {value <= 100 && (
        <div className="mt-2 h-2 bg-zinc-700 rounded-full overflow-hidden">
          <div className={`h-full rounded-full ${color}`} style={{ width: `${Math.min(value, 100)}%` }} />
        </div>
      )}
    </div>
  );

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2">
        <Activity size={24} /> System Monitoring
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Bar label="CPU Usage" value={metrics.cpu_percent} unit="%" color="bg-blue-500" />
        <Bar label="Memory" value={metrics.memory_percent} unit="%" color="bg-green-500" />
        <Bar label="Memory Used" value={metrics.memory_used_gb} unit=" GB" color="bg-green-500" />
        <Bar label="Disk Usage" value={metrics.disk_percent} unit="%" color="bg-yellow-500" />
        <Bar label="Disk Used" value={metrics.disk_used_gb} unit=" GB" color="bg-yellow-500" />
        <Bar label="Disk Total" value={metrics.disk_total_gb} unit=" GB" color="bg-yellow-500" />
        <Bar label="CPUs" value={metrics.cpu_count} unit="" color="bg-purple-500" />
        <Bar label="Uptime" value={Math.floor(metrics.uptime_seconds / 3600)} unit=" hrs" color="bg-cyan-500" />
      </div>
    </div>
  );
}

function ModelsPage() {
  const [models, setModels] = useState<ModelInfo[]>([]);
  useEffect(() => { modelApi.list().then(setModels).catch(() => {}); }, []);
  const tc: Record<string, string> = {
    chat: "bg-blue-500", code: "bg-green-500", embedding: "bg-purple-500", vision: "bg-orange-500",
  };
  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Cpu size={24} /> AI Models</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {models.map((m) => (
          <div key={m.id} className="bg-zinc-800 rounded-xl p-4 border border-zinc-700 hover:border-blue-500 transition-colors">
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-semibold text-zinc-100">{m.name}</h3>
              <span className={`px-2 py-0.5 rounded-full text-xs text-white ${tc[m.type] || "bg-zinc-600"}`}>{m.type}</span>
            </div>
            <p className="text-sm text-zinc-400 mb-3">{m.description}</p>
            <div className="flex items-center justify-between text-xs text-zinc-500">
              <span>Size: {m.size}</span>
              <span className={`px-2 py-0.5 rounded-full ${m.is_default ? "bg-blue-500/20 text-blue-400" : "bg-zinc-700 text-zinc-400"}`}>
                {m.is_default ? "Default" : m.status}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function AgentsPage() {
  const [agents, setAgents] = useState<AgentStatus[]>([]);
  const [task, setTask] = useState("");
  const [result, setResult] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  useEffect(() => { agentApi.status().then(setAgents).catch(() => {}); }, []);

  const run = async () => {
    if (!task.trim()) return;
    setLoading(true); setResult(null);
    try {
      const r = await agentApi.execute(task);
      setResult(JSON.stringify(r, null, 2));
    } catch { setResult("Error executing task"); }
    setLoading(false);
  };

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Bot size={24} /> AI Agents</h2>
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {agents.map((a) => (
          <div key={a.name} className="bg-zinc-800 rounded-xl p-3 border border-zinc-700 text-center">
            <Bot size={24} className={`mx-auto mb-2 ${a.active ? "text-green-400" : "text-zinc-500"}`} />
            <div className="text-sm font-medium text-zinc-200">{a.name}</div>
            <div className="text-xs text-zinc-500">{a.tasks_completed} tasks</div>
          </div>
        ))}
      </div>
      <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700">
        <h3 className="text-sm font-semibold text-zinc-300 mb-3">Execute Agent Task</h3>
        <div className="flex gap-2">
          <input value={task} onChange={(e) => setTask(e.target.value)}
            placeholder="Describe a task..."
            className="flex-1 px-3 py-2 rounded-lg bg-zinc-900 border border-zinc-600 text-sm text-zinc-200 focus:outline-none focus:border-blue-500" />
          <button onClick={run} disabled={loading}
            className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm disabled:opacity-50">
            {loading ? <Loader2 size={16} className="animate-spin" /> : "Execute"}
          </button>
        </div>
        {result && <pre className="mt-3 p-3 bg-zinc-900 rounded-lg text-xs text-zinc-300 overflow-auto max-h-64">{result}</pre>}
      </div>
    </div>
  );
}

function ProjectsPage() {
  const [projects, setProjects] = useState<{ id: string; name: string; status: string; tech_stack: string[]; created_at: string }[]>([]);
  const [name, setName] = useState("");
  const [desc, setDesc] = useState("");
  const [stack, setStack] = useState("python");
  useEffect(() => { projectApi.list().then(setProjects).catch(() => {}); }, []);

  const create = async () => {
    if (!name.trim()) return;
    await projectApi.create(name, desc, [stack]);
    setName(""); setDesc("");
    projectApi.list().then(setProjects);
  };

  const formatDate = (iso: string) => new Date(iso).toLocaleDateString([], { month: "short", day: "numeric" });

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><FolderOpen size={24} /> Projects</h2>
      <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700">
        <h3 className="text-sm font-semibold text-zinc-300 mb-3">Create New Project</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Project name"
            className="px-3 py-2 rounded-lg bg-zinc-900 border border-zinc-600 text-sm text-zinc-200 focus:outline-none focus:border-blue-500" />
          <input value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Description"
            className="px-3 py-2 rounded-lg bg-zinc-900 border border-zinc-600 text-sm text-zinc-200 focus:outline-none focus:border-blue-500" />
          <select value={stack} onChange={(e) => setStack(e.target.value)}
            className="px-3 py-2 rounded-lg bg-zinc-900 border border-zinc-600 text-sm text-zinc-200">
            <option value="python">Python</option>
            <option value="react">React</option>
            <option value="fullstack">Full Stack</option>
            <option value="ecommerce">E-Commerce</option>
          </select>
        </div>
        <button onClick={create} className="mt-3 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm">
          Create Project
        </button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {projects.map((p) => (
          <div key={p.id} className="bg-zinc-800 rounded-xl p-4 border border-zinc-700">
            <h3 className="font-semibold text-zinc-100">{p.name}</h3>
            <div className="flex gap-1 mt-2">
              {p.tech_stack.map((t) => (
                <span key={t} className="px-2 py-0.5 rounded-full bg-zinc-700 text-xs text-zinc-300">{t}</span>
              ))}
            </div>
            <div className="flex items-center justify-between mt-3 text-xs text-zinc-500">
              <span className={`px-2 py-0.5 rounded-full ${p.status === "ready" ? "bg-green-500/20 text-green-400" : "bg-yellow-500/20 text-yellow-400"}`}>
                {p.status}
              </span>
              <span>{formatDate(p.created_at)}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function VoicePage() {
  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Volume2 size={24} /> Voice Automation</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-zinc-800 rounded-xl p-6 border border-zinc-700 flex flex-col items-center">
          <Mic size={48} className="text-blue-500 mb-4" />
          <h3 className="text-lg font-semibold text-zinc-200 mb-2">Wake Word Detection</h3>
          <p className="text-sm text-zinc-400 text-center mb-4">
            Say &quot;Jarvis&quot; to activate voice commands
          </p>
          <div className="flex gap-3">
            <button className="px-4 py-2 rounded-lg bg-green-600 hover:bg-green-500 text-white text-sm flex items-center gap-2">
              <Mic size={16} /> Start
            </button>
            <button className="px-4 py-2 rounded-lg bg-red-600 hover:bg-red-500 text-white text-sm flex items-center gap-2">
              <MicOff size={16} /> Stop
            </button>
          </div>
        </div>
        <div className="bg-zinc-800 rounded-xl p-6 border border-zinc-700">
          <h3 className="text-lg font-semibold text-zinc-200 mb-4">Voice Features</h3>
          <ul className="space-y-3 text-sm text-zinc-300">
            <li className="flex items-center gap-2"><Mic size={16} className="text-blue-400" /> Speech-to-Text (Whisper)</li>
            <li className="flex items-center gap-2"><Volume2 size={16} className="text-green-400" /> Text-to-Speech synthesis</li>
            <li className="flex items-center gap-2"><Zap size={16} className="text-yellow-400" /> Command recognition</li>
            <li className="flex items-center gap-2"><Globe size={16} className="text-purple-400" /> Multi-language (EN, Tamil, Hindi)</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

function PCPage() {
  const [cmd, setCmd] = useState("");
  const [output, setOutput] = useState("");
  const [loading, setLoading] = useState(false);

  const execute = async () => {
    if (!cmd.trim()) return;
    setLoading(true);
    try {
      const { pcApi } = await import("./lib/api");
      const r = await pcApi.execute(cmd);
      setOutput(r.stdout || r.stderr || JSON.stringify(r, null, 2));
    } catch (e) { setOutput(String(e)); }
    setLoading(false);
  };

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Terminal size={24} /> PC Automation</h2>
      <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700">
        <div className="flex gap-2">
          <input value={cmd} onChange={(e) => setCmd(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") execute(); }}
            placeholder="Enter command..."
            className="flex-1 px-3 py-2 rounded-lg bg-zinc-900 border border-zinc-600 text-sm text-zinc-200 font-mono focus:outline-none focus:border-blue-500" />
          <button onClick={execute} disabled={loading}
            className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm disabled:opacity-50">
            {loading ? <Loader2 size={16} className="animate-spin" /> : "Run"}
          </button>
        </div>
        {output && (
          <pre className="mt-3 p-3 bg-zinc-900 rounded-lg text-xs text-green-400 font-mono overflow-auto max-h-64">{output}</pre>
        )}
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {["Open Browser", "File Manager", "System Info", "Screenshot", "Volume Up", "Volume Down", "Lock Screen", "Terminal"].map((a) => (
          <button key={a} className="bg-zinc-800 rounded-xl p-3 border border-zinc-700 hover:border-blue-500 text-sm text-zinc-300 hover:text-white transition-colors">
            {a}
          </button>
        ))}
      </div>
    </div>
  );
}

function FeaturePage({ title, icon: Icon, description, features }: {
  title: string; icon: typeof MessageSquare; description: string; features: string[];
}) {
  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Icon size={24} /> {title}</h2>
      <p className="text-zinc-400">{description}</p>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {features.map((f) => (
          <div key={f} className="bg-zinc-800 rounded-xl p-4 border border-zinc-700 hover:border-blue-500 transition-colors">
            <div className="text-sm text-zinc-200">{f}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

function SettingsPage() {
  const [prefs, setPrefs] = useState<UserPreferences | null>(null);
  useEffect(() => { settingsApi.get().then(setPrefs).catch(() => {}); }, []);

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Settings size={24} /> Settings</h2>
      {prefs && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700 space-y-4">
            <h3 className="font-semibold text-zinc-200">Appearance</h3>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Theme</span>
              <div className="flex gap-2">
                <button className="p-2 rounded-lg bg-zinc-900 border border-zinc-600"><Sun size={16} className="text-yellow-400" /></button>
                <button className="p-2 rounded-lg bg-blue-600 border border-blue-500"><Moon size={16} className="text-white" /></button>
              </div>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Font Size</span>
              <span className="text-sm text-zinc-400">{prefs.font_size}px</span>
            </div>
          </div>
          <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700 space-y-4">
            <h3 className="font-semibold text-zinc-200">AI Models</h3>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Chat Model</span>
              <span className="text-sm text-blue-400">{prefs.default_model}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Code Model</span>
              <span className="text-sm text-green-400">{prefs.code_model}</span>
            </div>
          </div>
          <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700 space-y-4">
            <h3 className="font-semibold text-zinc-200">Voice</h3>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Voice Enabled</span>
              <span className={`text-sm ${prefs.voice_enabled ? "text-green-400" : "text-red-400"}`}>
                {prefs.voice_enabled ? "On" : "Off"}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Wake Word</span>
              <span className="text-sm text-zinc-400">{prefs.wake_word}</span>
            </div>
          </div>
          <div className="bg-zinc-800 rounded-xl p-4 border border-zinc-700 space-y-4">
            <h3 className="font-semibold text-zinc-200">Language</h3>
            <div className="flex items-center justify-between">
              <span className="text-sm text-zinc-300">Interface Language</span>
              <span className="text-sm text-zinc-400">{prefs.language}</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function LanguagePage() {
  const [languages, setLanguages] = useState<{ id: string; name: string; phrases: number; exercises: number }[]>([]);
  useEffect(() => { languageApi.available().then(setLanguages).catch(() => {}); }, []);

  return (
    <div className="p-6 space-y-6 overflow-y-auto h-full">
      <h2 className="text-xl font-bold text-zinc-100 flex items-center gap-2"><Languages size={24} /> Language Practice</h2>
      <p className="text-zinc-400">Practice English (Indian), Tamil, and Hindi with conversation, pronunciation feedback, and grammar correction.</p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {languages.map((lang) => (
          <div key={lang.id} className="bg-zinc-800 rounded-xl p-6 border border-zinc-700 hover:border-blue-500 transition-colors cursor-pointer">
            <h3 className="text-lg font-semibold text-zinc-100 mb-2">{lang.name}</h3>
            <div className="space-y-2 text-sm text-zinc-400">
              <div className="flex justify-between"><span>Phrases</span><span className="text-blue-400">{lang.phrases}</span></div>
              <div className="flex justify-between"><span>Exercises</span><span className="text-green-400">{lang.exercises}</span></div>
            </div>
            <button className="mt-4 w-full px-3 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm">
              Start Practice
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

function PageContent({ page }: { page: Page }) {
  switch (page) {
    case "chat": return <ChatPage />;
    case "monitoring": return <MonitoringPage />;
    case "models": return <ModelsPage />;
    case "agents": return <AgentsPage />;
    case "projects": return <ProjectsPage />;
    case "voice": return <VoicePage />;
    case "pc": return <PCPage />;
    case "settings": return <SettingsPage />;
    case "language": return <LanguagePage />;
    case "security":
      return <FeaturePage title="Security System" icon={Shield}
        description="Sandbox workspace, restricted access, and permission management"
        features={["Command Filtering", "File Access Control", "Permission System", "Audit Logging", "Ethics Check", "Sandbox Workspace"]} />;
    case "documents":
      return <FeaturePage title="Document Intelligence" icon={FileText}
        description="Upload, analyze, and query documents"
        features={["PDF Analysis", "Document Summarization", "Q&A on Documents", "Codebase Understanding", "Content Extraction", "Multi-format Support"]} />;
    case "research":
      return <FeaturePage title="Research Agent" icon={Globe}
        description="Autonomous internet research and report generation"
        features={["Web Search", "Deep Research", "Multi-source Analysis", "Citation Generation", "Report Writing", "Data Scraping"]} />;
    case "plugins":
      return <FeaturePage title="Plugin System" icon={Puzzle}
        description="Extensible plugin architecture"
        features={["Trading Plugins", "Cloud Tools", "Automation Modules", "Custom APIs", "Plugin Marketplace", "Hot Reload"]} />;
    case "scheduler":
      return <FeaturePage title="Task Scheduler" icon={Clock}
        description="Scheduled automation and recurring tasks"
        features={["Daily Reports", "System Monitoring", "Automated Research", "Cron Expressions", "Task History", "Priority Queue"]} />;
    case "memory":
      return <FeaturePage title="Long-Term Memory" icon={Brain}
        description="Persistent user memory and timeline"
        features={["User Preferences", "Past Projects", "Frequent Commands", "Timeline Events", "Context Memory", "Knowledge Graph"]} />;
    case "workflows":
      return <FeaturePage title="Visual Workflow Builder" icon={Workflow}
        description="Create automation workflows visually"
        features={["Drag & Drop Editor", "Workflow Templates", "CI/CD Pipelines", "Data Processing", "Monitoring Flows", "Custom Triggers"]} />;
    case "notifications":
      return <FeaturePage title="Smart Notifications" icon={Bell}
        description="Intelligent notification management"
        features={["Task Alerts", "Error Notifications", "Priority Filtering", "Read/Unread Status", "Bulk Actions", "Custom Rules"]} />;
    case "deploy":
      return <FeaturePage title="Cloud Deployment" icon={Rocket}
        description="Deploy applications to cloud platforms"
        features={["Docker Builds", "CI/CD Automation", "Cloud Deploy", "Status Monitoring", "Rollback Support", "Multi-Platform"]} />;
    case "analysis":
      return <FeaturePage title="Data Analysis" icon={BarChart3}
        description="Analyze datasets and generate insights"
        features={["Dataset Analysis", "Chart Generation", "Trend Detection", "Report Generation", "Data Visualization", "Statistical Analysis"]} />;
    case "database":
      return <FeaturePage title="Database Intelligence" icon={Database}
        description="Manage and optimize databases"
        features={["SQL Queries", "Schema Management", "Query Optimization", "Database Creation", "Data Export", "Performance Tuning"]} />;
    case "learning":
      return <FeaturePage title="Learning Mode" icon={GraduationCap}
        description="Interactive programming tutorials"
        features={["Python Lessons", "JavaScript Tutorials", "Interactive Exercises", "Code Challenges", "Progress Tracking", "Structured Courses"]} />;
    case "collaboration":
      return <FeaturePage title="Collaboration" icon={GitBranch}
        description="Code review and developer collaboration"
        features={["Code Review", "Doc Generation", "Commit Messages", "Progress Tracking", "Pair Programming", "PR Analysis"]} />;
    case "marketplace":
      return <FeaturePage title="Agent Marketplace" icon={Store}
        description="Install and manage AI agents"
        features={["Browse Agents", "Install Modules", "Category Filtering", "Ratings & Reviews", "Auto Updates", "Custom Agents"]} />;
    case "performance":
      return <FeaturePage title="Performance" icon={Zap}
        description="Monitor and optimize system performance"
        features={["Response Time", "Throughput Metrics", "Error Rate", "Cache Analytics", "Optimization Tips", "Performance History"]} />;
    case "devices":
      return <FeaturePage title="Multi-Device" icon={Wifi}
        description="Control multiple devices and systems"
        features={["Phone Control", "Server Management", "IoT Devices", "Home Automation", "Device Status", "Remote Commands"]} />;
    case "testing":
      return <FeaturePage title="Testing Agent" icon={TestTube}
        description="Automated testing and verification"
        features={["Unit Test Generation", "Integration Testing", "API Verification", "Coverage Reports", "Regression Testing", "Load Testing"]} />;
    case "self-improve":
      return <FeaturePage title="Self-Improvement" icon={Users}
        description="Analyze and improve the system"
        features={["Codebase Analysis", "Inefficiency Detection", "Refactoring Suggestions", "Module Upgrades", "Performance Plans", "Auto-Optimization"]} />;
    default: return <ChatPage />;
  }
}

export default function App() {
  const [page, setPage] = useState<Page>("chat");
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [notifCount, setNotifCount] = useState(0);

  useEffect(() => {
    notificationApi.count().then((r) => setNotifCount(r.unread)).catch(() => {});
  }, []);

  return (
    <div className="h-screen flex bg-zinc-950 text-zinc-100">
      <aside className={`${sidebarOpen ? "w-56" : "w-14"} bg-zinc-900 border-r border-zinc-700 flex flex-col transition-all duration-200`}>
        <div className="p-3 border-b border-zinc-700 flex items-center gap-2">
          {sidebarOpen && (
            <div className="flex-1 flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center">
                <Zap size={16} className="text-white" />
              </div>
              <span className="font-bold text-sm">JARVIS</span>
            </div>
          )}
          <button onClick={() => setSidebarOpen(!sidebarOpen)} className="p-1.5 rounded-lg hover:bg-zinc-800">
            {sidebarOpen ? <ChevronLeft size={16} /> : <Menu size={16} />}
          </button>
        </div>
        <nav className="flex-1 overflow-y-auto py-2">
          {NAV_ITEMS.map(({ id, icon: Icon, label }) => (
            <button key={id} onClick={() => setPage(id)}
              className={`w-full flex items-center gap-2.5 px-3 py-2 text-sm transition-colors ${page === id ? "bg-zinc-800 text-blue-400 border-r-2 border-blue-500" : "text-zinc-400 hover:text-zinc-200 hover:bg-zinc-800/50"}`}
              title={label}>
              <Icon size={18} className="shrink-0" />
              {sidebarOpen && <span className="truncate">{label}</span>}
              {id === "notifications" && notifCount > 0 && sidebarOpen && (
                <span className="ml-auto px-1.5 py-0.5 rounded-full bg-red-500 text-xs text-white">{notifCount}</span>
              )}
            </button>
          ))}
        </nav>
        {sidebarOpen && (
          <div className="p-3 border-t border-zinc-700 text-xs text-zinc-500 text-center">JARVIS v1.0.0</div>
        )}
      </aside>
      <main className="flex-1 flex flex-col overflow-hidden">
        <header className="h-12 bg-zinc-900 border-b border-zinc-700 flex items-center justify-between px-4">
          <h1 className="text-sm font-semibold text-zinc-200">
            {NAV_ITEMS.find((n) => n.id === page)?.label || "JARVIS"}
          </h1>
          <div className="flex items-center gap-3">
            <button onClick={() => setPage("notifications")} className="relative p-1.5 rounded-lg hover:bg-zinc-800">
              <Bell size={16} className="text-zinc-400" />
              {notifCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 w-3.5 h-3.5 rounded-full bg-red-500 text-xs text-white flex items-center justify-center">
                  {notifCount}
                </span>
              )}
            </button>
            <button onClick={() => setPage("settings")} className="p-1.5 rounded-lg hover:bg-zinc-800">
              <Settings size={16} className="text-zinc-400" />
            </button>
          </div>
        </header>
        <div className="flex-1 overflow-hidden">
          <PageContent page={page} />
        </div>
      </main>
    </div>
  );
}
