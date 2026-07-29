"""HTTP client for Plate Assure API."""

import httpx
import asyncio
from contextvars import ContextVar
from datetime import datetime, timedelta
from typing import Any, Optional
from .config import settings

# Per-request user token — set by call_tool before each tool execution.
_request_token: ContextVar[Optional[str]] = ContextVar('_request_token', default=None)


class PlateTestAPIError(Exception):
    """Exception raised when Plate Test Automation API returns an error."""
    
    def __init__(self, status_code: int, detail: str, title: str = "API Error"):
        self.status_code = status_code
        self.detail = detail
        self.title = title
        super().__init__(f"{title}: {detail}")


class PlateTestClient:
    """Client for interacting with the Plate Assure API."""
    
    def __init__(self, base_url: str = "http://localhost:8085", timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=float(timeout),
            headers={"Content-Type": "application/json"}
        )
    
    async def _request(
        self,
        method: str,
        path: str,
        json: Optional[dict] = None,
        params: Optional[dict] = None
    ) -> dict[str, Any]:
        """Make an HTTP request to the Plate Test Automation API."""
        # Per-request user token overrides any base auth header
        extra_headers = {}
        token = _request_token.get()
        if token:
            extra_headers["Authorization"] = token if token.startswith("Bearer ") else f"Bearer {token}"

        response = await self._client.request(
            method=method,
            url=path,
            json=json,
            params=params,
            headers=extra_headers
        )
        
        if response.status_code >= 400:
            try:
                error_data = response.json()
                raise PlateTestAPIError(
                    status_code=response.status_code,
                    detail=error_data.get("detail", response.text),
                    title=error_data.get("title", "API Error")
                )
            except (ValueError, KeyError):
                raise PlateTestAPIError(
                    status_code=response.status_code,
                    detail=response.text
                )
        
        return response.json()
    
    async def close(self):
        """Close the HTTP client."""
        await self._client.aclose()
    
    # ===== Health =====
    async def health_check(self) -> dict[str, Any]:
        """Check if the test automation service is healthy."""
        return await self._request("GET", "/health")
    
    # ===== Test Projects =====
    async def list_test_projects(self) -> dict[str, Any]:
        """Get all test projects."""
        return await self._request("GET", "/api/v1/test-projects")
    
    async def get_test_project(self, project_id: str) -> dict[str, Any]:
        """Get a specific test project."""
        return await self._request("GET", f"/api/v1/test-projects/{project_id}")
    
    async def create_test_project(self, project_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new test project."""
        return await self._request("POST", "/api/v1/test-projects", json=project_data)
    
    async def update_test_project(self, project_id: str, update_data: dict[str, Any]) -> dict[str, Any]:
        """Update a test project."""
        return await self._request("PUT", f"/api/v1/test-projects/{project_id}", json=update_data)
    
    async def delete_test_project(self, project_id: str) -> dict[str, Any]:
        """Delete a test project."""
        return await self._request("DELETE", f"/api/v1/test-projects/{project_id}")
    
    # ===== Test Suites =====
    async def list_test_suites(self, project_id: Optional[str] = None) -> dict[str, Any]:
        """Get all test suites, optionally filtered by project."""
        params = {"project_id": project_id} if project_id else None
        return await self._request("GET", "/api/v1/test-suites", params=params)
    
    async def get_test_suite(self, suite_id: str) -> dict[str, Any]:
        """Get a specific test suite."""
        return await self._request("GET", f"/api/v1/test-suites/{suite_id}")
    
    async def create_test_suite(self, suite_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new test suite."""
        return await self._request("POST", "/api/v1/test-suites", json=suite_data)
    
    async def update_test_suite(self, suite_id: str, update_data: dict[str, Any]) -> dict[str, Any]:
        """Update a test suite."""
        return await self._request("PUT", f"/api/v1/test-suites/{suite_id}", json=update_data)
    
    async def delete_test_suite(self, suite_id: str) -> dict[str, Any]:
        """Delete a test suite."""
        return await self._request("DELETE", f"/api/v1/test-suites/{suite_id}")
    
    async def export_test_suite(self, suite_id: str, framework: str = "playwright", language: str = "typescript") -> dict[str, Any]:
        """Export a test suite as code."""
        return await self._request("GET", f"/api/v1/test-suites/{suite_id}/export", params={"framework": framework, "language": language})
    
    # ===== Test Cases =====
    async def list_test_cases(self, suite_id: Optional[str] = None) -> dict[str, Any]:
        """Get all test cases, optionally filtered by suite."""
        params = {"suite_id": suite_id} if suite_id else None
        return await self._request("GET", "/api/v1/test-cases", params=params)
    
    async def get_test_case(self, case_id: str) -> dict[str, Any]:
        """Get a specific test case."""
        return await self._request("GET", f"/api/v1/test-cases/{case_id}")
    
    async def create_test_case(self, case_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new test case."""
        return await self._request("POST", "/api/v1/test-cases", json=case_data)
    
    async def update_test_case(self, case_id: str, update_data: dict[str, Any]) -> dict[str, Any]:
        """Update a test case."""
        return await self._request("PUT", f"/api/v1/test-cases/{case_id}", json=update_data)
    
    async def delete_test_case(self, case_id: str) -> dict[str, Any]:
        """Delete a test case."""
        return await self._request("DELETE", f"/api/v1/test-cases/{case_id}")

    # ===== Agent QA (testing AI agents) =====
    async def list_agent_qa_agents(self, project_id: str) -> dict[str, Any]:
        """List AI agents registered under test for a project (id + name + tools)."""
        return await self._request("GET", "/api/v1/agent-qa/agents", params={"project_id": project_id})

    async def list_agent_qa_environments(self, project_id: str) -> dict[str, Any]:
        """List evaluation environments for a project (id + name + type)."""
        return await self._request("GET", "/api/v1/agent-qa/environments", params={"project_id": project_id})

    async def create_agent_test_draft(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a status=draft agent test case from a user-confirmed proposal.

        The server is the security boundary: it forces status=draft + assistant
        provenance, re-validates the proposal, and enforces that the agent and
        environment belong to the project. Never trusts a client-supplied status.
        """
        return await self._request("POST", "/api/v1/agent-qa/tests/draft", json=data)

    # ===== Test Runs =====
    async def list_test_runs(self, suite_id: Optional[str] = None) -> dict[str, Any]:
        """Get all test runs, optionally filtered by suite."""
        params = {"suite_id": suite_id} if suite_id else None
        return await self._request("GET", "/api/v1/test-runs", params=params)
    
    async def get_test_run(self, run_id: str) -> dict[str, Any]:
        """Get a specific test run."""
        return await self._request("GET", f"/api/v1/test-runs/{run_id}")
    
    async def trigger_test_run(self, run_data: dict[str, Any]) -> dict[str, Any]:
        """Trigger a new test run."""
        return await self._request("POST", "/api/v1/test-runs", json=run_data)
    
    # ===== Test Scenarios =====
    async def list_test_scenarios(self, project_id: str) -> dict[str, Any]:
        """Get all test scenarios for a project."""
        return await self._request("GET", "/api/v1/test-scenarios", params={"project_id": project_id})
    
    async def get_test_scenario(self, scenario_id: str) -> dict[str, Any]:
        """Get a specific test scenario."""
        return await self._request("GET", f"/api/v1/test-scenarios/{scenario_id}")
    
    async def create_test_scenario(self, scenario_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new test scenario."""
        return await self._request("POST", "/api/v1/test-scenarios", json=scenario_data)
    
    async def update_test_scenario(self, scenario_id: str, update_data: dict[str, Any]) -> dict[str, Any]:
        """Update a test scenario."""
        return await self._request("PUT", f"/api/v1/test-scenarios/{scenario_id}", json=update_data)
    
    async def delete_test_scenario(self, scenario_id: str) -> dict[str, Any]:
        """Delete a test scenario."""
        return await self._request("DELETE", f"/api/v1/test-scenarios/{scenario_id}")
    
    async def execute_test_scenario(self, scenario_id: str, execute_data: Optional[dict] = None) -> dict[str, Any]:
        """Execute a test scenario."""
        return await self._request("POST", f"/api/v1/test-scenarios/{scenario_id}/execute", json=execute_data or {})
    
    async def export_test_scenario(self, scenario_id: str, framework: str = "playwright", language: str = "typescript") -> dict[str, Any]:
        """Export a test scenario as code."""
        return await self._request("GET", f"/api/v1/test-scenarios/{scenario_id}/export", params={"framework": framework, "language": language})
    
    # ===== AI Generation =====
    async def generate_test(self, prompt_data: dict[str, Any]) -> dict[str, Any]:
        """Generate a test from a natural language prompt."""
        return await self._request("POST", "/api/v1/generate-test", json=prompt_data)
    
    async def analyze_app(self, url: str) -> dict[str, Any]:
        """Analyze an application for test suggestions."""
        return await self._request("POST", "/api/v1/analyze-app", json={"url": url})
    
    async def ai_chat(self, message: str, context: Optional[str] = None) -> dict[str, Any]:
        """Chat with AI for test automation assistance."""
        return await self._request("POST", "/api/v1/ai-chat", json={"message": message, "context": context})
    
    # ===== Recording =====
    async def start_recording(self, project_id: str, url: str) -> dict[str, Any]:
        """Start a browser recording session."""
        return await self._request("POST", "/api/v1/recordings/start", json={"project_id": project_id, "url": url})
    
    async def stop_recording(self, session_id: str) -> dict[str, Any]:
        """Stop a recording session and get the recorded steps."""
        return await self._request("POST", f"/api/v1/recordings/{session_id}/stop")
    
    # ===== Workspace Test Runs =====
    async def start_workspace_run(
        self,
        project_id: str,
        file_path: Optional[str] = None,
        test_class: Optional[str] = None,
        test_method: Optional[str] = None,
    ) -> dict[str, Any]:
        """Start an asynchronous workspace test run (mvn/gradle/pytest)."""
        body: dict[str, Any] = {}
        if file_path:
            body["file_path"] = file_path
        if test_class:
            body["test_class"] = test_class
        if test_method:
            body["test_method"] = test_method
        return await self._request(
            "POST",
            f"/api/v1/projects/{project_id}/workspace/run-test",
            json=body,
        )

    async def get_workspace_run(self, project_id: str, run_id: str) -> dict[str, Any]:
        """Poll the status of a workspace test run."""
        return await self._request(
            "GET",
            f"/api/v1/projects/{project_id}/workspace/run-test/{run_id}",
        )

    async def cancel_workspace_run(self, project_id: str, run_id: str) -> dict[str, Any]:
        """Cancel an in-progress workspace test run."""
        return await self._request(
            "DELETE",
            f"/api/v1/projects/{project_id}/workspace/run-test/{run_id}",
        )

    async def read_workspace_file(self, project_id: str, path: str) -> dict[str, Any]:
        """Read a file from the project workspace."""
        return await self._request(
            "POST",
            f"/api/v1/projects/{project_id}/workspace/file/read",
            json={"path": path},
        )

    async def write_workspace_file(self, project_id: str, path: str, content: str) -> dict[str, Any]:
        """Write content to a file in the project workspace."""
        return await self._request(
            "POST",
            f"/api/v1/projects/{project_id}/workspace/file/write",
            json={"path": path, "content": content},
        )

    # ===== Browser Sessions =====
    async def start_browser_session(self, url: Optional[str] = None) -> dict[str, Any]:
        """Start a browser session."""
        return await self._request("POST", "/api/v1/browser/start", json={"url": url} if url else {})
    
    async def stop_browser_session(self, session_id: str) -> dict[str, Any]:
        """Stop a browser session."""
        return await self._request("POST", "/api/v1/browser/stop", json={"session_id": session_id})
