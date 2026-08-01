# Git AI Commit & PR Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform `git-ai-commit.py` into a subcommand-based tool that generates both commit messages and PR descriptions with clipboard support.

**Architecture:** Use `argparse` subparsers to separate `commit` and `pr` logic. Implement a dedicated `PR_PROMPT` and a `get_pr_diff` helper. Use `pyperclip` for clipboard operations.

**Tech Stack:** Python 3, `argparse`, `subprocess`, `pyperclip`, `requests`, `google-genai`.

## Global Constraints
- Output must be in Spanish.
- PR descriptions must be in Markdown.
- Clipboard support via `pyperclip`.
- Diff truncation at 10,000 characters.
- Target branch is required for `pr` subcommand.

---

### Task 1: Dependency Setup and Clipboard Utility

**Files:**
- Modify: `git-ai-commit.py`

**Interfaces:**
- Produces: `copy_to_clipboard(text: str) -> None`

- [ ] **Step 1: Add `pyperclip` import and basic error handling**

```python
try:
    import pyperclip
except ImportError:
    pyperclip = None
```

- [ ] **Step 2: Implement `copy_to_clipboard` function**

```python
def copy_to_clipboard(text):
    if pyperclip is None:
        print("Error: La librería 'pyperclip' no está instalada. Ejecuta 'pip install pyperclip' para usar la opción --copy.")
        return
    pyperclip.copy(text)
    print("✅ Contenido copiado al portapapeles.")
```

- [ ] **Step 3: Commit**

```bash
git add git-ai-commit.py
git commit -m "feat: add clipboard utility via pyperclip"
```

### Task 2: PR Logic and Diff Retrieval

**Files:**
- Modify: `git-ai-commit.py`

**Interfaces:**
- Consumes: `repo_path` (str), `target_branch` (str)
- Produces: `get_pr_diff(repo_path, target_branch) -> str`
- Produces: `PR_PROMPT` (constant str)

- [ ] **Step 1: Define `PR_PROMPT`**

Create a constant `PR_PROMPT` that requests a Title, Summary, Detailed Change List, and Impact section in Markdown, in Spanish.

- [ ] **Step 2: Implement `get_pr_diff` function**

```python
def get_pr_diff(repo_path, target_branch):
    try:
        # git diff target...HEAD gets changes since diverged from target
        diff = subprocess.check_output(["git", "diff", f"{target_branch}...HEAD"], text=True, cwd=repo_path, encoding="utf-8", errors="replace")
        return diff.strip()
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error: No se pudo obtener el diff contra la rama '{target_branch}': {e}")
        sys.exit(1)
```

- [ ] **Step 3: Commit**

```bash
git add git-ai-commit.py
git commit -m "feat: add PR diff retrieval and PR prompt"
```

### Task 3: CLI Refactor - Subcommands Implementation

**Files:**
- Modify: `git-ai-commit.py`

**Interfaces:**
- Consumes: `argparse`
- Produces: New CLI structure with `commit` and `pr` subcommands.

- [ ] **Step 1: Implement `main()` with subparsers**

Remove existing `parser.add_argument` calls and replace with:
```python
parser = argparse.ArgumentParser(description="Git AI Utility for Commits and PRs")
subparsers = parser.add_subparsers(dest="command", help="Available commands")

# Commit subcommand
commit_parser = subparsers.add_parser("commit", help="Generate a commit message")
commit_parser.add_argument("-r", "--repo", type=str, default=".", help="Repo path")
commit_parser.add_argument("--ollama", action="store_true", help="Use Ollama")
commit_parser.add_argument("--copy", action="store_true", help="Copy to clipboard")

# PR subcommand
pr_parser = subparsers.add_parser("pr", help="Generate a PR description")
pr_parser.add_argument("-r", "--repo", type=str, default=".", help="Repo path")
pr_parser.add_argument("--target", type=str, required=True, help="Target branch (e.g. main)")
pr_parser.add_argument("--ollama", action="store_true", help="Use Ollama")
pr_parser.add_argument("--copy", action="store_true", help="Copy to clipboard")
```

- [ ] **Step 2: Route commands to specialized handlers**

Create `handle_commit(args)` and `handle_pr(args)` functions and call them from `main()` based on `args.command`.

- [ ] **Step 3: Commit**

```bash
git add git-ai-commit.py
git commit -m "refactor: transition to subcommand architecture (commit/pr)"
```

### Task 4: Implement `commit` Command Logic

**Files:**
- Modify: `git-ai-commit.py`

**Interfaces:**
- Consumes: `handle_commit(args)`
- Produces: Restored commit functionality with `--copy` support.

- [ ] **Step 1: Implement `handle_commit` logic**

Move the previous `main` logic into `handle_commit`. 
- Use `COMMIT_PROMPT` (current `PROMPT`).
- Call `get_git_diff`.
- If `args.copy` is true, call `copy_to_clipboard(commit_message)`.

- [ ] **Step 2: Verify commit flow works as before**

Run: `python git-ai-commit.py commit -r <path> --ollama`
Expected: Same behavior as original script.

- [ ] **Step 3: Commit**

```bash
git add git-ai-commit.py
git commit -m "feat: implement commit subcommand with clipboard support"
```

### Task 5: Implement `pr` Command Logic

**Files:**
- Modify: `git-ai-commit.py`

**Interfaces:**
- Consumes: `handle_pr(args)`
- Produces: PR generation flow.

- [ ] **Step 1: Implement `handle_pr` logic**

- Call `get_pr_diff(args.repo, args.target)`.
- Use `PR_PROMPT` for AI generation.
- Truncate diff if $> 10,000$ chars.
- If `args.copy` is true, call `copy_to_clipboard(pr_description)`.
- Print the result to terminal in Markdown.

- [ ] **Step 2: Verify PR flow**

Run: `python git-ai-commit.py pr --target main -r <path> --ollama --copy`
Expected: Markdown PR description generated, printed, and copied.

- [ ] **Step 3: Commit**

```bash
git add git-ai-commit.py
git commit -m "feat: implement pr subcommand with markdown and clipboard support"
```
