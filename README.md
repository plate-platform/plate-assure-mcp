# Plate Assure MCP Server

MCP (Model Context Protocol) server for the Plate Test Automation Service API. This server enables AI assistants to interact with assure features including test projects, suites, cases, runs, and AI-powered test generation.

## Features

- **Test Projects**: Create and manage assure projects
- **Test Suites**: Organize tests into suites
- **Test Cases**: Create, view, and manage individual test cases
- **Test Runs**: Trigger and monitor test executions
- **AI Test Generation**: Generate tests from natural language prompts
- **Export**: Export test suites as Playwright code

## Installation

```bash
cd plate/mcp-servers/plate-assure-mcp
pip install -e .
```

## Configuration

Create a `.env` file with:

```env
PLATE_TEST_API_URL=http://localhost:8085
REQUEST_TIMEOUT=30
```

## Usage with Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "plate-assure": {
      "command": "plate-assure-mcp",
      "env": {
        "PLATE_TEST_API_URL": "http://localhost:8085"
      }
    }
  }
}
```

## Available Tools

### Test Projects
- `test_list_projects` - List all assure projects
- `test_get_project` - Get a specific test project
- `test_create_project` - Create a new test project
- `test_update_project` - Update a test project
- `test_delete_project` - Delete a test project

### Test Suites
- `test_list_suites` - List test suites
- `test_get_suite` - Get a specific test suite
- `test_create_suite` - Create a new test suite
- `test_update_suite` - Update a test suite
- `test_delete_suite` - Delete a test suite
- `test_export_suite` - Export suite as Playwright code

### Test Cases
- `test_list_cases` - List test cases
- `test_get_case` - Get a specific test case
- `test_create_case` - Create a new test case
- `test_update_case` - Update a test case
- `test_delete_case` - Delete a test case

### Test Runs
- `test_list_runs` - List test runs
- `test_get_run` - Get a specific test run
- `test_trigger_run` - Trigger a new test run

### AI Generation
- `test_generate_test` - Generate test from natural language prompt
- `test_analyze_app` - Analyze an application for test suggestions

### Test Scenarios
- `test_list_scenarios` - List test scenarios
- `test_get_scenario` - Get a specific scenario
- `test_create_scenario` - Create a new scenario
- `test_execute_scenario` - Execute a test scenario
- `test_export_scenario` - Export scenario as code

## Development

```bash
# Install in development mode
pip install -e ".[dev]"

# Run the server
plate-assure-mcp
```

## License

MIT
