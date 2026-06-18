"""
build_exe.py — Genera el ejecutable de PDF Organizer con PyInstaller

USO:
    python build_exe.py

REQUISITOS:
    pip install pyinstaller customtkinter pypdf Pillow

RESULTADO:
    dist/PDFOrganizer/PDFOrganizer.exe   (Windows)
    dist/PDFOrganizer/PDFOrganizer       (Linux/Mac)
"""

import subprocess
import sys
import os
import shutil
from pathlib import Path

# ─── Configuración del build ─────────────────────────────────────────────────
APP_NAME    = "PDFOrganizer"
MAIN_SCRIPT = "pdf_organizer.py"
ICON_FILE   = None          # "icono.ico" si tienes uno (solo Windows)
ONE_FILE    = False         # True → un solo .exe (más lento al iniciar)
                            # False → carpeta dist/ (más rápido)
WINDOW_MODE = True          # True → sin consola negra al ejecutar

# ─── Dependencias que PyInstaller puede no detectar automáticamente ──────────
HIDDEN_IMPORTS = [
    "customtkinter",
    "pypdf",
    "PIL",
    "PIL.Image",
    "tkinter",
    "tkinter.filedialog",
    "tkinter.messagebox",
]

# ─── Datos adicionales (carpetas de customtkinter) ───────────────────────────
def get_ctk_data():
    """Localiza la carpeta de assets de customtkinter para incluirla."""
    try:
        import customtkinter
        ctk_path = Path(customtkinter.__file__).parent
        sep = ";" if sys.platform == "win32" else ":"
        return [f"{ctk_path}{sep}customtkinter"]
    except ImportError:
        return []

def build():
    print("=" * 60)
    print(f"  Construyendo: {APP_NAME}")
    print(f"  Script:       {MAIN_SCRIPT}")
    print(f"  Plataforma:   {sys.platform}")
    print("=" * 60)

    # Verificar que el script existe
    if not Path(MAIN_SCRIPT).exists():
        print(f"❌ No se encontró {MAIN_SCRIPT}")
        sys.exit(1)

    # Instalar PyInstaller si no está
    try:
        import PyInstaller
        print(f"✅ PyInstaller {PyInstaller.__version__} disponible")
    except ImportError:
        print("⚙️  Instalando PyInstaller…")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

    # Armar comando
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", APP_NAME,
        "--noconfirm",                     # sobreescribir sin preguntar
        "--clean",                         # limpiar cache previo
    ]

    if WINDOW_MODE:
        cmd.append("--windowed")           # sin consola negra

    if ONE_FILE:
        cmd.append("--onefile")
    else:
        cmd.append("--onedir")

    # Icono (solo Windows, necesita archivo .ico)
    if ICON_FILE and Path(ICON_FILE).exists():
        cmd += ["--icon", ICON_FILE]

    # Hidden imports
    for hi in HIDDEN_IMPORTS:
        cmd += ["--hidden-import", hi]

    # Datos de customtkinter (themes, imágenes internas)
    for data in get_ctk_data():
        cmd += ["--add-data", data]

    cmd.append(MAIN_SCRIPT)

    print("\n⚙️  Ejecutando PyInstaller…\n")
    print("CMD:", " ".join(cmd), "\n")

    result = subprocess.run(cmd)

    if result.returncode != 0:
        print("\n❌ Build fallido. Revisa los errores arriba.")
        sys.exit(1)

    # Resultado
    print("\n" + "=" * 60)
    if ONE_FILE:
        exe = Path("dist") / f"{APP_NAME}.exe" if sys.platform == "win32" \
              else Path("dist") / APP_NAME
        print(f"✅ Ejecutable generado:")
        print(f"   {exe.resolve()}")
    else:
        folder = Path("dist") / APP_NAME
        print(f"✅ Carpeta de distribución generada:")
        print(f"   {folder.resolve()}")
        print(f"\n   Para distribuir: comprime toda la carpeta '{APP_NAME}/'")
        print(f"   El usuario ejecuta: {APP_NAME}/{APP_NAME}.exe")

    print("\n💡 TIP: Si falta algún archivo al ejecutar, prueba --onefile")
    print("=" * 60)

if __name__ == "__main__":
    build()