"""Crea versiones ligeras (WebP) de las fotos de la tienda para que carguen rápido.

Uso: python3 scripts/optimizar_fotos.py

Por cada img/<nombre>.jpg|jpeg|png crea:
  img/t/<nombre>.webp  (560 px, para tarjetas y categorías)
  img/w/<nombre>.webp  (1000 px, para la vista de la pieza)
Solo rehace las que faltan o son más viejas que la foto original. Borra las versiones
de fotos que ya no existen. La página usa la foto original si falta su versión ligera.
"""
import os
from PIL import Image, ImageOps

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img")
TAMANOS = {"t": (560, 78), "w": (1000, 82)}
NO = {"apple-touch-icon", "compartir", "portada"}


def main():
    hechas = 0
    fuentes = {}
    for f in os.listdir(BASE):
        n, ext = os.path.splitext(f)
        if ext.lower() in (".jpg", ".jpeg", ".png") and n not in NO:
            fuentes[n] = os.path.join(BASE, f)
    for carpeta, (lado, calidad) in TAMANOS.items():
        dest = os.path.join(BASE, carpeta)
        os.makedirs(dest, exist_ok=True)
        for n, src in fuentes.items():
            out = os.path.join(dest, n + ".webp")
            if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
                continue
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            im.thumbnail((lado, lado), Image.LANCZOS)
            im.save(out, "WEBP", quality=calidad, method=6)
            hechas += 1
        for f in os.listdir(dest):
            if os.path.splitext(f)[0] not in fuentes:
                os.remove(os.path.join(dest, f))
    print(f"Versiones ligeras creadas: {hechas}")


if __name__ == "__main__":
    main()
