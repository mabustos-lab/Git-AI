#.\env\Scripts\Activate.ps1
import os
import subprocess
import sys
import argparse
try:
    import requests
except ImportError:
    requests = None

try:
    import pyperclip
except ImportError:
    pyperclip = None

try:
    from google import genai
except ImportError:
    genai = None


COMMIT_PROMPT = (
    "Genera un mensaje de commit de Git conciso y profesional basado en el siguiente 'git diff'. "
    "Usa el formato de Commits Convencionales (ej. 'feat: Añadir botón de inicio de sesión' o 'fix: solucionar una fuga de memoria'), el resumen solo puede ser máximo 50 caracteres. "
    "La segunda linea debe estar en blanco. "
    "La tercera linea debe ser un breve contexto sobre por qué es necesario este cambio, sin comillas. "
    "Después, una lista con viñetas de los cambios específicos realizados, agrupar los cambios relacionados entre sí y mencionar cualquier archivo eliminado o renombrado. "
    "Devuelve ÚNICAMENTE el texto del commit, formato markdown y en español."
)

PR_PROMPT = (
    "Genera una descripción de Pull Request profesional y detallada basada en el siguiente 'git diff'. "
    "La respuesta debe estar en formato Markdown y en español, incluyendo las siguientes secciones:\n"
    "1. **Título**: Un título conciso y descriptivo para el PR.\n"
    "2. **Resumen**: Una descripción general de los cambios y el objetivo principal.\n"
    "3. **Lista Detallada de Cambios**: Una lista con viñetas de los cambios técnicos específicos realizados.\n"
    "4. **Impacto**: Una sección que explique cómo afectan estos cambios al sistema, posibles efectos secundarios o riesgos.\n"
    "Devuelve ÚNICAMENTE el contenido del PR en Markdown."
)

def copy_to_clipboard(text):
    if pyperclip is None:
        print("Error: La librería 'pyperclip' no está instalada. Ejecuta 'pip install pyperclip' para usar la opción --copy.")
        return
    pyperclip.copy(text)
    print("✅ Contenido copiado al portapapeles.")

def get_git_diff(repo_path):
    """Obtiene los cambios que están en el 'staging area' (después de hacer git add)."""
    try:
        # Solo lee lo que ya se agregó con 'git add'
        diff = subprocess.check_output(["git", "diff", "--cached"], text=True, cwd=repo_path, encoding="utf-8", errors="replace")
        return diff.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"Error: No se pudo ejecutar git diff en '{repo_path}'. ¿Es un repositorio de Git?")
        sys.exit(1)

def get_pr_diff(repo_path, target_branch):
    try:
        # git diff target...HEAD gets changes since diverged from target
        diff = subprocess.check_output(["git", "diff", f"{target_branch}...HEAD"], text=True, cwd=repo_path, encoding="utf-8", errors="replace")
        return diff.strip()
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error: No se pudo obtener el diff contra la rama '{target_branch}': {e}")
        sys.exit(1)

def truncate_diff(diff_text, limit=10000):
    """Limita el tamaño del diff para evitar errores de contexto."""
    if len(diff_text) > limit:
        print(f"El diff es muy grande. Se truncará a {limit} caracteres.")
        return diff_text[:limit] + "\n... (diff truncado)"
    return diff_text

def generate_with_gemini(diff_text, prompt):
    """Genera el texto usando la API de Gemini (Requiere GEMINI_API_KEY)."""
    if genai is None:
        print("Error: La librería 'google-genai' no está instalada. Ejecuta 'pip install google-genai'.")
        sys.exit(1)
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: Configura la variable de entorno GEMINI_API_KEY.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-2.5-flash-lite', # Actualizado a versión estable/disponible
        contents=f"{prompt}\n\nAquí está el diff:\n{diff_text}",
    )
    return response.text.strip()


def generate_with_ollama(diff_text, prompt):
    """Genera el texto usando Ollama corriendo localmente."""
    if requests is None:
        print("Error: La librería 'requests' no está instalada. Ejecuta 'pip install requests'.")
        sys.exit(1)

    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "gemma4:31b-cloud",
        "prompt": f"{prompt}\n\nAquí está el diff:\n{diff_text}",
        "stream": False
    }
    try:
        res = requests.post(url, json=payload)
        return res.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        print("Error: Ollama no está respondiendo. Asegúrate de que esté ejecutándose.")
        sys.exit(1)

def generate_text(diff_text, prompt, use_ollama=False):
    """Orquestador para la generación de texto según el proveedor."""
    if use_ollama:
        return generate_with_ollama(diff_text, prompt)
    else:
        return generate_with_gemini(diff_text, prompt)


def handle_commit(args):
    repo_path = os.path.abspath(args.repo)
    diff = get_git_diff(repo_path)
    if not diff:
        print("No hay cambios en el staging area. Ejecuta 'git add' primero.")
        return

    diff = truncate_diff(diff)
    provider = "Ollama" if args.ollama else "Gemini"
    print(f"Generando mensaje de commit con {provider} para {repo_path}...")

    try:
        commit_message = generate_text(diff, COMMIT_PROMPT, args.ollama)
    except Exception as e:
        print(f"Error al generar el mensaje: {e}")
        sys.exit(1)


    print(f"\nMensaje sugerido:")
    print(f"--- \n{commit_message}\n---")

    if args.copy:
        copy_to_clipboard(commit_message)

    confirm = input("¿Quieres aplicar este commit? (s/n): ").lower().strip()
    if confirm == 's':
        subprocess.run(["git", "commit", "-m", commit_message], cwd=repo_path, encoding="utf-8", errors="replace")
        print("¡Commit realizado con éxito!")
    else:
        print("Commit cancelado.")

def handle_pr(args):
    repo_path = os.path.abspath(args.repo)
    diff = get_pr_diff(repo_path, args.target)
    if not diff:
        print("No hay cambios detectados contra la rama de destino.")
        return

    diff = truncate_diff(diff)
    provider = "Ollama" if args.ollama else "Gemini"
    print(f"Generando descripción de PR con {provider} para {repo_path} contra {args.target}...")

    try:
        pr_description = generate_text(diff, PR_PROMPT, args.ollama)
    except Exception as e:
        print(f"Error al generar la descripción: {e}")
        sys.exit(1)


    print(f"\nDescripción de PR sugerida:")
    print(f"--- \n{pr_description}\n---")

    if args.copy:
        copy_to_clipboard(pr_description)

def main():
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

    args = parser.parse_args()

    if args.command == "commit":
        handle_commit(args)
    elif args.command == "pr":
        handle_pr(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
