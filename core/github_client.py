from github import Github, InputGitTreeElement
from github.Repository import Repository
import base64

class GithubClient:
    def __init__(self, token: str, repo_name: str, branch: str = "main"):
        self.github = Github(token)
        self.repo: Repository = self.github.get_repo(repo_name)
        self.branch = branch

    def get_file_content(self, path: str) -> str:
        """Fetch the string content of a file from the repository."""
        try:
            content_file = self.repo.get_contents(path, ref=self.branch)
            if isinstance(content_file, list):
                raise ValueError(f"Path '{path}' is a directory, not a file.")
            
            return base64.b64decode(content_file.content).decode("utf-8-sig")
        except Exception as e:
            raise RuntimeError(f"Error fetching file '{path}': {e}")

    def file_exists(self, path: str) -> bool:
        """Check if a file exists."""
        try:
            self.repo.get_contents(path, ref=self.branch)
            return True
        except:
            return False

    def get_file_sha(self, path: str):
        """Returns the SHA of a file if it exists on GitHub, otherwise None."""
        try:
            content_file = self.repo.get_contents(path, ref=self.branch)
            if isinstance(content_file, list):
                return None  # It's a directory
            return content_file.sha
        except:
            return None

    def create_commit(self, commit_message: str, file_updates: dict, new_images: dict,
                      deleted_paths: set = None) -> str:
        """
        Creates a commit with multiple file changes and returns the new commit SHA.

        :param commit_message: The message for the commit.
        :param file_updates:   Dict mapping file paths to their new string content.
        :param new_images:     Dict mapping image file paths to their binary data.
        :param deleted_paths:  Optional set of repo-relative file paths to delete.
        """
        ref = self.repo.get_git_ref(f"heads/{self.branch}")
        base_commit = self.repo.get_git_commit(ref.object.sha)
        base_tree = base_commit.tree

        tree_elements = []

        # Process text file updates (JSON content)
        for path, content in file_updates.items():
            blob = self.repo.create_git_blob(content, "utf-8")
            element = InputGitTreeElement(path=path, mode="100644", type="blob", sha=blob.sha)
            tree_elements.append(element)

        # Process binary file updates (Images)
        for path, binary_data in new_images.items():
            encoded_data = base64.b64encode(binary_data).decode("utf-8")
            blob = self.repo.create_git_blob(encoded_data, "base64")
            element = InputGitTreeElement(path=path, mode="100644", type="blob", sha=blob.sha)
            tree_elements.append(element)

        # Process file deletions (sha=None removes the blob from the tree)
        for path in (deleted_paths or []):
            element = InputGitTreeElement(path=path, mode="100644", type="blob", sha=None)
            tree_elements.append(element)

        if not tree_elements:
            raise ValueError("No changes to commit.")

        new_tree = self.repo.create_git_tree(tree_elements, base_tree)
        new_commit = self.repo.create_git_commit(commit_message, new_tree, [base_commit])
        ref.edit(new_commit.sha)

        return new_commit.sha

    def get_commits(self, limit: int = 15) -> list:
        """Fetch the recent commit history of the branch."""
        commits = self.repo.get_commits(sha=self.branch)
        result = []
        for c in list(commits)[:limit]:
            result.append({
                "sha": c.sha,
                "message": c.commit.message,
                "date": c.commit.committer.date.strftime("%Y-%m-%d %H:%M:%S")
            })
        return result

    def rollback_to_commit(self, target_commit_sha: str) -> str:
        """
        Creates a new commit with the exact tree of an older commit,
        effectively reverting to that state while preserving history.
        """
        ref = self.repo.get_git_ref(f"heads/{self.branch}")
        current_commit = self.repo.get_git_commit(ref.object.sha)
        
        target_commit = self.repo.get_git_commit(target_commit_sha)
        target_tree = target_commit.tree
        
        message = f"Rollback to commit {target_commit_sha[:7]}"
        
        # Create a new commit with the old tree, but parent is current HEAD
        new_commit = self.repo.create_git_commit(message, target_tree, [current_commit])
        
        # Update branch ref
        ref.edit(new_commit.sha)
        
        return new_commit.sha

    def list_folder_files(self, folder_path: str) -> list[str]:
        """
        Recursively lists all file paths inside a folder in the repository.
        Returns a flat list of repo-relative file paths (forward slashes).
        Returns an empty list if the folder does not exist.
        """
        try:
            contents = self.repo.get_contents(folder_path, ref=self.branch)
        except Exception:
            return []

        paths = []
        # get_contents returns a list for directories
        if not isinstance(contents, list):
            contents = [contents]

        stack = list(contents)
        while stack:
            item = stack.pop()
            if item.type == "dir":
                try:
                    children = self.repo.get_contents(item.path, ref=self.branch)
                    if isinstance(children, list):
                        stack.extend(children)
                    else:
                        stack.append(children)
                except Exception:
                    pass
            else:
                paths.append(item.path)

        return paths

    def delete_folder(self, folder_path: str) -> list[str]:
        """
        Discovers all files inside *folder_path* in the repository and returns
        their paths so the caller can include them in a future commit as deletions.

        This method does NOT create a commit by itself — the paths returned
        should be added to ContentManager.deleted_paths and committed together
        with other pending changes.
        """
        return self.list_folder_files(folder_path)
