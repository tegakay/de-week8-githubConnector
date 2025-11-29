import os
import logging
import requests
import time
from typing import Dict, Any, Optional
# from .custom_exceptions import GitHubAPIError, ResourceNotFound
from github_connector.custom_exceptions import GitHubAPIError, ResourceNotFound
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)
logging.basicConfig(    level=logging.INFO,   format="%(levelname)s: %(message)s")
logging.getLogger("urllib3.util.retry").setLevel(logging.WARNING)

class GitHubClient:
    """A resilient client for interacting with the GitHub API."""

    def __init__(self) -> None:
        """Initializes the client, loading the API key from environment variables."""
        # TODO: Load API key from env vars and set up base URL
        if not os.getenv("GITHUB_TOKEN"):
            raise ValueError("GITHUB_TOKEN environment variable not set.")
        self.api_key = os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        

    def _get_headers(self) -> Dict[str, str]:
        """Constructs the headers for API requests."""
        # TODO: Construct auth headers
        return {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "Python-GitHub-API-Client",
            "Authorization": f"Bearer {self.api_key}"
        } 
            

        
        

    def _make_request(self, method: str, endpoint: str) -> Dict[str, Any]:
        """Makes an API request with automatic retries for rate limits."""
        logger.info(f"Making {method} request to {endpoint}")
        session = self.requests_retry_session()
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()

        while True:
            response = session.request(method, url, headers=headers)
            response.raise_for_status()
            if (response.status_code == 403 or response.status_code == 429) and 'X-RateLimit-Remaining' in response.headers and response.headers['X-RateLimit-Remaining'] == '0':
                reset_time = int(response.headers.get('X-RateLimit-Reset', time.time() + 60))
                sleep_duration = max(reset_time - int(time.time()), 0) + 2
                logger.warning(f"Rate limit exceeded. Sleeping for {sleep_duration} seconds.")
                time.sleep(sleep_duration)
                continue
            elif response.status_code == 404:
                logger.error(f"Resource not found: {url}")
                raise ResourceNotFound(response)
            elif not response.ok:
                logger.error(f"GitHub API error: {response.status_code} - {response.text}")
                raise GitHubAPIError(f"GitHub API error: {response.status_code} - {response.text}")
            return response.json()

    def get_repo_details(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetches details for a specific repository."""
        endpoint = f"/repos/{owner}/{repo}"
        return self._make_request("GET", endpoint)
    
    def get_latest_release(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetches the latest release information for a specific repository."""
        endpoint = f"/repos/{owner}/{repo}/releases/latest"
        return self._make_request("GET", endpoint)

    def requests_retry_session(retries=3,backoff_factor=1,status_forcelist=(500, 502, 504),session=None,) -> requests.Session:
        session = session or requests.Session()
        retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        )
        
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        return session
    



