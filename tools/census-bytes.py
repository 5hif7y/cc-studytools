#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EL CENSO DE ENTENDIMIENTO POR BYTES: cuanto de cada exportacion sabemos LEER.

POR QUE EXISTE
--------------
`entendido_pct` (census-ccmap.py / census-corpus.py) mide «sé NOMBRAR la clase».
La auditoria del 4/12 (`docs/auditoria-2026-12-04.md` §6) midio que eso falla en
las dos direcciones: deja fuera las clases intrinsecas del C++ (43,4 % de los
bytes) y da por entendidas texturas y mallas que nadie leyo. **Una metrica que no
puede decir «no» no mide nada.** Esta puede: cada nivel es una prueba que falla.

LOS NIVELES (por exportacion)
-----------------------------
    L0  la clase no se sabe nombrar
    L1  la clase se nombra: es un `UClass` de algun `.u` del juego (guion) o un
        `IMPLEMENT_CLASS` de nuestro SDK (intrinseca del C++)
    L2  el prefijo de `UObject::Serialize` y el flujo de propiedades etiquetadas
        se recorren hasta `None` sin desalinearse
    L3  **se consume la exportacion ENTERA**: el recorrido acaba EXACTAMENTE en
        `SerialOffset + SerialSize` -- o porque no hay cola nativa, o porque un
        decodificador registrado en `DECODIFICADORES` la consume al byte
    L4  el sentido de los datos se valida (invariantes + el motor la carga sin
        `Serial size mismatch`).  **Aun NO se mide aqui: columna `L4=NO MEDIDO`.**

EL PREFIJO, en la 576 (`UObject::Serialize`, Core/Src/UnObj.cpp:1654)
---------------------------------------------------------------------
    si RF_HasStack (0x0200000000000000):
        Node(4) StateNode(4) ProbeMask(8, porque 576 < 691) LatentAction(2, 576 >= 566)
        StateStack(4 + N*8)  y  Offset(4) si Node != 0
    si la clase desciende de Component (UComponent::PreSerialize, UnCoreNative.cpp:1212):
        TemplateOwnerClass(4)  y  TemplateName(8) si el objeto o un outer es CDO
    NetIndex(4)                                     (SerializeNetIndex, siempre)
    propiedades etiquetadas, salvo si el objeto ES un UClass
        BoolVal = 4 B (576 < 673), sin EnumName (576 < 633)

`ObjectFlags` es un QWORD little-endian en +24 de cada `FObjectExport`: medido
sobre `Engine.u` y `CrimeCraft.u`, `RF_ClassDefaultObject` (0x200) cae en la mitad
BAJA en 1.252/1.252 y 1.298/1.298 `Default__`.

LA CIFRA QUE SE CITA: bytes en >= L3 / bytes totales, PONDERADA POR BYTES.
Una media simple por fichero no se cita (la leccion del «72 %»).

USO
---
    python -I cc-studytools/tools/census-bytes.py                    # todo el corpus
    python -I cc-studytools/tools/census-bytes.py --solo Engine.u    # un fichero (subcadena)
    python -I cc-studytools/tools/census-bytes.py --exports <csv>    # ademas, una fila por export
"""

import argparse
import collections
import csv
import datetime
import os
import re
import struct
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import package  # noqa: E402

RF_ClassDefaultObject = 0x200
RF_HasStack_HI = 0x02000000          # 0x0200000000000000, en la mitad ALTA

# Decodificadores de cola nativa: clase -> funcion(d, pos, fin, ctx) que devuelve
# la posicion donde acaba, o lanza. Un decodificador que no cuadra al byte NO da L3.
# Viven en `decoders576.py`; su excepcion es la misma que la de aqui.
import decoders576  # noqa: E402
DECODIFICADORES = decoders576.DECODIFICADORES
Desalineado = decoders576.Desalineado


def i32(d, p):
    return struct.unpack_from("<i", d, p)[0]


# ---------------------------------------------------------------------------
#  Lo que se sabe de las clases: jerarquia (de los .u del juego) e intrinsecas
# ---------------------------------------------------------------------------

def nombre_objeto(p, idx):
    """Nombre del objeto al que apunta un indice de paquete (>0 export, <0 import)."""
    if idx > 0 and idx - 1 < len(p["exports"]):
        return package.nombre_de(p["nombres"], p["exports"][idx - 1]["nm"])
    if idx < 0 and -idx - 1 < len(p["imports"]):
        return package.nombre_de(p["nombres"], p["imports"][-idx - 1]["on"])
    return None


def jerarquia_de_los_u(rutas_u):
    """clase -> superclase, de los UClass exportados por los .u del juego."""
    sup = {}
    for r in rutas_u:
        try:
            p = package.lee_paquete(r)
        except Exception as ex:                     # noqa: BLE001 -- lo cuenta mide_paquete
            print("  !! jerarquia, %s: %s" % (r, ex))
            continue
        for x in p["exports"]:
            if x["ci"] == 0:
                nm = package.nombre_de(p["nombres"], x["nm"])
                sup[nm] = nombre_objeto(p, x["si"])
    return sup


def intrinsecas_del_sdk(src):
    """Nombres (sin prefijo U/A) de cada IMPLEMENT_CLASS del arbol vivo del SDK."""
    fuera = set()
    if not os.path.isdir(src):
        return fuera
    rx = re.compile(rb"IMPLEMENT_CLASS\s*\(\s*[UA](\w+)\s*\)")
    for base, dirs, ficheros in os.walk(src):
        dirs[:] = [x for x in dirs if x not in (".git", "Editor")]   # Src/Editor/ es arbol muerto
        for f in ficheros:
            if f.endswith((".cpp", ".h", ".inl")):
                try:
                    fuera.update(m.decode() for m in rx.findall(open(os.path.join(base, f), "rb").read()))
                except OSError:
                    pass
    return fuera


def desciende_de(sup, clase, ancestro, tope=64):
    n = 0
    while clase and n < tope:
        if clase == ancestro:
            return True
        clase = sup.get(clase)
        n += 1
    return False


# ---------------------------------------------------------------------------
#  El recorrido de una exportacion
# ---------------------------------------------------------------------------

def flags_de_exports(d, p):
    fuera, pos = [], p["cabecera"]["ExportOffset"]
    for x in p["exports"]:
        lo, hi = struct.unpack_from("<II", d, pos + 24)
        fuera.append((lo, hi))
        pos += 68 + 4 * x["n_generaciones"]
    return fuera


def es_cdo_o_dentro(p, flags, k, tope=64):
    n = 0
    while k is not None and n < tope:
        if flags[k][0] & RF_ClassDefaultObject:
            return True
        o = p["exports"][k]["outer"]
        k = o - 1 if o > 0 else None
        n += 1
    return False


def recorre_tags(d, pos, fin, nombres, none_idx):
    """Propiedades etiquetadas hasta None. Devuelve la posicion tras el None."""
    n = len(nombres)
    while True:
        if pos + 8 > fin:
            raise Desalineado("sin sitio para el nombre del tag en %d" % pos)
        idx = i32(d, pos)
        pos += 8
        if idx == none_idx:
            return pos
        if not (0 <= idx < n):
            raise Desalineado("nombre de tag fuera de rango (%d) en %d" % (idx, pos - 8))
        if pos + 16 > fin:
            raise Desalineado("sin sitio para tipo/tamano en %d" % pos)
        tidx = i32(d, pos)
        if not (0 <= tidx < n):
            raise Desalineado("tipo de tag fuera de rango (%d) en %d" % (tidx, pos))
        tipo = nombres[tidx]
        size = i32(d, pos + 8)
        pos += 16
        if tipo == "StructProperty":
            pos += 8
        elif tipo == "BoolProperty":
            pos += 4                     # 576 < VER_PROPERTYTAG_BOOL_OPTIMIZATION (673)
        if size < 0 or pos + size > fin:
            raise Desalineado("valor de %r (%s, %d B) se sale en %d" % (nombres[idx], tipo, size, pos))
        pos += size


def prefijo(d, pos, fin, p, flags, k, es_componente):
    lo, hi = flags[k]
    if lo & RF_ClassDefaultObject:
        # Un CDO NO pasa por UObject::Serialize: ULinkerLoad::Preload (UnLinker.cpp:3887)
        # llama a UClass::SerializeDefaultObject (UnClass.cpp:2816) = NetIndex + tags.
        # Medido: los `Default__` de componente NO traen TemplateOwnerClass.
        pos += 4
        if pos > fin:
            raise Desalineado("el prefijo se sale (%d > %d)" % (pos, fin))
        return pos
    if hi & RF_HasStack_HI:
        node = i32(d, pos)
        pos += 4 + 4 + 8 + 2
        cuenta = i32(d, pos)
        if cuenta < 0 or cuenta > 1024:
            raise Desalineado("StateStack absurdo (%d) en %d" % (cuenta, pos))
        pos += 4 + 8 * cuenta
        if node != 0:
            pos += 4
    if es_componente:
        pos += 4
        if es_cdo_o_dentro(p, flags, k):
            pos += 8
    pos += 4                             # NetIndex
    if pos > fin:
        raise Desalineado("el prefijo se sale (%d > %d)" % (pos, fin))
    return pos


def mide_paquete(ruta, sup, intrinsecas):
    p = package.lee_paquete(ruta)
    with open(ruta, "rb") as fh:
        d = fh.read()
    nombres = p["nombres"]
    none_idx = nombres.index("None") if "None" in nombres else -1
    flags = flags_de_exports(d, p)
    filas = []
    for k, x in enumerate(p["exports"]):
        tam, ini = x["tam"], x["off"]
        fin = ini + tam
        clase = package.clase_de(p, x)
        es_uclass = x["ci"] == 0
        if es_uclass:
            clase = "Class"
        fila = {"k": k, "clase": clase, "bytes": tam, "nivel": "L0", "cola": tam, "parada": ""}
        filas.append(fila)
        if tam <= 0:
            fila.update(nivel="vacio", cola=0)
            continue
        conocida = clase in sup or clase in intrinsecas or es_uclass
        if not conocida:
            fila["parada"] = "clase desconocida"
            continue
        fila["nivel"] = "L1"
        try:
            pos = prefijo(d, ini, fin, p, flags, k, desciende_de(sup, clase, "Component"))
            if not es_uclass:
                pos = recorre_tags(d, pos, fin, nombres, none_idx)
        except Desalineado as ex:
            fila["parada"] = str(ex)
            continue
        fila["nivel"] = "L2"
        fila["cola"] = fin - pos
        if pos == fin:
            fila["nivel"] = "L3"
            fila["parada"] = "sin cola nativa"
            continue
        # La clase o su ancestro registrado mas cercano: una subclase que anada datos
        # propios no cuadrara al byte y no dara L3, asi que heredar es seguro.
        dec, c = None, clase
        for _ in range(64):
            if c is None:
                break
            dec = DECODIFICADORES.get(c)
            if dec is not None:
                break
            c = sup.get(c)
        if dec is None:
            fila["parada"] = "cola nativa de %d B sin decodificador" % (fin - pos)
            continue
        try:
            q = dec(d, pos, fin, {"p": p, "k": k, "nombres": nombres,
                                 "tags": lambda q0: recorre_tags(d, q0, fin, nombres, none_idx)})
        except Desalineado as ex:
            fila["parada"] = "decodificador: %s" % ex
            continue
        if q != fin:
            fila["parada"] = "decodificador acaba en %d, el export en %d" % (q, fin)
            continue
        fila["nivel"] = "L3"
        fila["cola"] = 0
        fila["parada"] = "decodificador exacto"
    return p, filas


def pct(a, b):
    return 100.0 * a / b if b else 0.0


def main():
    raiz_def = os.path.normpath(os.path.join(AQUI, "..", "..", "CrimeCraft", "CrimeCraftGame", "CookedPC"))
    src_def = os.path.normpath(os.path.join(AQUI, "..", "..", "ue-CodeRedModding", "Development", "Src"))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=raiz_def)
    ap.add_argument("--src", default=src_def, help="arbol del SDK, para los IMPLEMENT_CLASS")
    ap.add_argument("--solo", help="medir solo los ficheros cuyo nombre contenga esto")
    ap.add_argument("--salida", help="CSV resumen por fichero")
    ap.add_argument("--clases", help="CSV resumen por clase")
    ap.add_argument("--exports", help="CSV con una fila por exportacion")
    a = ap.parse_args()

    rutas = []
    for base, dirs, ficheros in os.walk(a.raiz):
        for f in ficheros:
            if f.lower().endswith((".u", ".ccmap", ".ccpk")):
                rutas.append(os.path.join(base, f))
    rutas.sort()
    # Sin duplicados (6/12): el mismo paquete en dos carpetas de CookedPC se contaba
    # dos veces (352,6 MB de .u de mas). Mismo nombre, mismo tamano y mismos bytes:
    # se mide una vez y se avisa de la otra.
    vistos, unicas, duplicadas = {}, [], []
    for r in rutas:
        clave = (os.path.basename(r).lower(), os.path.getsize(r))
        if clave in vistos:
            with open(vistos[clave], "rb") as f1, open(r, "rb") as f2:
                if f1.read() == f2.read():
                    duplicadas.append((r, vistos[clave]))
                    continue
        vistos.setdefault(clave, r)
        unicas.append(r)
    for r, o in duplicadas:
        print("  duplicado, no se cuenta: %s (= %s)" % (os.path.relpath(r, a.raiz), os.path.relpath(o, a.raiz)))
    rutas = unicas
    if not rutas:
        print("ERROR: ningun paquete en %s -- un censo vacio no es un dato" % a.raiz)
        return 2
    rutas_u = [r for r in rutas if r.lower().endswith(".u")]
    sup = jerarquia_de_los_u(rutas_u)
    intr = intrinsecas_del_sdk(a.src)
    print("clases con guion (de %d .u): %d   intrinsecas del SDK: %d" % (len(rutas_u), len(sup), len(intr)))
    if a.solo:
        rutas = [r for r in rutas if a.solo.lower() in os.path.basename(r).lower()]

    hoy = datetime.date.today().isoformat()
    por_tipo = collections.defaultdict(collections.Counter)
    por_clase = collections.defaultdict(collections.Counter)
    filas_fichero = []
    fx = None
    if a.exports:
        fx = open(a.exports, "w", newline="", encoding="utf-8")
        wx = csv.writer(fx)
        wx.writerow(["fichero", "export", "clase", "bytes", "nivel", "cola", "parada", "medido"])
    for n, r in enumerate(rutas, 1):
        ext = os.path.splitext(r)[1].lower().lstrip(".")
        try:
            p, filas = mide_paquete(r, sup, intr)
        except Exception as ex:                     # noqa: BLE001 -- se cuenta, no se esconde
            print("  !! %s: %s" % (r, ex))
            filas_fichero.append({"fichero": os.path.relpath(r, a.raiz), "tipo": ext, "error": str(ex)})
            continue
        c = collections.Counter()
        for f in filas:
            c[f["nivel"]] += f["bytes"]
            c["total"] += f["bytes"]
            c["tags_y_prefijo"] += (f["bytes"] - f["cola"]) if f["nivel"] in ("L2", "L3") else 0
            pc = por_clase[f["clase"]]
            pc[f["nivel"]] += f["bytes"]
            pc["total"] += f["bytes"]
            pc["n_" + f["nivel"]] += 1
            if fx:
                wx.writerow([os.path.relpath(r, a.raiz), f["k"], f["clase"], f["bytes"], f["nivel"],
                             f["cola"], f["parada"], hoy])
        cab = p["cabecera"]["ExportOffset"]  # noqa: F841 -- la cabecera y tablas: nivel (a), aparte
        por_tipo[ext].update(c)
        filas_fichero.append({"fichero": os.path.relpath(r, a.raiz), "tipo": ext,
                              "bytes_fichero": p["bytes"], "bytes_exports": c["total"],
                              "L0": c["L0"], "L1": c["L1"], "L2": c["L2"], "L3": c["L3"],
                              "pct_L3": "%.2f" % pct(c["L3"], c["total"]),
                              "pct_leido": "%.2f" % pct(c["tags_y_prefijo"], c["total"]),  # ya incluye L3 entero
                              "problemas_estructura": "; ".join(p["problemas"]), "medido": hoy})
        if n % 50 == 0:
            print("  ... %d/%d" % (n, len(rutas)))
    if fx:
        fx.close()

    print()
    print("ENTENDIMIENTO POR BYTES (%s) -- ponderado por bytes, L4 NO MEDIDO" % hoy)
    print("%-6s %14s %8s %8s %8s %8s" % ("tipo", "bytes", "L0%", "L1%", "L2%", "L3%"))
    tot = collections.Counter()
    for t in sorted(por_tipo):
        c = por_tipo[t]
        tot.update(c)
        print("%-6s %14d %8.2f %8.2f %8.2f %8.2f" % (t, c["total"], pct(c["L0"], c["total"]),
              pct(c["L1"], c["total"]), pct(c["L2"], c["total"]), pct(c["L3"], c["total"])))
    print("%-6s %14d %8.2f %8.2f %8.2f %8.2f" % ("TODO", tot["total"], pct(tot["L0"], tot["total"]),
          pct(tot["L1"], tot["total"]), pct(tot["L2"], tot["total"]), pct(tot["L3"], tot["total"])))
    print("  (bytes leidos por prefijo+tags dentro de L2/L3: %.2f %%)" % pct(tot["tags_y_prefijo"], tot["total"]))

    print()
    print("LAS 25 CLASES CON MAS BYTES POR DEBAJO DE L3:")
    falta = sorted(por_clase.items(), key=lambda kv: -(kv[1]["total"] - kv[1]["L3"]))
    for clase, c in falta[:25]:
        print("  %-40s %12d B sin L3  (L0 %d  L1 %d  L2 %d  L3 %d exports)" % (
            clase, c["total"] - c["L3"], c["n_L0"], c["n_L1"], c["n_L2"], c["n_L3"]))

    if a.salida:
        campos = ["fichero", "tipo", "bytes_fichero", "bytes_exports", "L0", "L1", "L2", "L3",
                  "pct_L3", "pct_leido", "problemas_estructura", "error", "medido"]
        with open(a.salida, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=campos)
            w.writeheader()
            for f in filas_fichero:
                w.writerow(f)
    if a.clases:
        with open(a.clases, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["clase", "bytes", "L0", "L1", "L2", "L3", "n_L0", "n_L1", "n_L2", "n_L3", "pct_L3", "medido"])
            for clase, c in sorted(por_clase.items(), key=lambda kv: -kv[1]["total"]):
                w.writerow([clase, c["total"], c["L0"], c["L1"], c["L2"], c["L3"], c["n_L0"], c["n_L1"],
                            c["n_L2"], c["n_L3"], "%.2f" % pct(c["L3"], c["total"]), hoy])
    errores = sum(1 for f in filas_fichero if f.get("error"))
    if errores:
        print()
        print("ERROR: %d paquetes no se pudieron medir (ver '!!' arriba): el censo esta incompleto" % errores)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
