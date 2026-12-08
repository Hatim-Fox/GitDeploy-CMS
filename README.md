# GitDeploy CMS

<div align="center">

![Version](https://img.shields.io/badge/version-1.2.2-6c63ff?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-3776ab?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt6-06d6a0?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows-0078d4?style=for-the-badge&logo=windows)
![License](https://img.shields.io/badge/License-MIT-a78bfa?style=for-the-badge)

**Visual, no-code desktop CMS for editing and deploying GitHub-hosted web projects.**

</div>

---

## Overview

GitDeploy CMS is a Python/PySide6 desktop application that reads a `schema.json` file from a GitHub repository to generate a dynamic visual form for editing project content, with direct commit history, live preview links, and an optional AI content assistant.

---

## Features

- **Schema-Driven Dynamic Forms:** Automatically builds tabs, fields, and list editors from repository `schema.json` definitions.
- **GitHub API Integration:** Reads, updates, and commits changes directly to your repository with commit history inspection.
- **Multi-Provider AI Assistant:** Supports Local AI (LM Studio, Ollama, or silent `AI-API.exe` sidecar), OpenAI/Groq/Compatible APIs, and Google Gemini API.
- **Automatic Sidecar Lifecycle:** Silently launches and terminates `AI-API.exe` when placed next to `GitDeploy-CMS.exe`.
- **Auto-Bump Versioning:** Increments `APP_VERSION` automatically via `scripts/bump_version.py` during `build.bat`.

---

## Requirements

- Python 3.10+
- `PySide6`, `PyGithub`, `requests`, `pydantic`

---

## Project Structure

- `main.py` — Application entry point and lifecycle management
- `core/` — `config.py`, `ai_config.py`, `ai_providers.py`, `local_service.py`, `github_client.py`, `content_manager.py`, `project_manager.py`, `schema_parser.py`
- `ui/` — `main_window.py`, `dynamic_form.py`, `ai_panel.py`, `ai_settings_dialog.py`, `commit_dialog.py`, `history_dialog.py`
- `assets/` — Application icons (`icon.ico`, `icon.png`)

---

## Installation & Usage

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python main.py
   ```
3. Build the standalone executable:
   ```bash
   build.bat
   ```

---

## License

This project is open source and available under the [MIT License](LICENSE).
