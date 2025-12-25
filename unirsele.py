import os
import sys
import re
import glob
import cv2
import numpy as np
import subprocess
import traceback

# ===================== CONFIG =====================
# Detectar directorio del script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

carpeta_descargas = os.path.join(SCRIPT_DIR, "output", "PHOTOSTOMADA")
path_overlay      = os.path.join(SCRIPT_DIR, "assets", "PHYCOM.png")
carpeta_chevere   = os.path.join(SCRIPT_DIR, "output", "FINAL")
ruta_pdf_py       = os.path.join(SCRIPT_DIR, "pdf.py")
# ===================================================


def log(*args):
    """Imprime mensajes claros."""
    print("[INFO]", *args)


def siguiente_nombre_salida(carpeta, prefijo="FINAL", ext=".png"):
    """Devuelve ruta tipo FINAL#.png sin pisar archivos existentes."""
    os.makedirs(carpeta, exist_ok=True)
    patron = os.path.join(carpeta, f"{prefijo}*.png")
    existentes = glob.glob(patron)
    if not existentes:
        return os.path.join(carpeta, f"{prefijo}1{ext}")
    numeros = []
    for p in existentes:
        m = re.search(rf"{re.escape(prefijo)}(\d+)\.png$", os.path.basename(p), re.IGNORECASE)
        if m:
            numeros.append(int(m.group(1)))
    n = max(numeros) + 1 if numeros else 1
    return os.path.join(carpeta, f"{prefijo}{n}{ext}")


def ultima_imagen(carpeta):
    """Devuelve la imagen más reciente (png/jpg/jpeg) dentro de la carpeta."""
    extensiones = ("*.png", "*.jpg", "*.jpeg")
    archivos = []
    for ext in extensiones:
        archivos.extend(glob.glob(os.path.join(carpeta, ext)))
    if not archivos:
        raise FileNotFoundError(f"No se encontraron imágenes en: {carpeta}")
    return max(archivos, key=os.path.getmtime)


def to_bgr(img):
    """Convierte a BGR si llega en gris o BGRA."""
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img


def componer_con_overlay(path_fondo, path_overlay, carpeta_salida):
    """Carga fondo + overlay, compone y guarda como FINAL#.png. Devuelve ruta de salida."""
    overlay = cv2.imread(path_overlay, cv2.IMREAD_UNCHANGED)
    fondo   = cv2.imread(path_fondo,   cv2.IMREAD_UNCHANGED)

    if overlay is None:
        raise FileNotFoundError(f"No se pudo cargar overlay: {path_overlay}")
    if fondo is None:
        raise FileNotFoundError(f"No se pudo cargar fondo:   {path_fondo}")

    h, w = fondo.shape[:2]
    overlay = cv2.resize(overlay, (w, h), interpolation=cv2.INTER_AREA)

    # Con alfa
    if overlay.ndim == 3 and overlay.shape[2] == 4:
        bgr_fondo   = to_bgr(fondo).astype(np.float32)
        bgr_overlay = overlay[:, :, :3].astype(np.float32)
        alpha = overlay[:, :, 3].astype(np.float32) / 255.0
        alpha3 = cv2.merge([alpha, alpha, alpha])
        comp = alpha3 * bgr_overlay + (1.0 - alpha3) * bgr_fondo
        resultado = np.clip(comp, 0, 255).astype(np.uint8)
    else:
        # Sin alfa: mezcla 70% fondo + 30% overlay
        bgr_fondo   = to_bgr(fondo)
        bgr_overlay = to_bgr(overlay)
        resultado = cv2.addWeighted(bgr_fondo, 0.7, bgr_overlay, 0.3, 0)

    salida = siguiente_nombre_salida(carpeta_salida, prefijo="FINAL", ext=".png")
    ok = cv2.imwrite(salida, resultado)
    if not ok:
        raise IOError(f"No se pudo escribir la imagen de salida: {salida}")
    return salida


def ejecutar_pdf_py(ruta_script):
    """Ejecuta pdf.py con el MISMO Python y cwd correcto. Imprime stdout/stderr."""
    if not os.path.isfile(ruta_script):
        raise FileNotFoundError(f"No existe el archivo: {ruta_script}")

    pdf_dir = os.path.dirname(ruta_script)
    py = sys.executable  # mismo intérprete con el que corres este script

    log("Ejecutando pdf.py…")
    log("Python:", py)
    log("CWD   :", pdf_dir)

    try:
        result = subprocess.run(
            [py, "-u", ruta_script],
            cwd=pdf_dir,
            text=True,
            capture_output=True,
            check=False
        )
        print("——— STDOUT pdf.py ———")
        print((result.stdout or "").strip())
        print("——— STDERR pdf.py ———")
        print((result.stderr or "").strip())
        print("Código de salida:", result.returncode)

        if result.returncode != 0:
            raise RuntimeError("pdf.py terminó con error. Revisa STDERR arriba.")
    except Exception:
        print("❌ Falló la ejecución de pdf.py. Traza completa:")
        traceback.print_exc()
        raise


def main():
    log("Buscando última imagen en:", carpeta_descargas)
    path_fondo = ultima_imagen(carpeta_descargas)
    log("Última imagen:", path_fondo)

    log("Componiendo con overlay:", path_overlay)
    salida = componer_con_overlay(path_fondo, path_overlay, carpeta_chevere)
    log(f"✅ Guardado: {salida}")

    # Ejecutar pdf.py
    ejecutar_pdf_py(ruta_pdf_py)

    # Si prefieres lanzar pdf.py en paralelo (sin esperar), usa:
    # subprocess.Popen([sys.executable, "-u", ruta_pdf_py], cwd=os.path.dirname(ruta_pdf_py))


if __name__ == "__main__":
    main()
