"""download_srd_v2.py — Descarga datos CRUDOS del SRD desde Open5e API v2.

Nota: Se desactiva la verificación SSL porque los certificados raíz del sistema
pueden estar desactualizados. Es seguro porque solo descargamos datos estáticos
de una API pública (Open5e) sin enviar información sensible.
"""
from __future__ import annotations

import argparse
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.open5e.com"
ALLOWED_HOST = "api.open5e.com"
USER_AGENT = "DnDBot/1.0 (+srd downloader)"
PAGE_SIZE = 100
TIMEOUT = 30
RETRIES = 4

# Creamos un contexto SSL que no verifica el certificado
# ADVERTENCIA: Solo usar para descargas de datos públicos, no para login.
ssl_context = ssl._create_unverified_context()

def _get_json(url: str) -> dict:
    host = urllib.parse.urlparse(url).hostname
    if host != ALLOWED_HOST:
        raise RuntimeError(f"Host inesperado en la paginación: {host!r}")

    last_exc: Exception | None = None
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            # Pasamos el contexto al abrir la URL
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ssl_context) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_exc = exc
            wait = 2 ** attempt
            print(f"  ! intento {attempt}/{RETRIES} falló ({exc}); reintento en {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"No se pudo descargar {url}: {last_exc}")

def fetch_all(endpoint: str, doc_key: str) -> list[dict]:
    query = urllib.parse.urlencode({"document__key__in": doc_key, "limit": PAGE_SIZE})
    url: str | None = f"{BASE}/v2/{endpoint}/?{query}"
    results: list[dict] = []
    expected: int | None = None

    while url:
        print(f"  GET {url}")
        data = _get_json(url)
        if expected is None:
            expected = data.get("count")
        results.extend(data.get("results", []))
        url = data.get("next")

    if expected is not None and expected != len(results):
        print(f"  ! AVISO: la API anunció {expected} registros y llegaron {len(results)}")
    return results

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", nargs="+", default=["srd-2024", "srd-2014"], help="Documentos a descargar")
    ap.add_argument("--endpoints", nargs="+", default=["creatures", "spells", "items", "conditions", "classes", "subclasses"])
    ap.add_argument("--out", default=os.path.join("data", "srd", "raw"))
    ap.add_argument("--probe", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    failures = 0

    for doc in args.docs:
        for ep in args.endpoints:
            print(f"\n== {doc} / {ep} ==")
            try:
                rows = fetch_all(ep, doc)
            except Exception as exc:
                print(f"  ✗ {exc}")
                failures += 1
                continue

            if not rows:
                print("  ✗ 0 registros.")
                failures += 1
                continue

            path = os.path.join(args.out, f"{doc}_{ep}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(rows, f, indent=2, ensure_ascii=False)
            print(f"  ✓ {len(rows)} registros → {path}")

    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())