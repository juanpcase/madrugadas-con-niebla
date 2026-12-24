"""EXTRACT: descarga las fuentes crudas del AE4 a data/raw/ sin modificarlas.

Respecto al AE2 se amplía la cobertura de 2 a los 10 aeropuertos con más operaciones en 2025
(se excluye Guaymaral, de aviación general). Los archivos del AE2 (SKBO, SKRG, BOG/MDE y ONI)
se conservan tal como se descargaron; los nuevos se agregan con su propio nombre.

Fuentes:
  1. METAR horarios por aeropuerto — Iowa Environmental Mesonet
  2. Operaciones aéreas mensuales — Aerocivil (datos.gov.co, jh8x-n6h6)
  3. Tráfico origen-destino (pasajeros) — Aerocivil (datos.gov.co, gb6w-ynu4)
  4. ONI — NOAA CPC (se reutiliza el archivo del AE2)

Los archivos existentes no se sobrescriben. Cada descarga queda en data/raw/registro_descargas.csv.
"""
import csv
import time
from datetime import datetime
from pathlib import Path

import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
REGISTRO = RAW / "registro_descargas.csv"

# OACI → (IATA, ciudad). Orden: operaciones de 2025, de mayor a menor
AEROPUERTOS = {
    "SKBO": ("BOG", "Bogotá"), "SKRG": ("MDE", "Rionegro"), "SKCL": ("CLO", "Cali"),
    "SKMD": ("EOH", "Medellín"), "SKCG": ("CTG", "Cartagena"), "SKVV": ("VVC", "Villavicencio"),
    "SKBQ": ("BAQ", "Barranquilla"), "SKSM": ("SMR", "Santa Marta"), "SKPE": ("PEI", "Pereira"),
    "SKBG": ("BGA", "Bucaramanga"),
}
INICIO, FIN = "2017-01-01", "2026-09-01"


def ya_descargado(nombre):
    if (RAW / nombre).exists():
        print(f"{nombre}: ya existe, se omite")
        return True
    return False


def guardar(nombre, fuente, url, texto):
    (RAW / nombre).write_text(texto, encoding="utf-8")
    filas = max(texto.count("\n") - 1, 0)
    nuevo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["archivo", "fuente", "url", "fecha_descarga", "filas_aprox"])
        w.writerow([nombre, fuente, url, datetime.now().isoformat(timespec="seconds"), filas])
    print(f"{nombre}: {filas:,} filas")


def descargar(url, params=None):
    r = requests.get(url, params=params, timeout=900)
    r.raise_for_status()
    return r.text, r.url


# 1. METAR de cada aeropuerto (todos los campos decodificados + texto original), hora UTC
a1, m1, d1 = INICIO.split("-")
a2, m2, d2 = FIN.split("-")
for oaci in AEROPUERTOS:
    nombre = f"metar_{oaci}_2017_2026.csv"
    if ya_descargado(nombre):
        continue
    texto, url = descargar("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py", {
        "station": oaci, "data": "all", "tz": "Etc/UTC", "format": "onlycomma",
        "latlon": "yes", "elev": "yes", "missing": "M", "trace": "T", "direct": "no",
        "report_type": [3, 4], "year1": a1, "month1": m1, "day1": d1, "year2": a2, "month2": m2, "day2": d2,
    })
    guardar(nombre, "Iowa Environmental Mesonet (METAR)", url, texto)
    time.sleep(10)   # el servidor de IEM limita las peticiones seguidas

lista_oaci = ",".join(f"'{a}'" for a in AEROPUERTOS)
lista_iata = ",".join(f"'{v[0]}'" for v in AEROPUERTOS.values())

# 2. Operaciones mensuales de los 10 aeropuertos (incluye de nuevo SKBO y SKRG)
nombre = "aerocivil_operaciones_top10.csv"
if not ya_descargado(nombre):
    texto, url = descargar("https://www.datos.gov.co/resource/jh8x-n6h6.csv",
                           {"$where": f"aeropuerto_operacion in({lista_oaci})", "$limit": 3_000_000})
    guardar(nombre, "Aerocivil — Operaciones aéreas acumuladas", url, texto)

# 3. Pasajeros: rutas con origen o destino en alguno de los 10 aeropuertos (códigos IATA)
nombre = "aerocivil_origen_destino_top10.csv"
if not ya_descargado(nombre):
    texto, url = descargar("https://www.datos.gov.co/resource/gb6w-ynu4.csv",
                           {"$where": f"origen in({lista_iata}) or destino in({lista_iata})", "$limit": 3_000_000})
    guardar(nombre, "Aerocivil — Tráfico origen-destino", url, texto)
