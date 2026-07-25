import json
import os
from typing import Any, Dict, List, Optional
from core.github_client import GithubClient
from core.schema_parser import ProjectSchema

class ContentManager:
    def __init__(self, github_client: GithubClient):
        self.github = github_client
        self.schema: Optional[ProjectSchema] = None
        
        # Cache of JSON files fetched from GitHub (path -> dict/list)
        self.content_cache: Dict[str, Any] = {}
        
        # Tracking changes before committing
        # modified_files: Dict[path, json_string]
        self.modified_files: Dict[str, str] = {}
        # new_images: Dict[path, binary_data]
        self.new_images: Dict[str, bytes] = {}
        # deleted_paths: Set of repo-relative file paths to delete in the next commit
        self.deleted_paths: set = set()

    def fetch_schema(self, schema_path: str = ".gitcms/schema.json") -> ProjectSchema:
        """Fetches and parses the schema from the repository."""
        from core.schema_parser import SchemaParser
        try:
            schema_json = self.github.get_file_content(schema_path)
            self.schema = SchemaParser.parse_schema(schema_json)
        except Exception as e:
            print(f"Warning: Could not fetch schema from {schema_path}: {e}. Falling back to default.")
            self.schema = SchemaParser.default_schema()
        return self.schema

    def get_collection_content(self, file_path: str) -> Any:
        """Fetches the JSON content for a specific collection file."""
        if file_path in self.modified_files:
            return json.loads(self.modified_files[file_path])
            
        if file_path in self.content_cache:
            return self.content_cache[file_path]
            
        try:
            content_str = self.github.get_file_content(file_path)
            content = json.loads(content_str)
            self.content_cache[file_path] = content
            return content
        except Exception as e:
            print(f"Could not fetch {file_path}, assuming it's new/empty: {e}")
            # Determine if it should be an array or dict based on schema
            if self.schema:
                for coll in self.schema.collections:
                    if coll.file == file_path:
                        return [] if coll.type == "array" else {}
            return {}

    def update_collection_content(self, file_path: str, new_content: Any):
        """Updates the local cache and marks the file as modified."""
        self.content_cache[file_path] = new_content
        self.modified_files[file_path] = json.dumps(new_content, indent=2)

    def add_image(self, target_path: str, local_image_path: str):
        """Prepares an image file to be uploaded in the next commit."""
        with open(local_image_path, "rb") as f:
            self.new_images[target_path] = f.read()

    def stage_folder_deletion(self, folder_path: str):
        """
        Discovers all files inside *folder_path* on GitHub and stages them
        for deletion in the next commit. Safe to call even if the folder
        does not exist (no-op in that case).
        """
        paths = self.github.delete_folder(folder_path)
        self.deleted_paths.update(paths)

    def commit_changes(self, commit_message: str) -> str:
        """Commits all pending modifications, images and deletions to GitHub."""
        if not self.modified_files and not self.new_images and not self.deleted_paths:
            raise ValueError("No changes to commit.")

        commit_sha = self.github.create_commit(
            commit_message,
            self.modified_files,
            self.new_images,
            self.deleted_paths,
        )

        # Clear all pending changes after a successful commit
        self.modified_files.clear()
        self.new_images.clear()
        self.deleted_paths.clear()

        return commit_sha

    def has_pending_changes(self) -> bool:
        return bool(self.modified_files or self.new_images)
