import os, math
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw


# ============= CONFIG =============
# Detectar directorio del script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

SOURCE_DIR   = os.path.join(SCRIPT_DIR, "output", "FINAL")
OUTPUT_DIR   = os.path.join(SCRIPT_DIR, "output", "PDFS")
OUTPUT_NAME  = "hoja_A4_pack.pdf"
DPI          = 300
FILE_PREFIX  = "FINAL"             # filtra archivos que empiecen con esto
EXTS         = [".png", ".jpg", ".jpeg"]  # extensiones permitidas
NUM_TO_USE   = 10                  # EXACTAMENTE 10
SAFE_DELETE  = True                # True: a Papelera (si send2trash). False: borrar definitivo.

# Disposición fija: 2 columnas × 5 filas = 10
ROWS = 5
COLS = 2

# Márgenes/espaciados (mm)
MARGIN_MM  = 5
GUTTER_MM  = 3

# ============= A4 & helpers =============
def mm2px(mm, dpi=DPI): return int(round(mm * dpi / 25.4))
A4_W, A4_H = int(8.27 * DPI), int(11.69 * DPI)  # A4 vertical (2481x3508 a 300dpi)
MARGIN = mm2px(MARGIN_MM)
GUTTER = mm2px(GUTTER_MM)

def to_rgb(img: Image.Image) -> Image.Image:
    if img.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", img.size, "white")
        bg.paste(img, mask=img.split()[-1])
        return bg
    return img.convert("RGB") if img.mode != "RGB" else img

def fit_no_crop_best_rotation(img: Image.Image, tw: int, th: int) -> Image.Image:
    img = to_rgb(img)
    a = ImageOps.contain(img, (tw, th), method=Image.LANCZOS)
    b = ImageOps.contain(img.rotate(90, expand=True), (tw, th), method=Image.LANCZOS)
    return a if (a.width * a.height) >= (b.width * b.height) else b

def list_recent_10_unique(folder: Path, prefix: str, exts: list[str]) -> list[Path]:
    """
    Lista archivos que:
      - Están en 'folder'
      - Empiezan con 'prefix' (case-insensitive)
      - Tienen extensión en 'exts' (case-insensitive)
    Ordena por fecha (más recientes primero) y toma EXACTAMENTE 10 sin duplicados.
    """
    p = folder.resolve()
    valid_exts = {e.lower() for e in exts}
    all_files = []
    for name in os.listdir(p):
        full = p / name
        if not full.is_file():
            continue
        stem = full.stem
        ext  = full.suffix.lower()
        if not ext or ext not in valid_exts:
            continue
        if not stem.lower().startswith(prefix.lower()):
            continue
        all_files.append(full)

    # Ordenar por mtime (desc)
    all_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)

    # Excluir cualquier PDF (por si acaso se guardara en la misma carpeta)
    exclude_exts = {".pdf"}
    candidates = [f for f in all_files if f.suffix.lower() not in exclude_exts]

    # Tomar EXACTAMENTE 10 (sin repetir rutas)
    unique10 = []
    seen = set()
    for f in candidates:
        key = f.resolve().as_posix().lower()
        if key in seen:
            continue
        seen.add(key)
        unique10.append(f)
        if len(unique10) == NUM_TO_USE:
            break
    return unique10

def delete_used(paths, safe=True):
    ok, fail = [], []
    trash = None
    if safe:
        try:
            from send2trash import send2trash as trash
        except Exception:
            trash = None
    for p in paths:
        try:
            if trash:
                trash(str(p))
            else:
                Path(p).unlink()
            ok.append(str(p))
        except Exception as e:
            fail.append((str(p), str(e)))
    return ok, fail

def main():
    src_dir = Path(SOURCE_DIR)
    out_dir = Path(OUTPUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_pdf = out_dir / OUTPUT_NAME

    # 1) Selección EXACTA de 10 (sin repetidos)
    files = list_recent_10_unique(src_dir, FILE_PREFIX, EXTS)

    # Si NO existen EXACTAMENTE 10, NO hagas nada (salir silenciosamente)
    if len(files) != NUM_TO_USE:
        print("No se completaron los 10")
        return

    # 2) Calcular tamaño de celda para 2x5 en A4 vertical
    W, H = A4_W, A4_H
    tw = (W - 2*MARGIN - (COLS-1)*GUTTER) // COLS
    th = (H - 2*MARGIN - (ROWS-1)*GUTTER) // ROWS

    # 3) Componer UNA SOLA PÁGINA con EXACTAMENTE esos archivos (cada uno se usa una sola vez)
    hoja = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(hoja)
    x0, y0 = MARGIN, MARGIN

    positions = [(x0 + c*(tw+GUTTER), y0 + r*(th+GUTTER))
                 for r in range(ROWS) for c in range(COLS)]

    for i, path in enumerate(files):
        x, y = positions[i]
        with Image.open(path) as im:
            tile = fit_no_crop_best_rotation(im, tw, th)
        ox = x + (tw - tile.width)//2
        oy = y + (th - tile.height)//2
        hoja.paste(tile, (ox, oy))
        draw.rectangle([x, y, x+tw-1, y+th-1], outline=(220,220,220), width=2)

    # 4) Guardar un ÚNICO PDF con esa página en la carpeta PDFS
    hoja.save(str(out_pdf), "PDF", resolution=DPI)

    # 5) Borrar EXACTAMENTE esas 10
    delete_used(files, safe=SAFE_DELETE)

if __name__ == "__main__":
    main()
