# GitDeploy CMS

> A desktop application (Python/PySide6) that acts as a visual, no-code content editor for web projects hosted on GitHub.

## Overview

GitDeploy CMS reads a `schema.json` file from a repository to understand the project's data structure, then presents a dynamic GUI for editing that data. Changes are committed back to GitHub via the GitHub API.

## Running the App

```bash
python main.py
```

### Requirements

```bash
pip install -r requirements.txt
```

## Project Structure

```
GitDeploy-CMS/
├── main.py                    # Entry point — PySide6 application
├── ui/                        # UI components and layouts
├── core/                      # Core logic and Git integration
├── assets/                    # Icons and other assets
└── Prompt.md                  # Instructions for AI agents to make projects compatible
```

## Building an Executable

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name GitDeploy-CMS main.py
```
