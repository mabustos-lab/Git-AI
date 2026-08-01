@echo off

:: 1. Intentar capturar el primer parámetro
set "REPO_PATH=%~1"

:: 2. Si no hay parámetro, pedir el input de texto al usuario
if "%REPO_PATH%"=="" (
    echo [INFO] No se detecto ninguna ruta como parametro.
    set /p "REPO_PATH=Por favor, ingresa la ruta del repositorio: "
)

:: 3. Validar que el usuario no haya dejado el input vacío
if "%REPO_PATH%"=="" (
    echo [ERROR] No ingresaste ninguna ruta. Proceso cancelado.
    pause
    exit /b
)

:: 4. Activar el entorno virtual
call C:\Developer\Repos\Python\Git-AI\env\Scripts\activate.bat

:: 5. Ejecutar el script con la ruta final
python C:\Developer\Repos\Python\Git-AI\git-ai-commit.py -r "%REPO_PATH%"

:: 6. Desactivar el entorno
call C:\Developer\Repos\Python\Git-AI\env\Scripts\deactivate.bat
pause
