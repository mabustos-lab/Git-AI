import os
import sys
from git_ai_commit import get_pr_diff

def test_get_pr_diff():
    repo_path = os.getcwd()
    target_branch = "main"
    print(f"Testing get_pr_diff with repo_path={repo_path} and target_branch={target_branch}")
    try:
        diff = get_pr_diff(repo_path, target_branch)
        print("Diff obtained successfully!")
        print(f"Diff length: {len(diff)} characters")
        if len(diff) > 0:
            print("Diff is not empty.")
            print("First 100 chars of diff:")
            print(diff[:100])
        else:
            print("Diff is empty.")
    except Exception as e:
        print(f"Exception occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_get_pr_diff()
