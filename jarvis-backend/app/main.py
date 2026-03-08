"""JARVIS - Advanced Autonomous AI System API."""
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import json

from app.database import init_db
from app.models import (
    ChatCreate, ChatUpdate, ChatSendMessage, ProjectCreate, ProjectBuildRequest,
    VoiceTranscribeRequest, VoiceSynthesizeRequest,
    PCCommand, PCAppAction, PCFileOperation, PCSystemControl,
    AgentTask,
    ModelSelectRequest,
    SecurityPermission, SecurityApproval, EthicsCheck,
    DocumentUpload, DocumentQuestion,
    ResearchRequest,
    PluginInstall, PluginConfig,
    ScheduledTaskCreate,
    MemoryStore,
    WorkflowCreate,
    UserPreferences,
    DeployRequest,
    AnalysisRequest, ChartRequest,
    DBQueryRequest, DBCreateRequest,
    LearningSessionCreate,
    LanguageSessionCreate, LanguagePracticeRequest,
    CodeReviewRequest, CommitMessageRequest,
    MultiModalInput,
    DeviceCommand,
)

app = FastAPI(
    title="JARVIS - Advanced AI System",
    description="Multi-capability AI operating assistant and autonomous developer",
    version="1.0.0"
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "system": "JARVIS", "version": "1.0.0"}


# ==================== Chat Routes ====================
from app.modules.chat import (
    create_chat, get_chats, get_chat, update_chat, delete_chat,
    get_messages, add_message, generate_ai_response
)


@app.post("/api/chats")
async def api_create_chat(data: ChatCreate):
    return create_chat(data.title)


@app.get("/api/chats")
async def api_get_chats(search: Optional[str] = None, archived: bool = False):
    return get_chats(search, archived)


@app.get("/api/chats/{chat_id}")
async def api_get_chat(chat_id: str):
    chat = get_chat(chat_id)
    if not chat:
        raise HTTPException(404, "Chat not found")
    return chat


@app.put("/api/chats/{chat_id}")
async def api_update_chat(chat_id: str, data: ChatUpdate):
    chat = update_chat(chat_id, data.title, data.pinned, data.archived)
    if not chat:
        raise HTTPException(404, "Chat not found")
    return chat


@app.delete("/api/chats/{chat_id}")
async def api_delete_chat(chat_id: str):
    delete_chat(chat_id)
    return {"status": "deleted"}


@app.get("/api/chats/{chat_id}/messages")
async def api_get_messages(chat_id: str):
    return get_messages(chat_id)


@app.post("/api/chats/{chat_id}/messages")
async def api_send_message(chat_id: str, data: ChatSendMessage):
    chat = get_chat(chat_id)
    if not chat:
        raise HTTPException(404, "Chat not found")
    add_message(chat_id, "user", data.content)
    response = generate_ai_response(chat_id, data.content, data.model)
    return response


# ==================== Voice Routes ====================
from app.modules.voice import voice_engine


@app.post("/api/voice/transcribe")
async def api_voice_transcribe(data: VoiceTranscribeRequest):
    return voice_engine.transcribe(data.audio_data, data.language)


@app.post("/api/voice/synthesize")
async def api_voice_synthesize(data: VoiceSynthesizeRequest):
    return voice_engine.synthesize(data.text, data.voice, data.speed)


@app.post("/api/voice/wake-word")
async def api_voice_wake_word(data: VoiceTranscribeRequest):
    return voice_engine.detect_wake_word(data.audio_data)


@app.post("/api/voice/start-listening")
async def api_voice_start():
    return voice_engine.start_listening()


@app.post("/api/voice/stop-listening")
async def api_voice_stop():
    return voice_engine.stop_listening()


@app.get("/api/voice/status")
async def api_voice_status():
    return voice_engine.get_status()


@app.post("/api/voice/recognize-command")
async def api_voice_recognize(data: VoiceSynthesizeRequest):
    return voice_engine.recognize_command(data.text)


# ==================== PC Automation Routes ====================
from app.modules.pc_automation import pc_automation


@app.post("/api/pc/execute")
async def api_pc_execute(data: PCCommand):
    return pc_automation.execute_command(data.command, data.args, data.sudo)


@app.post("/api/pc/open-app")
async def api_pc_open_app(data: PCAppAction):
    if data.action == "close":
        return pc_automation.close_app(data.app_name)
    return pc_automation.open_app(data.app_name, data.args)


@app.post("/api/pc/file-ops")
async def api_pc_file_ops(data: PCFileOperation):
    return pc_automation.file_operation(data.operation, data.path, data.destination, data.content)


@app.post("/api/pc/system-control")
async def api_pc_system_control(data: PCSystemControl):
    return pc_automation.system_control(data.action, data.value)


@app.get("/api/pc/system-info")
async def api_pc_system_info():
    return pc_automation.get_system_info()


@app.get("/api/pc/history")
async def api_pc_history():
    return pc_automation.get_history()


# ==================== Project Builder Routes ====================
from app.modules.project_builder import (
    create_project, get_projects, get_project, get_project_files,
    get_project_logs, build_project, debug_project, delete_project
)


@app.post("/api/projects")
async def api_create_project(data: ProjectCreate):
    return create_project(data.name, data.description, data.tech_stack)


@app.get("/api/projects")
async def api_get_projects():
    return get_projects()


@app.get("/api/projects/{project_id}")
async def api_get_project(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    return project


@app.delete("/api/projects/{project_id}")
async def api_delete_project(project_id: str):
    delete_project(project_id)
    return {"status": "deleted"}


@app.get("/api/projects/{project_id}/files")
async def api_get_project_files(project_id: str):
    return get_project_files(project_id)


@app.get("/api/projects/{project_id}/logs")
async def api_get_project_logs(project_id: str):
    return get_project_logs(project_id)


@app.post("/api/projects/{project_id}/build")
async def api_build_project(project_id: str, data: ProjectBuildRequest):
    return build_project(project_id, data.instruction)


@app.post("/api/projects/{project_id}/debug")
async def api_debug_project(project_id: str):
    return debug_project(project_id)


# ==================== Agent Routes ====================
from app.modules.agents import agent_orchestrator


@app.post("/api/agents/execute")
async def api_agent_execute(data: AgentTask):
    return agent_orchestrator.execute_task(data.task, data.context, data.agent_type)


@app.get("/api/agents/status")
async def api_agent_status():
    return agent_orchestrator.get_all_status()


@app.post("/api/agents/{agent_type}")
async def api_agent_specific(agent_type: str, data: AgentTask):
    return agent_orchestrator.execute_task(data.task, data.context, agent_type)


# ==================== Model Management Routes ====================
from app.modules.model_manager import model_manager


@app.get("/api/models")
async def api_get_models():
    return model_manager.get_models()


@app.get("/api/models/status")
async def api_model_status():
    return model_manager.get_model_status()


@app.get("/api/models/active")
async def api_active_models():
    return model_manager.get_active_models()


@app.post("/api/models/select")
async def api_select_model(data: ModelSelectRequest):
    return model_manager.set_task_model(data.task_type, data.model_id)


@app.get("/api/models/auto-select/{task_type}")
async def api_auto_select_model(task_type: str):
    return model_manager.select_model_for_task(task_type)


# ==================== Monitoring Routes ====================
from app.modules.monitoring import system_monitor


@app.get("/api/monitoring/system")
async def api_system_metrics():
    return system_monitor.get_system_metrics()


@app.get("/api/monitoring/dashboard")
async def api_monitoring_dashboard():
    return system_monitor.get_dashboard()


@app.get("/api/monitoring/processes")
async def api_processes():
    return system_monitor.get_process_info()


@app.get("/api/monitoring/network")
async def api_network():
    return system_monitor.get_network_info()


@app.get("/api/monitoring/tasks")
async def api_active_tasks():
    return system_monitor.get_active_tasks()


# ==================== Security Routes ====================
from app.modules.security import security_manager


@app.post("/api/security/check-command")
async def api_check_command(data: PCCommand):
    return security_manager.check_command(data.command)


@app.post("/api/security/check-file")
async def api_check_file(data: PCFileOperation):
    return security_manager.check_file_access(data.path, data.operation)


@app.post("/api/security/request-permission")
async def api_request_permission(data: SecurityPermission):
    return security_manager.request_permission(data.action, data.resource, data.reason)


@app.post("/api/security/approve")
async def api_approve_permission(data: SecurityApproval):
    return security_manager.approve_permission(data.permission_id, data.approved, data.reason)


@app.get("/api/security/pending")
async def api_pending_approvals():
    return security_manager.get_pending_approvals()


@app.get("/api/security/audit-log")
async def api_audit_log(limit: int = 50):
    return security_manager.get_audit_log(limit)


@app.post("/api/security/ethics-check")
async def api_ethics_check(data: EthicsCheck):
    return security_manager.ethics_check(data.action, data.context)


# ==================== Document Intelligence Routes ====================
from app.modules.documents import document_processor


@app.post("/api/documents/upload")
async def api_upload_document(data: DocumentUpload):
    return document_processor.upload_document(data.name, data.content, data.doc_type)


@app.get("/api/documents")
async def api_get_documents():
    return document_processor.get_documents()


@app.get("/api/documents/{doc_id}")
async def api_get_document(doc_id: str):
    doc = document_processor.get_document(doc_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    return doc


@app.post("/api/documents/{doc_id}/summarize")
async def api_summarize_document(doc_id: str):
    return document_processor.summarize(doc_id)


@app.post("/api/documents/{doc_id}/ask")
async def api_ask_document(doc_id: str, data: DocumentQuestion):
    return document_processor.answer_question(doc_id, data.question)


@app.post("/api/documents/{doc_id}/analyze")
async def api_analyze_document(doc_id: str):
    return document_processor.analyze(doc_id)


@app.delete("/api/documents/{doc_id}")
async def api_delete_document(doc_id: str):
    document_processor.delete_document(doc_id)
    return {"status": "deleted"}


# ==================== Research Routes ====================
from app.modules.research import research_engine


@app.post("/api/research/search")
async def api_research_search(data: ResearchRequest):
    return research_engine.start_research(data.query, data.depth, data.sources)


@app.post("/api/research/deep")
async def api_deep_research(data: ResearchRequest):
    return research_engine.deep_research(data.query)


@app.get("/api/research/reports")
async def api_research_reports():
    return research_engine.get_reports()


@app.get("/api/research/reports/{report_id}")
async def api_research_report(report_id: str):
    report = research_engine.get_report(report_id)
    if not report:
        raise HTTPException(404, "Report not found")
    return report


@app.post("/api/research/web-search")
async def api_web_search(data: ResearchRequest):
    return research_engine.web_search(data.query)


@app.delete("/api/research/reports/{report_id}")
async def api_delete_report(report_id: str):
    research_engine.delete_report(report_id)
    return {"status": "deleted"}


# ==================== Plugin Routes ====================
from app.modules.plugins import plugin_manager


@app.get("/api/plugins")
async def api_get_plugins():
    return plugin_manager.get_plugins()


@app.get("/api/plugins/catalog")
async def api_plugin_catalog():
    return plugin_manager.get_catalog()


@app.post("/api/plugins/install")
async def api_install_plugin(data: PluginInstall):
    return plugin_manager.install_plugin(data.name, data.source, data.config)


@app.put("/api/plugins/{plugin_id}")
async def api_update_plugin(plugin_id: str, data: PluginConfig):
    result = plugin_manager.update_plugin(plugin_id, data.enabled, data.config)
    if not result:
        raise HTTPException(404, "Plugin not found")
    return result


@app.delete("/api/plugins/{plugin_id}")
async def api_uninstall_plugin(plugin_id: str):
    plugin_manager.uninstall_plugin(plugin_id)
    return {"status": "uninstalled"}


# ==================== Scheduler Routes ====================
from app.modules.scheduler import task_scheduler


@app.post("/api/scheduler/tasks")
async def api_create_scheduled_task(data: ScheduledTaskCreate):
    return task_scheduler.create_task(data.name, data.task_type, data.schedule, data.config)


@app.get("/api/scheduler/tasks")
async def api_get_scheduled_tasks():
    return task_scheduler.get_tasks()


@app.get("/api/scheduler/tasks/{task_id}")
async def api_get_scheduled_task(task_id: str):
    task = task_scheduler.get_task(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return task


@app.put("/api/scheduler/tasks/{task_id}")
async def api_update_scheduled_task(task_id: str, data: ScheduledTaskCreate):
    result = task_scheduler.update_task(task_id, schedule=data.schedule, config=data.config)
    if not result:
        raise HTTPException(404, "Task not found")
    return result


@app.delete("/api/scheduler/tasks/{task_id}")
async def api_delete_scheduled_task(task_id: str):
    task_scheduler.delete_task(task_id)
    return {"status": "deleted"}


@app.post("/api/scheduler/tasks/{task_id}/run")
async def api_run_scheduled_task(task_id: str):
    return task_scheduler.run_task(task_id)


# ==================== Memory Routes ====================
from app.modules.memory import memory_manager


@app.post("/api/memory")
async def api_store_memory(data: MemoryStore):
    return memory_manager.store(data.category, data.key, data.value, data.importance)


@app.get("/api/memory")
async def api_get_memories(category: Optional[str] = None, query: Optional[str] = None):
    return memory_manager.recall(category=category, query=query)


@app.get("/api/memory/categories")
async def api_memory_categories():
    return memory_manager.get_categories()


@app.delete("/api/memory/{memory_id}")
async def api_delete_memory(memory_id: str):
    memory_manager.delete(memory_id)
    return {"status": "deleted"}


@app.get("/api/memory/timeline")
async def api_timeline(limit: int = 50, event_type: Optional[str] = None):
    return memory_manager.get_timeline(limit, event_type)


@app.post("/api/memory/timeline")
async def api_add_timeline_event(event_type: str = "general", title: str = "", description: str = ""):
    return memory_manager.add_timeline_event(event_type, title, description)


# ==================== Workflow Routes ====================
from app.modules.workflow import workflow_manager


@app.post("/api/workflows")
async def api_create_workflow(data: WorkflowCreate):
    nodes = [n.model_dump() for n in data.nodes]
    edges = [e.model_dump() for e in data.edges]
    return workflow_manager.create_workflow(data.name, data.description, nodes, edges)


@app.get("/api/workflows")
async def api_get_workflows():
    return workflow_manager.get_workflows()


@app.get("/api/workflows/templates")
async def api_workflow_templates():
    return workflow_manager.get_templates()


@app.get("/api/workflows/{workflow_id}")
async def api_get_workflow(workflow_id: str):
    wf = workflow_manager.get_workflow(workflow_id)
    if not wf:
        raise HTTPException(404, "Workflow not found")
    return wf


@app.put("/api/workflows/{workflow_id}")
async def api_update_workflow(workflow_id: str, data: WorkflowCreate):
    nodes = [n.model_dump() for n in data.nodes]
    edges = [e.model_dump() for e in data.edges]
    result = workflow_manager.update_workflow(workflow_id, data.name, data.description, nodes, edges)
    if not result:
        raise HTTPException(404, "Workflow not found")
    return result


@app.delete("/api/workflows/{workflow_id}")
async def api_delete_workflow(workflow_id: str):
    workflow_manager.delete_workflow(workflow_id)
    return {"status": "deleted"}


@app.post("/api/workflows/{workflow_id}/execute")
async def api_execute_workflow(workflow_id: str):
    return workflow_manager.execute_workflow(workflow_id)


@app.post("/api/workflows/from-template/{template_id}")
async def api_create_from_template(template_id: str):
    result = workflow_manager.create_from_template(template_id)
    if not result:
        raise HTTPException(404, "Template not found")
    return result


# ==================== Notification Routes ====================
from app.modules.notifications import notification_manager


@app.get("/api/notifications")
async def api_get_notifications(unread_only: bool = False):
    return notification_manager.get_all(unread_only)


@app.get("/api/notifications/count")
async def api_notification_count():
    return {"unread": notification_manager.get_unread_count()}


@app.put("/api/notifications/{notif_id}/read")
async def api_mark_read(notif_id: str):
    notification_manager.mark_read(notif_id)
    return {"status": "read"}


@app.put("/api/notifications/read-all")
async def api_mark_all_read():
    notification_manager.mark_all_read()
    return {"status": "all_read"}


@app.delete("/api/notifications/{notif_id}")
async def api_delete_notification(notif_id: str):
    notification_manager.delete(notif_id)
    return {"status": "deleted"}


# ==================== User Preferences Routes ====================
from app.modules.preferences import preferences_manager


@app.get("/api/settings")
async def api_get_settings():
    return preferences_manager.get_preferences()


@app.put("/api/settings")
async def api_update_settings(data: UserPreferences):
    kwargs = {k: v for k, v in data.model_dump().items() if v is not None}
    return preferences_manager.update_preferences(**kwargs)


@app.post("/api/settings/reset")
async def api_reset_settings():
    return preferences_manager.reset_preferences()


@app.get("/api/settings/export")
async def api_export_settings():
    return {"data": preferences_manager.export_preferences()}


# ==================== Deployment Routes ====================
from app.modules.deployment import deployment_manager


@app.post("/api/deploy")
async def api_deploy(data: DeployRequest):
    return deployment_manager.deploy(data.project_id, data.target, data.config)


@app.get("/api/deploy/{project_id}/status")
async def api_deploy_status(project_id: str):
    return deployment_manager.get_deployment_status(project_id)


# ==================== Data Analysis Routes ====================
from app.modules.data_analysis import data_analyzer


@app.post("/api/analysis/analyze")
async def api_analyze_data(data: AnalysisRequest):
    return data_analyzer.analyze(data.data, data.analysis_type, data.query)


@app.post("/api/analysis/chart")
async def api_generate_chart(data: ChartRequest):
    return data_analyzer.generate_chart_data(data.data, data.chart_type, data.x_field, data.y_field, data.title)


@app.post("/api/analysis/report")
async def api_generate_report(data: AnalysisRequest):
    return data_analyzer.generate_report(data.data)


# ==================== Database Intelligence Routes ====================
from app.modules.database_intel import database_intelligence


@app.post("/api/database/query")
async def api_db_query(data: DBQueryRequest):
    return database_intelligence.execute_query(data.query, data.database)


@app.post("/api/database/create")
async def api_db_create(data: DBCreateRequest):
    return database_intelligence.create_database(data.name, data.schema_def)


@app.get("/api/database/schema")
async def api_db_schema(database: str = "default"):
    return database_intelligence.get_schema(database)


@app.post("/api/database/optimize")
async def api_db_optimize(data: DBQueryRequest):
    return database_intelligence.optimize_query(data.query)


@app.get("/api/database/list")
async def api_db_list():
    return database_intelligence.get_databases()


# ==================== Learning Routes ====================
from app.modules.learning import learning_engine


@app.post("/api/learning/sessions")
async def api_create_learning_session(data: LearningSessionCreate):
    return learning_engine.create_session(data.topic, data.language, data.level)


@app.get("/api/learning/sessions")
async def api_get_learning_sessions():
    return learning_engine.get_sessions()


@app.get("/api/learning/courses")
async def api_get_courses():
    return learning_engine.get_available_courses()


@app.get("/api/learning/lesson/{language}/{level}/{index}")
async def api_get_lesson(language: str, level: str, index: int):
    lesson = learning_engine.get_lesson(language, level, index)
    if not lesson:
        raise HTTPException(404, "Lesson not found")
    return lesson


@app.post("/api/learning/evaluate")
async def api_evaluate_exercise(code: str = "", language: str = "python", exercise: str = ""):
    return learning_engine.evaluate_exercise(code, language, exercise)


# ==================== Language Practice Routes ====================
from app.modules.language_practice import language_practice


@app.post("/api/language/sessions")
async def api_create_language_session(data: LanguageSessionCreate):
    return language_practice.create_session(data.target_language, data.level)


@app.get("/api/language/sessions")
async def api_get_language_sessions():
    return language_practice.get_sessions()


@app.post("/api/language/practice")
async def api_language_practice(data: LanguagePracticeRequest):
    return language_practice.practice(data.session_id, data.user_input, data.practice_type)


@app.get("/api/language/exercises/{language}")
async def api_language_exercises(language: str):
    return language_practice.get_exercises(language)


@app.get("/api/language/phrases/{language}")
async def api_language_phrases(language: str):
    return language_practice.get_phrases(language)


@app.get("/api/language/available")
async def api_available_languages():
    return language_practice.get_available_languages()


# ==================== Collaboration Routes ====================
from app.modules.collaboration import collaboration_engine


@app.post("/api/collaboration/review")
async def api_code_review(data: CodeReviewRequest):
    return collaboration_engine.review_code(data.code, data.language, data.context)


@app.post("/api/collaboration/docs")
async def api_generate_docs(data: CodeReviewRequest):
    return collaboration_engine.generate_documentation(data.code, data.language)


@app.post("/api/collaboration/commit-message")
async def api_commit_message(data: CommitMessageRequest):
    return collaboration_engine.generate_commit_message(data.diff, data.context)


@app.get("/api/collaboration/progress/{project_id}")
async def api_project_progress(project_id: str):
    return collaboration_engine.track_progress(project_id)


# ==================== Marketplace Routes ====================
from app.modules.marketplace import marketplace_manager


@app.get("/api/marketplace")
async def api_marketplace_catalog(category: Optional[str] = None, search: Optional[str] = None):
    return marketplace_manager.get_catalog(category, search)


@app.post("/api/marketplace/install/{agent_id}")
async def api_marketplace_install(agent_id: str):
    return marketplace_manager.install_agent(agent_id)


@app.delete("/api/marketplace/uninstall/{agent_id}")
async def api_marketplace_uninstall(agent_id: str):
    return marketplace_manager.uninstall_agent(agent_id)


@app.get("/api/marketplace/installed")
async def api_marketplace_installed():
    return marketplace_manager.get_installed()


@app.get("/api/marketplace/categories")
async def api_marketplace_categories():
    return marketplace_manager.get_categories()


# ==================== Multi-Modal Routes ====================
from app.modules.multi_modal import multi_modal_processor


@app.post("/api/multi-modal/process")
async def api_multi_modal(data: MultiModalInput):
    return multi_modal_processor.process(data.input_type, data.data, data.prompt)


@app.get("/api/multi-modal/supported")
async def api_multi_modal_types():
    return multi_modal_processor.get_supported_types()


# ==================== Self-Improvement Routes ====================
from app.modules.self_improve import self_improvement_engine


@app.get("/api/self-improve/analyze")
async def api_self_analyze():
    return self_improvement_engine.analyze_codebase()


@app.get("/api/self-improve/inefficiencies")
async def api_self_inefficiencies():
    return self_improvement_engine.detect_inefficiencies()


@app.get("/api/self-improve/refactoring")
async def api_self_refactoring():
    return self_improvement_engine.suggest_refactoring()


@app.get("/api/self-improve/plan")
async def api_self_improvement_plan():
    return self_improvement_engine.get_improvement_plan()


@app.get("/api/self-improve/module/{module_name}")
async def api_self_upgrade_module(module_name: str):
    return self_improvement_engine.upgrade_module(module_name)


# ==================== Multi-Device Routes ====================
from app.modules.multi_device import multi_device_manager


@app.get("/api/devices")
async def api_get_devices():
    return multi_device_manager.get_devices()


@app.post("/api/devices/register")
async def api_register_device(name: str, device_type: str, ip: Optional[str] = None):
    return multi_device_manager.register_device(name, device_type, ip)


@app.get("/api/devices/{device_id}")
async def api_get_device(device_id: str):
    device = multi_device_manager.get_device(device_id)
    if not device:
        raise HTTPException(404, "Device not found")
    return device


@app.post("/api/devices/command")
async def api_device_command(data: DeviceCommand):
    return multi_device_manager.send_command(data.device_id, data.command, data.args)


@app.delete("/api/devices/{device_id}")
async def api_remove_device(device_id: str):
    if multi_device_manager.remove_device(device_id):
        return {"status": "removed"}
    raise HTTPException(400, "Cannot remove device")


@app.get("/api/devices/types/list")
async def api_device_types():
    return multi_device_manager.get_device_types()


# ==================== Performance Routes ====================
from app.modules.performance import performance_optimizer


@app.get("/api/performance/metrics")
async def api_performance_metrics():
    return performance_optimizer.get_metrics()


@app.get("/api/performance/analyze")
async def api_performance_analyze():
    return performance_optimizer.analyze_performance()


@app.get("/api/performance/history")
async def api_performance_history(limit: int = 50):
    return performance_optimizer.get_history(limit)


@app.post("/api/performance/optimize")
async def api_performance_optimize():
    return performance_optimizer.optimize()


# ==================== Testing Agent Routes ====================
from app.modules.testing_agent import testing_engine


@app.post("/api/testing/generate")
async def api_generate_tests(data: CodeReviewRequest):
    return testing_engine.generate_tests(data.code, data.language)


@app.post("/api/testing/run")
async def api_run_tests(data: CodeReviewRequest):
    return testing_engine.run_tests(data.code, data.language)


@app.post("/api/testing/verify-api")
async def api_verify_api(endpoints: list[dict] = []):
    return testing_engine.verify_api(endpoints)


@app.post("/api/testing/integration/{project_id}")
async def api_integration_test(project_id: str):
    return testing_engine.integration_test(project_id)


# ==================== WebSocket for Real-time ====================
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass


ws_manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "chat":
                response = {"type": "chat_response", "content": "Message received"}
                await websocket.send_json(response)
            elif msg.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            else:
                await websocket.send_json({"type": "ack", "received": msg})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
