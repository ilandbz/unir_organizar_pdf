# PDF Organizer & Merger

Aplicación desktop para organizar y combinar archivos PDF.
Desarrollado con Python + CustomTkinter.

---

## ⚡ Inicio rápido (ejecutar desde código)

```bash
# 1. Instalar dependencias
pip install customtkinter pypdf Pillow

# 2. Ejecutar
python pdf_organizer.py
```

---

## 🔧 Personalización (tu marca)

Abre `pdf_organizer.py` y edita las primeras líneas:

```python
DEV_NAME    = "Tu Nombre"
DEV_CONTACT = "+51 999 999 999"
DEV_EMAIL   = "tu@correo.com"
DEV_WEB     = "https://tuportafolio.com"   # opcional
APP_VERSION = "1.0.0"
```

Tu información aparece en:
- Footer inferior de la ventana (siempre visible)
- Ventana "Acerca de" (botón en header)
- Mensaje de confirmación al unir PDFs

---

## 📦 Generar ejecutable (.exe)

```bash
# 1. Instalar PyInstaller
pip install pyinstaller

# 2. Ejecutar el script de build
python build_exe.py
```

### Resultado
```
dist/
└── PDFOrganizer/
    ├── PDFOrganizer.exe    ← ejecutable principal
    └── (librerías internas)
```

Comprime la carpeta `PDFOrganizer/` en un `.zip` para distribuir.

### Opciones de build (en build_exe.py)

| Variable     | Valor   | Efecto                                      |
|-------------|---------|---------------------------------------------|
| `ONE_FILE`  | `False` | Carpeta dist/ — inicio rápido (recomendado) |
| `ONE_FILE`  | `True`  | Un solo .exe — inicio más lento             |
| `ICON_FILE` | `"x.ico"` | Icono personalizado (formato .ico)        |

### Agregar icono personalizado
1. Consigue un archivo `.ico` (puedes convertir PNG en https://convertio.co)
2. Ponlo en la misma carpeta que `pdf_organizer.py`
3. Cambia en `build_exe.py`: `ICON_FILE = "mi_icono.ico"`

---

## 📁 Estructura de archivos

```
📂 proyecto/
├── pdf_organizer.py   ← aplicación principal
├── build_exe.py       ← script para generar .exe
├── mi_icono.ico       ← (opcional) icono de la app
└── README.md
```

---

## 🐛 Solución de problemas

**La app no abre en Windows:**
- Verifica que tienes Python 3.10+ instalado
- Ejecuta desde CMD: `python pdf_organizer.py` para ver errores

**El .exe no encuentra archivos:**
- Usa `ONE_FILE = False` (modo carpeta) en `build_exe.py`

**Emojis no se ven bien en Windows 10:**
- Actualiza Windows o usa una fuente compatible como Segoe UI Emoji
