"""Reescribe el catálogo (const PRODUCTS) de index.html a partir de las piezas del Panel Balbina.

Uso: python3 scripts/sincronizar_catalogo.py piezas.json

piezas.json es una lista de objetos como los guarda el panel, cada uno con su "id" y, si tiene foto,
"img" con la ruta ya descargada dentro de img/ (por ejemplo "img/arracadas-clasicas.jpg").
Las piezas de ejemplo (sample:true) que ya estaban en la tienda se conservan al final mientras no
existan en el panel; para quitarlas, bórralas a mano de index.html.
"""
import json
import re
import sys

RUTA = "index.html"


def js(v):
    return json.dumps(v, ensure_ascii=False)


def linea(p):
    campos = [f"id:{js(p['id'])}"]
    if p.get("agotado"):
        campos.append("agotado:true")
    campos += [f"name:{js(p['name'])}", f"cat:{js(p['cat'])}", f"material:{js(p['material'])}"]
    if p.get("nota"):
        campos.append(f"nota:{js(p['nota'])}")
    campos.append(f"price:{p['price']}")
    if p.get("antes"):
        campos.append(f"antes:{p['antes']}")
    campos.append(f"img:{js(p.get('img') or '')}")
    if p.get("badge"):
        campos.append(f"badge:{js(p['badge'])}")
    if p.get("sample"):
        campos.append("sample:true")
    return "  {" + ", ".join(campos) + "}"


def main():
    piezas = json.load(open(sys.argv[1], encoding="utf-8"))
    html = open(RUTA, encoding="utf-8").read()
    m = re.search(r"const PRODUCTS = \[\n(.*?)\n\];\n", html, re.S)
    if not m:
        sys.exit("No encontré const PRODUCTS en index.html")

    reales = []
    for d in sorted(piezas, key=lambda x: -(x.get("creado") or 0)):
        if d.get("pendiente") or not d.get("nombre") or not (d.get("precio") or 0) > 0:
            continue
        precio = int(round(d["precio"]))
        antes = int(round(d["antes"])) if (d.get("antes") or 0) > precio else 0
        reales.append({
            "id": d["id"], "name": d["nombre"], "cat": d.get("tipo") or "Collares",
            "material": d.get("material") or "", "nota": d.get("nota") or "", "price": precio, "antes": antes,
            "img": d.get("img") or "", "badge": d.get("etiqueta") or "",
            "agotado": d.get("disponible") is False,
        })

    ids = {p["id"] for p in reales}
    ejemplos = []
    for l in m.group(1).split("\n"):
        if "sample:true" in l:
            mid = re.search(r'id:"([^"]+)"', l)
            if mid and mid.group(1) not in ids:
                ejemplos.append(l.rstrip(","))

    nuevas = [linea(p) for p in reales] + ejemplos
    bloque = "const PRODUCTS = [\n" + ",\n".join(nuevas) + "\n];\n"
    html = html[:m.start()] + bloque + html[m.end():]
    open(RUTA, "w", encoding="utf-8").write(html)
    # catalogo.json: la página lo vuelve a leer cada minuto para actualizarse sin recargar
    objetos = [json.loads(re.sub(r'([{,]\s*)([A-Za-z_]+):', r'\1"\2":', l.strip().rstrip(","))) for l in nuevas]
    json.dump(objetos, open("catalogo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Catálogo actualizado: {len(reales)} piezas del panel, {len(ejemplos)} de ejemplo.")


if __name__ == "__main__":
    main()
