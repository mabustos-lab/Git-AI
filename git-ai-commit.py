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

from google import genai 

PROMPT = (
    "Genera un mensaje de commit de Git conciso y profesional basado en el siguiente 'git diff'. "
    "Usa el formato de Commits Convencionales (ej. 'feat: Añadir botón de inicio de sesión' o 'fix: solucionar una fuga de memoria'), el resumen solo puede ser máximo 50 caracteres. "
    "La segunda linea debe estar en blanco."
    "La tercera linea debe ser un breve contexto sobre por qué es necesario este cambio, sin comillas."
    "Despúes Lista con viñetas de los cambios específicos realizados, agrupar los cambios relacionados entre sí y mencionar cualquier archivo eliminado o renombrado."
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

def generate_with_gemini(diff_text):
    """Genera el texto usando la API de Gemini (Requiere GEMINI_API_KEY)."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: Configura la variable de entorno GEMINI_API_KEY.")
        sys.exit(1)
        
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-2.5-flash-lite', # Actualizado a versión estable/disponible
        contents=f"{PROMPT}\n\nAquí está el diff:\n{diff_text}",
    )
    return response.text.strip()

def generate_with_ollama(diff_text):
    """Genera el texto usando Ollama corriendo localmente."""
    if requests is None:
        print("Error: La librería 'requests' no está instalada. Ejecuta 'pip install requests'.")
        sys.exit(1)

    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "gemma4:31b-cloud", 
        "prompt": f"{PROMPT}\n\nAquí está el diff:\n{diff_text}",
        "stream": False
    }
    try:
        res = requests.post(url, json=payload)
        return res.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        print("Error: Ollama no está respondiendo. Asegúrate de que esté ejecutándose.")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Generador de mensajes de commit con IA.")
    parser.add_argument("--ollama", action="store_true", help="Usar Ollama en lugar de Gemini")
    parser.add_argument("-r", "--repo", type=str, default=".", help="Ruta al repositorio de Git (por defecto: carpeta actual)")
    args = parser.parse_args()

    repo_path = os.path.abspath(args.repo)

    diff = get_git_diff(repo_path)
    if not diff:
        print("No hay cambios en el staging area. Ejecuta 'git add' primero.")
        return

    # Limitar el tamaño del diff para evitar errores de contexto
    if len(diff) > 10000:
        print("El diff es muy grande. Se truncará para la IA.")
        diff = diff[:10000] + "\n... (diff truncado)"

    provider = "Ollama" if args.ollama else "Gemini"
    print(f"Generando mensaje de commit con {provider} para {repo_path}...")
    
    try:
        if args.ollama:
            commit_message = generate_with_ollama(diff)
        else:
            commit_message = generate_with_gemini(diff)
    except Exception as e:
        print(f"❌ Error al generar el mensaje: {e}")
        sys.exit(1)

    print(f"\nMensaje sugerido:")
    print(f"--- \n{commit_message}\n---")
    
    confirm = input("¿Quieres aplicar este commit? (s/n): ").lower().strip()
    if confirm == 's':
        subprocess.run(["git", "commit", "-m", commit_message], cwd=repo_path, encoding="utf-8", errors="replace")
        print("¡Commit realizado con éxito!")
    else:
        print("Commit cancelado.")

if __name__ == "__main__":
    main()