# Sample Usage

from github_connector.client import GitHubClient
#instance of the GitHubClient
client = GitHubClient()
# Fetch repository details
#takes in 2 parameters owner and repo name
repo_details = client.get_repo_details("Jane_doe", "ssault")
print(repo_details)
# Fetch latest release information
#takes in 2 parameters owner and repo name
latest_release = client.get_latest_release("yui", "itto")