import json
import uuid
from typing import List, Optional
from pydantic import BaseModel, Field

from core.config import PROJECTS_FILE

class Project(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    repo: str  # Format: "owner/repo"
    branch: str = "main"
    github_token: str
    vercel_deploy_hook: Optional[str] = None
    preview_url: Optional[str] = None

class ProjectManager:
    def __init__(self):
        self.projects: List[Project] = []
        self.load_projects()

    def load_projects(self):
        if not PROJECTS_FILE.exists():
            self.projects = []
            return
        
        try:
            with open(PROJECTS_FILE, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
                self.projects = [Project(**p) for p in data]
        except Exception as e:
            print(f"Error loading projects: {e}")
            self.projects = []

    def save_projects(self):
        try:
            with open(PROJECTS_FILE, "w", encoding="utf-8") as f:
                data = [p.model_dump() for p in self.projects]
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving projects: {e}")

    def add_project(self, project: Project):
        self.projects.append(project)
        self.save_projects()

    def update_project(self, project: Project):
        for i, p in enumerate(self.projects):
            if p.id == project.id:
                self.projects[i] = project
                self.save_projects()
                return
        raise ValueError(f"Project with id {project.id} not found.")

    def delete_project(self, project_id: str):
        self.projects = [p for p in self.projects if p.id != project_id]
        self.save_projects()

    def get_project(self, project_id: str) -> Optional[Project]:
        for p in self.projects:
            if p.id == project_id:
                return p
        return None
