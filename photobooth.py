"""
Photobooth Automation con Playwright - Versión Chrome Existente
Se conecta a tu Chrome que ya tiene permisos de cámara
"""

import os
import sys
import time
import subprocess
import glob
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# ===================== CONFIG =====================
# Detectar directorio del script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

URL = "https://airbrush.com/camera-online/result"
DOWNLOAD_DIR = os.path.join(SCRIPT_DIR, "output", "PHOTOSTOMADA")
UNIRSELE_SCRIPT = os.path.join(SCRIPT_DIR, "unirsele.py")

# Puerto para Chrome debugging
CHROME_DEBUG_PORT = 9222
# ===================================================


def ensure_dirs():
    """Crear carpetas necesarias si no existen"""
    Path(DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)


def rename_latest_download():
    """Mueve el último archivo de Downloads a PHOTOSTOMADA y lo renombra a .png"""
    import shutil
    
    # Carpeta de descargas de Windows
    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    
    # Buscar el archivo más reciente en Downloads (archivos sin extensión o con GUID)
    files = []
    for f in os.listdir(downloads_folder):
        filepath = os.path.join(downloads_folder, f)
        if os.path.isfile(filepath):
            # Buscar archivos tipo GUID (sin extensión o con patrón de airbrush)
            # Los GUIDs tienen formato: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
            if len(f) >= 32 and '-' in f and '.' not in f:
                files.append(filepath)
    
    if not files:
        return None
    
    # Obtener el más reciente
    latest = max(files, key=os.path.getmtime)
    
    # Generar nombre con timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_name = f"foto_{timestamp}.png"
    dest_path = os.path.join(DOWNLOAD_DIR, new_name)
    
    # Mover y renombrar
    shutil.move(latest, dest_path)
    print(f"[INFO] Foto movida: {new_name}")
    sys.stdout.flush()
    
    return dest_path


def run_unirsele():
    """Ejecuta unirsele.py para aplicar overlay y generar PDF"""
    if not os.path.isfile(UNIRSELE_SCRIPT):
        print(f"[WARN] No se encontró {UNIRSELE_SCRIPT}")
        return False
    
    print("[INFO] Ejecutando unirsele.py...")
    sys.stdout.flush()
    try:
        result = subprocess.run(
            [sys.executable, "-u", UNIRSELE_SCRIPT],
            cwd=os.path.dirname(UNIRSELE_SCRIPT),
            text=True,
            capture_output=True,
            check=False
        )
        print(result.stdout)
        if result.stderr:
            print(f"[STDERR] {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"[ERROR] Falló unirsele.py: {e}")
        return False


def capture_session(page):
    """Ejecuta una sesión de captura: Start Capture → Next → Download"""
    print("\n" + "="*50)
    print("[INFO] Iniciando sesión de captura...")
    print("="*50)
    sys.stdout.flush()
    
    try:
        # Esperar a que la página esté lista
        page.wait_for_load_state("networkidle", timeout=10000)
        time.sleep(1)
        
        # ========== 1. START CAPTURE ==========
        start_btn = page.locator("button:has-text('Start Capture')").first
        start_btn.wait_for(state="visible", timeout=15000)
        
        print("[INFO] Haciendo clic en 'Start Capture'...")
        sys.stdout.flush()
        start_btn.click(force=True)
        
        print("[INFO] ¡CAPTURA INICIADA! Esperando fotos...")
        sys.stdout.flush()
        
        # ========== 2. NEXT ==========
        next_btn = page.locator("button:has-text('Next')").first
        next_btn.wait_for(state="visible", timeout=60000)
        
        print("[INFO] Fotos completadas. Haciendo clic en 'Next'...")
        sys.stdout.flush()
        next_btn.click(force=True)
        time.sleep(2)
        
        # ========== 3. DOWNLOAD con Playwright API ==========
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1)
        
        download_btn = page.locator("button:has-text('Download')").first
        download_btn.wait_for(state="visible", timeout=10000)
        
        print("[INFO] Haciendo clic en 'Download'...")
        sys.stdout.flush()
        
        # Usar Playwright download API para capturar la descarga
        try:
            with page.expect_download(timeout=30000) as download_info:
                download_btn.click(force=True)
            
            download = download_info.value
            
            # Generar nombre con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"foto_{timestamp}.png"
            save_path = os.path.join(DOWNLOAD_DIR, filename)
            
            # Guardar directamente en PHOTOSTOMADA
            download.save_as(save_path)
            print(f"[INFO] ✅ ¡Descarga completada! → {filename}")
            sys.stdout.flush()
            
        except Exception as e:
            print(f"[INFO] Descarga por método alternativo...")
            sys.stdout.flush()
            download_btn.click(force=True)
            time.sleep(4)
            # Intentar mover desde Downloads
            renamed = rename_latest_download()
            if renamed:
                print(f"[INFO] ✅ ¡Foto movida! → {os.path.basename(renamed)}")
            sys.stdout.flush()
        
        return True
        
    except PlaywrightTimeout as e:
        print(f"[WARN] Timeout: {e}")
        sys.stdout.flush()
        return False
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        sys.stdout.flush()
        return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Photobooth Automation - Chrome Existente')
    parser.add_argument('--auto', action='store_true', help='Modo automático: captura una vez y sale')
    args = parser.parse_args()
    
    ensure_dirs()
    
    print("="*60)
    print("  PHOTOBOOTH AUTOMATION - Chrome Existente")
    print("="*60)
    print(f"[CONFIG] URL: {URL}")
    print(f"[CONFIG] Descargas: {DOWNLOAD_DIR}")
    print(f"[CONFIG] Puerto Debug: {CHROME_DEBUG_PORT}")
    print()
    sys.stdout.flush()
    
    print("[INFO] Conectando a Chrome existente...")
    print(f"[INFO] Asegúrate de haber iniciado Chrome con:")
    print(f'       chrome.exe --remote-debugging-port={CHROME_DEBUG_PORT}')
    print()
    sys.stdout.flush()
    
    with sync_playwright() as p:
        try:
            # Conectar al Chrome existente
            browser = p.chromium.connect_over_cdp(f"http://localhost:{CHROME_DEBUG_PORT}")
            print("[INFO] ✅ Conectado a Chrome!")
            sys.stdout.flush()
        except Exception as e:
            print(f"[ERROR] No se pudo conectar a Chrome: {e}")
            print()
            print("INSTRUCCIONES:")
            print("1. Cierra TODAS las ventanas de Chrome")
            print("2. Abre PowerShell y ejecuta:")
            print(f'   & "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port={CHROME_DEBUG_PORT}')
            print("3. Navega a https://airbrush.com/camera-online/result")
            print("4. Permite acceso a la cámara si lo pide")
            print("5. Vuelve a ejecutar este script")
            return
        
        # Obtener la primera página o crear una nueva
        contexts = browser.contexts
        if contexts and contexts[0].pages:
            page = contexts[0].pages[0]
            print(f"[INFO] Usando pestaña existente: {page.url}")
        else:
            page = browser.contexts[0].new_page()
            page.goto(URL, wait_until="domcontentloaded")
        
        # Si no estamos en la URL correcta, navegar
        if "airbrush.com/camera-online" not in page.url:
            print(f"[INFO] Navegando a {URL}...")
            page.goto(URL, wait_until="domcontentloaded")
        
        page.wait_for_load_state("networkidle", timeout=15000)
        print("[INFO] Página lista")
        sys.stdout.flush()
        
        if args.auto:
            # Modo automático: captura una vez y sale
            print("[INFO] Modo automático: iniciando captura...")
            sys.stdout.flush()
            time.sleep(3)
            success = capture_session(page)
            if success:
                run_unirsele()
            print("[INFO] Completado")
            return
        
        # Modo interactivo: Loop principal
        session_count = 0
        print("\n[INFO] Presiona ENTER para iniciar una captura, o Ctrl+C para salir")
        sys.stdout.flush()
        
        try:
            while True:
                input("\n>>> Presiona ENTER para capturar fotos...")
                session_count += 1
                print(f"\n[SESSION {session_count}]")
                sys.stdout.flush()
                
                success = capture_session(page)
                
                if success:
                    # Ejecutar procesamiento de imagen
                    run_unirsele()
                    
                    # Recargar la página para próxima sesión (mantiene permisos)
                    print("[INFO] Recargando página...")
                    sys.stdout.flush()
                    page.reload(wait_until="networkidle")
                    print("[INFO] Listo para próxima captura")
                    sys.stdout.flush()
                else:
                    print("[WARN] Sesión falló. Recargando...")
                    sys.stdout.flush()
                    page.reload(wait_until="networkidle")
                    
        except KeyboardInterrupt:
            print("\n\n[INFO] Saliendo...")
        finally:
            # NO cerramos el browser porque es el Chrome del usuario
            print("[INFO] Desconectado (Chrome sigue abierto)")


if __name__ == "__main__":
    main()
