"""MCP Server for Plate Assure API - Test Projects, Suites, Cases, Runs, and AI Test Generation."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.server.sse import SseServerTransport
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.responses import JSONResponse
from mcp.types import (
    Tool,
    TextContent,
    CallToolResult,
)

from .client import PlateTestClient, PlateTestAPIError, _request_token
from .config import settings


# Initialize MCP server
server = Server("plate-assure-mcp")

# Global client instance
_client: PlateTestClient | None = None


def get_client() -> PlateTestClient:
    """Get or create the Plate Test Automation API client."""
    global _client
    if _client is None:
        _client = PlateTestClient(
            base_url=settings.plate_assure_api_url,
            timeout=settings.request_timeout
        )
    return _client


def format_response(data: Any) -> str:
    """Format response data as JSON string."""
    return json.dumps(data, indent=2, default=str)


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools for interacting with Plate Test Automation API."""
    return [
        # ===== Health =====
        Tool(
            name="test_health_check",
            description="Check if the Plate Test Automation service is healthy and running",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        
        # ===== Test Projects =====
        Tool(
            name="test_list_projects",
            description="Get all test automation projects",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="test_get_project",
            description="Get a specific test project by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"}
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="test_create_project",
            description="Create a new test automation project",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Test project name"},
                    "description": {"type": "string", "description": "Test project description"},
                    "base_url": {"type": "string", "description": "Base URL for the application under test"},
                    "framework": {"type": "string", "description": "Test framework (playwright, cypress)"},
                    "language": {"type": "string", "description": "Programming language (typescript, javascript, python)"}
                },
                "required": ["name", "base_url"]
            }
        ),
        Tool(
            name="test_update_project",
            description="Update an existing test project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"},
                    "name": {"type": "string", "description": "New project name"},
                    "description": {"type": "string", "description": "New project description"},
                    "base_url": {"type": "string", "description": "New base URL"},
                    "status": {"type": "string", "description": "Project status (active, archived)"}
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="test_delete_project",
            description="Delete a test project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"}
                },
                "required": ["project_id"]
            }
        ),
        
        # ===== Test Suites =====
        Tool(
            name="test_list_suites",
            description="Get all test suites, optionally filtered by project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Optional: Filter by project ID"}
                },
                "required": []
            }
        ),
        Tool(
            name="test_get_suite",
            description="Get a specific test suite with its test cases",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "The test suite ID"}
                },
                "required": ["suite_id"]
            }
        ),
        Tool(
            name="test_create_suite",
            description="Create a new test suite",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Parent project ID"},
                    "name": {"type": "string", "description": "Test suite name"},
                    "description": {"type": "string", "description": "Test suite description"},
                    "status": {"type": "string", "description": "Suite status (draft, active, archived)"}
                },
                "required": ["project_id", "name"]
            }
        ),
        Tool(
            name="test_update_suite",
            description="Update an existing test suite",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "The test suite ID"},
                    "name": {"type": "string", "description": "New suite name"},
                    "description": {"type": "string", "description": "New suite description"},
                    "status": {"type": "string", "description": "New status"}
                },
                "required": ["suite_id"]
            }
        ),
        Tool(
            name="test_delete_suite",
            description="Delete a test suite",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "The test suite ID"}
                },
                "required": ["suite_id"]
            }
        ),
        Tool(
            name="test_export_suite",
            description="Export a test suite as Playwright or Cypress code",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "The test suite ID"},
                    "framework": {"type": "string", "description": "Export framework (playwright, cypress)"},
                    "language": {"type": "string", "description": "Programming language (typescript, javascript, python)"}
                },
                "required": ["suite_id"]
            }
        ),
        
        # ===== Test Cases =====
        Tool(
            name="test_list_cases",
            description="Get all test cases, optionally filtered by suite",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "Optional: Filter by suite ID"}
                },
                "required": []
            }
        ),
        Tool(
            name="test_get_case",
            description="Get a specific test case with its steps",
            inputSchema={
                "type": "object",
                "properties": {
                    "case_id": {"type": "string", "description": "The test case ID"}
                },
                "required": ["case_id"]
            }
        ),
        Tool(
            name="test_create_case",
            description="Create a new test case",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "Parent suite ID"},
                    "name": {"type": "string", "description": "Test case name"},
                    "description": {"type": "string", "description": "Test case description"},
                    "priority": {"type": "string", "description": "Priority (low, medium, high, critical)"},
                    "steps": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "type": {"type": "string", "description": "Step type (navigate, click, fill, assert, etc.)"},
                                "selector": {"type": "string", "description": "CSS/XPath selector"},
                                "value": {"type": "string", "description": "Input value or expected value"},
                                "description": {"type": "string", "description": "Step description"}
                            }
                        },
                        "description": "Test steps"
                    }
                },
                "required": ["suite_id", "name"]
            }
        ),
        Tool(
            name="test_update_case",
            description="Update an existing test case",
            inputSchema={
                "type": "object",
                "properties": {
                    "case_id": {"type": "string", "description": "The test case ID"},
                    "name": {"type": "string", "description": "New case name"},
                    "description": {"type": "string", "description": "New description"},
                    "priority": {"type": "string", "description": "New priority"},
                    "status": {"type": "string", "description": "New status"},
                    "steps": {"type": "array", "items": {"type": "object"}, "description": "Updated test steps"}
                },
                "required": ["case_id"]
            }
        ),
        Tool(
            name="test_delete_case",
            description="Delete a test case",
            inputSchema={
                "type": "object",
                "properties": {
                    "case_id": {"type": "string", "description": "The test case ID"}
                },
                "required": ["case_id"]
            }
        ),
        
        # ===== Test Runs =====
        Tool(
            name="test_list_runs",
            description="Get all test runs, optionally filtered by suite",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "Optional: Filter by suite ID"}
                },
                "required": []
            }
        ),
        Tool(
            name="test_get_run",
            description="Get a specific test run with results",
            inputSchema={
                "type": "object",
                "properties": {
                    "run_id": {"type": "string", "description": "The test run ID"}
                },
                "required": ["run_id"]
            }
        ),
        Tool(
            name="test_trigger_run",
            description="Trigger a new test run for a suite",
            inputSchema={
                "type": "object",
                "properties": {
                    "suite_id": {"type": "string", "description": "Suite ID to run"},
                    "environment": {"type": "string", "description": "Target environment (e.g., 'staging', 'production')"}
                },
                "required": ["suite_id"]
            }
        ),
        
        # ===== Workspace Test Runs =====
        Tool(
            name="test_start_workspace_run",
            description=(
                "Execute tests in the project's cloned workspace via its own build tool "
                "(Maven / Gradle / pytest). "
                "This is ASYNCHRONOUS: it returns a run_id immediately while the tests "
                "continue running. You MUST then call test_get_workspace_run with that "
                "run_id (polling every few seconds) until status is 'passed', 'failed', "
                "or 'cancelled' before reporting results to the user. "
                "Provide either test_class (e.g. 'com.example.LoginTest') or file_path "
                "(workspace-relative, e.g. 'src/test/java/com/example/LoginTest.java'). "
                "If neither is given, the full test suite runs."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"},
                    "file_path": {"type": "string", "description": "Workspace-relative test file path (Java or Python). For Java, the fully-qualified class is derived automatically."},
                    "test_class": {"type": "string", "description": "Fully-qualified Java class name (mutually exclusive with file_path for JVM projects)"},
                    "test_method": {"type": "string", "description": "Optional: restrict execution to a single test method"},
                },
                "required": ["project_id"],
            },
        ),
        Tool(
            name="test_get_workspace_run",
            description=(
                "Poll the status of a workspace test run previously started with "
                "test_start_workspace_run. Returns { status, build_tool, target_class, "
                "started_at, ended_at?, duration_ms, exit_code?, error?, tail[] } where "
                "status is one of 'running', 'passed', 'failed', 'cancelled' and tail "
                "is the most recent output lines (up to 200). "
                "Call this repeatedly (every 2-5 seconds) until status != 'running'."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"},
                    "run_id": {"type": "string", "description": "The run ID returned by test_start_workspace_run"},
                },
                "required": ["project_id", "run_id"],
            },
        ),
        Tool(
            name="test_cancel_workspace_run",
            description=(
                "Cancel (kill) an in-progress workspace test run. DESTRUCTIVE: this "
                "terminates the underlying build process and cannot be undone. Confirm "
                "with the user before calling. Only valid while status is 'running'."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"},
                    "run_id": {"type": "string", "description": "The run ID to cancel"},
                },
                "required": ["project_id", "run_id"],
            },
        ),

        # ===== Workspace File Access =====
        Tool(
            name="workspace_read_file",
            description=(
                "Read the full content of a file from the project's cloned workspace. "
                "Use this to inspect existing test code, configuration files (pom.xml, "
                "build.gradle, requirements.txt), or any other file before making edits. "
                "Returns the file content as a string along with its language and size."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"},
                    "path": {"type": "string", "description": "Workspace-relative file path, e.g. 'src/test/java/com/example/LoginTest.java' or 'pom.xml'"},
                },
                "required": ["project_id", "path"],
            },
        ),
        Tool(
            name="workspace_write_file",
            description=(
                "Write (create or overwrite) a file in the project's cloned workspace. "
                "Use this to implement code changes: edit test files, add new test classes, "
                "update pom.xml dependencies, modify configuration files, etc. "
                "Always read the file first with workspace_read_file so you preserve "
                "existing content you are not changing. After writing, you can trigger a "
                "test run with test_start_workspace_run to verify the changes work."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The test project ID"},
                    "path": {"type": "string", "description": "Workspace-relative file path to write, e.g. 'src/test/java/com/example/LoginTest.java'"},
                    "content": {"type": "string", "description": "The full file content to write"},
                },
                "required": ["project_id", "path", "content"],
            },
        ),

        # ===== Test Scenarios =====
        Tool(
            name="test_list_scenarios",
            description="Get all test scenarios for a project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID to filter scenarios"}
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="test_get_scenario",
            description="Get a specific test scenario",
            inputSchema={
                "type": "object",
                "properties": {
                    "scenario_id": {"type": "string", "description": "The test scenario ID"}
                },
                "required": ["scenario_id"]
            }
        ),
        Tool(
            name="test_create_scenario",
            description="Create a new test scenario",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Parent project ID"},
                    "name": {"type": "string", "description": "Scenario name"},
                    "description": {"type": "string", "description": "Scenario description"},
                    "test_steps": {
                        "type": "array",
                        "items": {"type": "object"},
                        "description": "Test steps for the scenario"
                    },
                    "self_healing_enabled": {"type": "boolean", "description": "Enable AI self-healing for selectors"}
                },
                "required": ["project_id", "name"]
            }
        ),
        Tool(
            name="test_execute_scenario",
            description="Execute a test scenario in a cloud browser",
            inputSchema={
                "type": "object",
                "properties": {
                    "scenario_id": {"type": "string", "description": "The scenario ID to execute"},
                    "environment": {"type": "string", "description": "Target environment"}
                },
                "required": ["scenario_id"]
            }
        ),
        Tool(
            name="test_export_scenario",
            description="Export a test scenario as Playwright or Cypress code",
            inputSchema={
                "type": "object",
                "properties": {
                    "scenario_id": {"type": "string", "description": "The scenario ID to export"},
                    "framework": {"type": "string", "description": "Export framework (playwright, cypress)"},
                    "language": {"type": "string", "description": "Programming language"}
                },
                "required": ["scenario_id"]
            }
        ),
        
        # ===== AI Generation =====
        Tool(
            name="test_generate_test",
            description="Generate a test case from a natural language prompt using AI",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {"type": "string", "description": "Natural language description of the test to generate"},
                    "base_url": {"type": "string", "description": "Base URL of the application to test"},
                    "project_id": {"type": "string", "description": "Optional: Project ID to associate the test with"}
                },
                "required": ["prompt", "base_url"]
            }
        ),
        Tool(
            name="test_analyze_app",
            description="Analyze an application URL and get AI-suggested test scenarios",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL of the application to analyze"}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="test_ai_chat",
            description="Chat with AI for test automation assistance and advice",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {"type": "string", "description": "Your message or question"},
                    "context": {"type": "string", "description": "Optional: Additional context about your testing needs"}
                },
                "required": ["message"]
            }
        ),
        
        # ===== Recording =====
        Tool(
            name="test_start_recording",
            description="Start a browser recording session to capture user actions",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID to associate the recording with"},
                    "url": {"type": "string", "description": "URL to start recording at"}
                },
                "required": ["project_id", "url"]
            }
        ),
        Tool(
            name="test_stop_recording",
            description="Stop a recording session and get the recorded test steps",
            inputSchema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Recording session ID"}
                },
                "required": ["session_id"]
            }
        ),

        # ===== Agent QA (testing AI agents, not browser/UI tests) =====
        Tool(
            name="list_agent_qa_agents",
            description=(
                "List the AI agents registered under test for an Agent QA project "
                "(returns each agent's id, name, and available tools). Use this to "
                "resolve an agent the user names into its real agent_id before "
                "creating a test — never invent an id."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The Agent QA project id (same as the test project id; provided in the page context)."}
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="list_agent_qa_environments",
            description=(
                "List the evaluation environments for an Agent QA project (returns "
                "each environment's id, name, and type). Use this to resolve an "
                "environment the user names into its real environment_id before "
                "creating a test — never invent an id."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The Agent QA project id (provided in the page context)."}
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="create_agent_test_draft",
            description=(
                "Create an Agent QA test case from a user-confirmed proposal. The "
                "server ALWAYS creates it as a DRAFT (never active/runnable) for the "
                "user to review and approve — you cannot bypass that. First resolve "
                "the real agent_id (list_agent_qa_agents) and environment_id "
                "(list_agent_qa_environments); the project_id is in the page context. "
                "Only call this after the user has confirmed they want the test created."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The Agent QA project id (from the page context)."},
                    "agent_id": {"type": "string", "description": "The agent under test — a real id from list_agent_qa_agents."},
                    "environment_id": {"type": "string", "description": "The evaluation environment — a real id from list_agent_qa_environments."},
                    "idempotency_key": {"type": "string", "description": "Optional stable key so a retry doesn't create a duplicate draft."},
                    "origin_proposal_reference": {"type": "string", "description": "Optional provenance note (e.g. a short summary of the proposal it came from)."},
                    "proposal": {
                        "type": "object",
                        "description": "The test specification.",
                        "properties": {
                            "name": {"type": "string", "description": "Human-readable test name."},
                            "mode": {"type": "string", "enum": ["scripted", "simulated", "manual"], "description": "scripted=fixed user turns; simulated=AI persona pursues a goal; manual=human chats interactively."},
                            "persona": {"type": "string", "description": "Required for 'simulated' mode: the user the AI simulator role-plays (situation + goal + tone)."},
                            "goal": {"type": "string", "description": "Required for 'simulated' and 'manual' modes: what the user is trying to achieve."},
                            "max_turns": {"type": "integer", "description": "Optional turn cap for simulated/manual modes."},
                            "turns": {"type": "array", "items": {"type": "string"}, "description": "Required for 'scripted' mode: the ordered user messages to send."},
                            "checks": {
                                "type": "array",
                                "description": "The evals that grade the run.",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "type": {"type": "string", "enum": ["required_tool", "forbidden_tool", "output_contains", "output_not_contains", "judge_goal_completion", "judge_grounding"], "description": "Check type."},
                                        "tool": {"type": "string", "description": "Required for required_tool/forbidden_tool: the tool name."},
                                        "value": {"type": "string", "description": "Required for output_contains/output_not_contains: the substring."},
                                        "criterion": {"type": "string", "description": "Required for judge_* checks: the rubric the LLM judge grades against."},
                                        "critical": {"type": "boolean", "description": "If true this check is a VETO — its failure fails the whole run. Judge checks can NEVER be critical (they are advisory until calibrated)."}
                                    },
                                    "required": ["type"]
                                }
                            }
                        },
                        "required": ["name", "mode"]
                    }
                },
                "required": ["project_id", "agent_id", "environment_id", "proposal"]
            }
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> CallToolResult:
    """Handle tool execution requests."""
    client = get_client()

    api_token = arguments.pop('_api_token', None)
    token_ctx = _request_token.set(api_token)

    try:
        result: dict[str, Any] = {}
        
        # ===== Health =====
        if name == "test_health_check":
            result = await client.health_check()
        
        # ===== Test Projects =====
        elif name == "test_list_projects":
            result = await client.list_test_projects()
        elif name == "test_get_project":
            result = await client.get_test_project(arguments["project_id"])
        elif name == "test_create_project":
            result = await client.create_test_project(arguments)
        elif name == "test_update_project":
            project_id = arguments.pop("project_id")
            result = await client.update_test_project(project_id, arguments)
        elif name == "test_delete_project":
            result = await client.delete_test_project(arguments["project_id"])
        
        # ===== Test Suites =====
        elif name == "test_list_suites":
            result = await client.list_test_suites(arguments.get("project_id"))
        elif name == "test_get_suite":
            result = await client.get_test_suite(arguments["suite_id"])
        elif name == "test_create_suite":
            result = await client.create_test_suite(arguments)
        elif name == "test_update_suite":
            suite_id = arguments.pop("suite_id")
            result = await client.update_test_suite(suite_id, arguments)
        elif name == "test_delete_suite":
            result = await client.delete_test_suite(arguments["suite_id"])
        elif name == "test_export_suite":
            result = await client.export_test_suite(
                arguments["suite_id"],
                arguments.get("framework", "playwright"),
                arguments.get("language", "typescript")
            )
        
        # ===== Test Cases =====
        elif name == "test_list_cases":
            result = await client.list_test_cases(arguments.get("suite_id"))
        elif name == "test_get_case":
            result = await client.get_test_case(arguments["case_id"])
        elif name == "test_create_case":
            result = await client.create_test_case(arguments)
        elif name == "test_update_case":
            case_id = arguments.pop("case_id")
            result = await client.update_test_case(case_id, arguments)
        elif name == "test_delete_case":
            result = await client.delete_test_case(arguments["case_id"])
        
        # ===== Test Runs =====
        elif name == "test_list_runs":
            result = await client.list_test_runs(arguments.get("suite_id"))
        elif name == "test_get_run":
            result = await client.get_test_run(arguments["run_id"])
        elif name == "test_trigger_run":
            result = await client.trigger_test_run(arguments)
        
        # ===== Workspace Test Runs =====
        elif name == "test_start_workspace_run":
            result = await client.start_workspace_run(
                arguments["project_id"],
                file_path=arguments.get("file_path"),
                test_class=arguments.get("test_class"),
                test_method=arguments.get("test_method"),
            )
        elif name == "test_get_workspace_run":
            result = await client.get_workspace_run(arguments["project_id"], arguments["run_id"])
        elif name == "test_cancel_workspace_run":
            result = await client.cancel_workspace_run(arguments["project_id"], arguments["run_id"])

        # ===== Workspace File Access =====
        elif name == "workspace_read_file":
            result = await client.read_workspace_file(arguments["project_id"], arguments["path"])
        elif name == "workspace_write_file":
            result = await client.write_workspace_file(arguments["project_id"], arguments["path"], arguments["content"])

        # ===== Test Scenarios =====
        elif name == "test_list_scenarios":
            result = await client.list_test_scenarios(arguments["project_id"])
        elif name == "test_get_scenario":
            result = await client.get_test_scenario(arguments["scenario_id"])
        elif name == "test_create_scenario":
            result = await client.create_test_scenario(arguments)
        elif name == "test_execute_scenario":
            result = await client.execute_test_scenario(
                arguments["scenario_id"],
                {"environment": arguments.get("environment")} if arguments.get("environment") else None
            )
        elif name == "test_export_scenario":
            result = await client.export_test_scenario(
                arguments["scenario_id"],
                arguments.get("framework", "playwright"),
                arguments.get("language", "typescript")
            )
        
        # ===== AI Generation =====
        elif name == "test_generate_test":
            result = await client.generate_test(arguments)
        elif name == "test_analyze_app":
            result = await client.analyze_app(arguments["url"])
        elif name == "test_ai_chat":
            result = await client.ai_chat(arguments["message"], arguments.get("context"))
        
        # ===== Recording =====
        elif name == "test_start_recording":
            result = await client.start_recording(arguments["project_id"], arguments["url"])
        elif name == "test_stop_recording":
            result = await client.stop_recording(arguments["session_id"])

        # ===== Agent QA (testing AI agents) =====
        elif name == "list_agent_qa_agents":
            result = await client.list_agent_qa_agents(arguments["project_id"])
        elif name == "list_agent_qa_environments":
            result = await client.list_agent_qa_environments(arguments["project_id"])
        elif name == "create_agent_test_draft":
            # arguments already match the endpoint body:
            # {project_id, agent_id, environment_id, proposal, idempotency_key?, origin_proposal_reference?}
            result = await client.create_agent_test_draft(arguments)

        else:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Unknown tool: {name}")],
                isError=True
            )
        
        return CallToolResult(
            content=[TextContent(type="text", text=format_response(result))]
        )
    
    except PlateTestAPIError as e:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=f"API Error ({e.status_code}): {e.title}\n{e.detail}"
            )],
            isError=True
        )

    except Exception as e:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error: {str(e)}")],
            isError=True
        )

    finally:
        _request_token.reset(token_ctx)


async def run_server():
    """Run the MCP server in stdio mode."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


async def run_sse_server(host: str = "0.0.0.0", port: int = 8093):
    """Run the MCP server in SSE mode for Kubernetes deployment."""
    import uvicorn
    
    sse = SseServerTransport("/messages/")
    
    async def handle_sse(request):
        async with sse.connect_sse(
            request.scope, request.receive, request._send
        ) as streams:
            await server.run(
                streams[0], streams[1], server.create_initialization_options()
            )
    
    async def health_check(request):
        return JSONResponse({"status": "healthy", "service": "plate-assure-mcp"})
    
    starlette_app = Starlette(
        debug=settings.debug,
        routes=[
            Route("/health", health_check),
            Route("/sse", handle_sse),
        ],
    )

    async def app(scope, receive, send):
        if scope["type"] == "http" and scope["path"].startswith("/messages"):
            await sse.handle_post_message(scope, receive, send)
        else:
            await starlette_app(scope, receive, send)

    config = uvicorn.Config(app, host=host, port=port, log_level="info")
    server_instance = uvicorn.Server(config)
    await server_instance.serve()


def main():
    """Main entry point."""
    # Check if running in SSE mode (for Kubernetes)
    transport_mode = os.getenv("MCP_TRANSPORT", "stdio")
    
    if transport_mode == "sse":
        host = os.getenv("MCP_HOST", "0.0.0.0")
        port = int(os.getenv("MCP_PORT", "8093"))
        asyncio.run(run_sse_server(host, port))
    else:
        asyncio.run(run_server())


if __name__ == "__main__":
    main()
