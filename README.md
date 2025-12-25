# 📸 Photobooth Automation

Automatización de captura de fotos usando [Airbrush Camera Online](https://airbrush.com/camera-online/result) con Playwright.

## ✨ Características

- 🎯 Captura automática de 3 fotos con cuenta regresiva
- 📥 Descarga automática a carpeta local
- 🖼️ Aplicación de overlay/marco personalizado
- 📄 Generación de PDF cuando hay 10+ fotos
- 🔄 Loop infinito para sesiones continuas

## 📋 Requisitos

- Windows 10/11
- Python 3.10+
- Google Chrome

## 🚀 Instalación

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/photoboot.git
cd photoboot

# 2. Crear entorno virtual
python -m venv .venv
.\.venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Instalar navegador Playwright
python -m playwright install chromium
```

## 📁 Estructura

```
photoboot/
├── photobooth.py      # Script principal de automatización
├── unirsele.py        # Aplica overlay a las fotos
├── pdf.py             # Genera PDF con las fotos
├── iniciar_chrome.bat # Inicia Chrome en modo debug
├── assets/
│   └── PHYCOM.png     # Tu imagen de overlay
└── output/
    ├── PHOTOSTOMADA/  # Fotos descargadas
    ├── FINAL/         # Fotos con overlay
    └── PDFS/          # PDFs generados
```

## 🎮 Uso

### 1. Iniciar Chrome
Doble clic en `iniciar_chrome.bat` o ejecutar:
```bash
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --start-fullscreen
```

### 2. Configurar cámara
- Permite acceso a la cámara cuando lo solicite
- Selecciona "3 Photos" y "3s Delay" manualmente

### 3. Ejecutar script
```bash
python photobooth.py
```

### 4. Capturar fotos
- Presiona **ENTER** para cada sesión de captura
- El script hará: **Start Capture → Next → Download**
- Las fotos se guardan automáticamente en `output/PHOTOSTOMADA/`

### 5. Salir
Presiona **Ctrl+C** para terminar

## ⚙️ Configuración

Edita las rutas en cada script según tu sistema:

```python
# photobooth.py
DOWNLOAD_DIR = r"ruta\a\output\PHOTOSTOMADA"

# unirsele.py  
path_overlay = r"ruta\a\assets\PHYCOM.png"

# pdf.py
SOURCE_DIR = r"ruta\a\output\FINAL"
```

## 🖼️ Personalizar Overlay

Reemplaza `assets/PHYCOM.png` con tu propia imagen de marco/overlay.

## 📝 Licencia

MIT
