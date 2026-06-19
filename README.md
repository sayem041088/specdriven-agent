# Spec-Driven / TDD Agent Development Lab

This repository contains the setup, implementation, and security testing suite for a secure AI Shopping Assistant agent project. The project is designed with a Spec-Driven / Test-Driven Development (TDD) approach, demonstrating secure coding paved roads, automated pre-commit gating, and threat modeling.

## Project Structure

- **`shopping-assistant/`**: The core ADK 2.0 agent project.
  - **`app/`**: Contain the agent definitions (`app/agent.py`) and runtime application wrappers.
  - **`tests/`**: Unit and security test suite (`tests/test_agent.py` and `tests/unit/test_agent.py`).
  - **`.agents/`**: Customization folder for local context and security hooks:
    - `CONTEXT.md`: Defines local paved roads, secure coding standards, and the TDD Planning Gate.
    - `hooks.json` & `scripts/validate_tool_call.py`: Pre-tool interception scripts to block destructive commands (e.g. `rm -rf /`).
    - `skills/`: Custom agent skills (e.g., `stride-threat-model`).
  - **`.semgrep/`**: Custom Semgrep rules (`rules.yaml`) to detect hardcoded Google API keys.
  - **`threat_model.md`**: Systematic STRIDE threat model assessment for the shopping assistant agent.

---

## Secure Coding & Guardrails (Paved Roads)

Our development is guided by three core paved roads (defined in `.agents/CONTEXT.md`):

1. **Tool Input Validation**: Every agent tool must validate parameters (e.g., ensuring point values are positive integers, and checking registered user IDs).
2. **No Shell Execution**: Explicitly block shell command executions. A pre-tool interception script (`validate_tool_call.py`) scans `run_command` inputs and blocks destructive CLI strings (e.g. `rm -rf /`).
3. **Pre-Commit Gating**: Git commits are gated by automated hooks (Ruff format, end-of-file fixer, trailing-whitespace, and Semgrep security scans). The custom Semgrep scan blocks commits if any hardcoded API keys are found.

---

## Getting Started

### Prerequisites
- Python 3.11+
- `uv` (Fast Python Package Manager)
- `agents-cli` toolchain

### Installation & Test Execution

1. Clone and navigate to the directory:
   ```bash
   cd shopping-assistant
   ```

2. Install dependencies:
   ```bash
   agents-cli install
   ```

3. Run the automated unit and security tests:
   ```bash
   uv run pytest tests/
   ```

4. Run formatting/lint checks:
   ```bash
   agents-cli lint
   ```
