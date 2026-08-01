# Design Spec: Git AI Commit & PR Generator Enhancements

**Date:** 2026-07-31
**Status:** Draft
**Owner:** Claude

## 1. Overview
The goal is to evolve `git-ai-commit.py` from a simple commit message generator into a multi-purpose Git AI utility. This includes adding support for Pull Request (PR) descriptions, improving the CLI structure with subcommands, and adding clipboard integration.

## 2. CLI Interface
The script will transition to a subcommand-based architecture using `argparse.add_subparsers()`.

### 2.1 Subcommand: `commit`
Generates a professional commit message based on the current staging area.
- **Arguments:**
    - `-r, --repo`: Path to the Git repository (default: current directory).
    - `--ollama`: Use Ollama instead of Gemini.
    - `--copy`: Copy the generated message to the clipboard.
- **Flow:** `git diff --cached` $\rightarrow$ AI Generation $\rightarrow$ Copy (optional) $\rightarrow$ Prompt to apply commit.

### 2.2 Subcommand: `pr`
Generates a detailed Markdown description for a Pull Request.
- **Arguments:**
    - `-r, --repo`: Path to the Git repository (default: current directory).
    - `--target`: The target branch for the PR (e.g., `main`). **Required.**
    - `--ollama`: Use Ollama instead of Gemini.
    - `--copy`: Copy the generated PR description to the clipboard.
- **Flow:** `git diff target...HEAD` $\rightarrow$ AI Generation $\rightarrow$ Copy (optional) $\rightarrow$ Print to terminal.

## 3. Technical Implementation

### 3.1 Data Retrieval
- **Commit Diff:** Continues to use `git diff --cached`.
- **PR Diff:** Implements `get_pr_diff(repo_path, target_branch)` using `git diff {target}...HEAD`. This captures all changes from the point the feature branch diverged from the target branch.

### 3.2 AI Prompts
Two distinct prompts will be used to ensure quality based on the output format:
- **`COMMIT_PROMPT`**: Focused on Conventional Commits format, conciseness (max 50 chars summary), and brief context.
- **`PR_PROMPT`**: Focused on structured Markdown. It will request a Title, High-level Summary, Detailed Change List (bullet points), and Impact/Notes section.

### 3.3 Clipboard Integration
- Library: `pyperclip`
- Logic: A utility function `copy_to_clipboard(text)` will be called if the `--copy` flag is present.

## 4. Error Handling & Constraints
- **Missing Dependencies:** If `pyperclip` or `requests` (for Ollama) are missing, the script should provide a clear installation instruction.
- **Diff Size:** Large diffs will be truncated to avoid context window overflows (consistent with existing implementation).
- **Invalid Target Branch:** If the target branch does not exist or cannot be compared, the script will catch the `CalledProcessError` and notify the user.

## 5. Success Criteria
- `python git-ai-commit.py commit` works as before (with added `--copy`).
- `python git-ai-commit.py pr --target main` generates a valid Markdown PR description.
- Generated text is copied to the clipboard when requested.
- AI output is consistently in Spanish.
