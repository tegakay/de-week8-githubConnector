# github_connector/custom_exceptions.py
class GitHubAPIError(Exception):
    """Base exception for GitHub API errors."""
    def __init__(self, message: str):
        super().__init__(message)
    

class ResourceNotFound(GitHubAPIError):
    """Raised when a repository or resource is not found (404)."""
    def __init__(self, response):
        message = f"Resource not found: {response.status_code} - {response.text}"
        super().__init__(message)

# ... add more exceptions as needed