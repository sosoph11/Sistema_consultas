"""Genera un resumen legible y la bandeja de revisión humana a partir de data/state.json."""

from collections import Counter
import json
from pathlib import Path
import sys


def get_state_path() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1])

    config_path = Path("config.json") if Path("config.json").exists() else Path("config.example.json")
    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as f:
            cfg = json.load(f)
        return Path(cfg.get("state_file", "data/state.json"))
    return Path("data/state.json")


def load_state(state_path: Path) -> dict:
    if not state_path.exists():
        print(f"No se encontró '{state_path}'. Ejecutá primero 'py processor.py'.")
        sys.exit(0)
    try:
        with state_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("El archivo de estado debe contener un objeto JSON.")
        return data
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"[ERROR] No se pudo leer '{state_path}': {exc}", file=sys.stderr)
        sys.exit(1)


def print_report(state: dict, state_path: Path) -> None:
    if not state:
        print(f"El archivo '{state_path}' está vacío. No hay consultas registradas.")
        return

    records = [state[k] for k in sorted(state.keys()) if isinstance(state[k], dict)]
    by_status = Counter(r.get("status", "desconocido") for r in records)
    by_category = Counter(r.get("category") or "sin_categoria" for r in records)

    print("=" * 60)
    print(f"RESUMEN DE CONSULTAS — CENTRO HORIZONTE ({state_path})")
    print("=" * 60)
    print(f"Total procesadas : {len(records)}")
    print(f"  - resolved     : {by_status.get('resolved', 0)}")
    print(f"  - needs_review : {by_status.get('needs_review', 0)}")
    print(f"  - error        : {by_status.get('error', 0)}")

    print("\nDistribución por categoría:")
    for category, count in sorted(by_category.items()):
        print(f"  - {category}: {count}")

    review_items = [r for r in records if r.get("status") == "needs_review"]
    print("\n" + "-" * 60)
    print(f"BANDEJA DE REVISIÓN HUMANA (needs_review: {len(review_items)})")
    print("-" * 60)
    if not review_items:
        print("No hay consultas pendientes de revisión humana.")
    else:
        for item in review_items:
            sources = ", ".join(item.get("sources") or []) or "(sin fuentes)"
            print(f"* [{item.get('id')}] ({item.get('category')})")
            print(f"  Motivo : {item.get('reason')}")
            print(f"  Fuentes: {sources}")

    error_items = [r for r in records if r.get("status") == "error"]
    print("\n" + "-" * 60)
    print(f"ERRORES TÉCNICOS PENDIENTES DE REINTENTO (error: {len(error_items)})")
    print("-" * 60)
    if not error_items:
        print("No hay errores técnicos pendientes.")
    else:
        for item in error_items:
            print(f"* [{item.get('id')}] Motivo: {item.get('reason')}")


if __name__ == "__main__":
    try:
        path = get_state_path()
        state_data = load_state(path)
        print_report(state_data, path)
    except Exception as exc:
        print(f"Error al generar el reporte: {exc}", file=sys.stderr)
        sys.exit(1)