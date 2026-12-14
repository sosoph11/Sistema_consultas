import json
import sys
from pathlib import Path
from http_client import call_n8n

VALID_CATEGORIES = {"institucion", "cursos", "inscripciones", "horarios", "calendario", "certificaciones", "fuera_de_alcance"}
VALID_SOURCES = {"institucion", "cursos", "inscripciones", "calendario", "certificaciones"}
REQUIRED_FIELDS = {"id", "status", "category", "answer", "reason", "sources"}


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo de configuración: {config_path}")
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_state(state_path: Path) -> dict:
    if not state_path.exists():
        return {}
    try:
        with state_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("El archivo de estado debe tener un objeto JSON principal.")
        return data
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"[ERROR] El archivo de estado '{state_path}' está dañado: {exc}", file=sys.stderr)
        print("Se detiene el programa para no sobrescribir ni borrar tus datos.", file=sys.stderr)
        sys.exit(1)


def save_state(state_path: Path, state: dict) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with state_path.open("w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def build_error_record(query_id: str, reason: str) -> dict:
    return {
        "id": query_id,
        "status": "error",
        "category": None,
        "answer": None,
        "reason": reason,
        "sources": [],
    }


def validate_response(response: dict, expected_id: str) -> tuple[bool, str]:
    if not isinstance(response, dict):
        return False, "La respuesta no es un objeto JSON válido."

    missing = REQUIRED_FIELDS - response.keys()
    if missing:
        return False, f"Faltan campos: {', '.join(sorted(missing))}."

    if response.get("id") != expected_id:
        return False, f"El id '{response.get('id')}' no coincide con '{expected_id}'."

    status = response.get("status")
    if not isinstance(status, str) or status not in {"resolved", "needs_review"}:
        return False, f"Estado no permitido: '{status}'."

    category = response.get("category")
    if not isinstance(category, str) or category not in VALID_CATEGORIES:
        return False, f"Categoría no válida: '{category}'."

    answer = response.get("answer")
    reason = response.get("reason")
    sources = response.get("sources")

    if not isinstance(sources, list) or not all(isinstance(s, str) for s in sources):
        return False, "'sources' debe ser una lista de textos."

    if len(sources) != len(set(sources)):
        return False, "'sources' no debe contener elementos duplicados."

    invalid_sources = [s for s in sources if s not in VALID_SOURCES]
    if invalid_sources:
        return False, f"Fuentes no permitidas: {', '.join(invalid_sources)}."

    if status == "resolved":
        if not isinstance(answer, str) or not answer.strip():
            return False, "Si status es 'resolved', 'answer' debe ser un texto no vacío."
        if reason is not None:
            return False, "Si status es 'resolved', 'reason' debe ser null."
        if not sources:
            return False, "Si status es 'resolved', debe incluir al menos una fuente."
    elif status == "needs_review":
        if not isinstance(reason, str) or not reason.strip():
            return False, "Si status es 'needs_review', 'reason' debe ser un texto no vacío."
        if answer is not None:
            return False, "Si status es 'needs_review', 'answer' debe ser null."

    return True, ""

def process_inbox(config: dict) -> None:
    inbox_dir = Path(config.get("inbox_dir", "inbox"))
    state_path = Path(config.get("state_file", "data/state.json"))
    webhook_url = config["webhook_url"]

    state = load_state(state_path)

    if not inbox_dir.exists():
        print(f"No existe la carpeta '{inbox_dir}'.")
        return

    files = sorted(inbox_dir.glob("*.txt"))
    if not files:
        print("La carpeta inbox está vacía. No hay consultas para enviar.")
        return

    for file_path in files:
        query_id = file_path.stem
        existing = state.get(query_id)

        if existing and existing.get("status") in {"resolved", "needs_review"}:
            print(f"[{query_id}] Ya está en '{existing['status']}'. Se omite.")
            continue

        try:
            question = file_path.read_text(encoding="utf-8").strip()
        except Exception as exc:
            print(f"[{query_id}] Error al leer el archivo: {exc}")
            state[query_id] = build_error_record(query_id, f"Error de lectura: {exc}")
            save_state(state_path, state)
            continue

        if not question:
            print(f"[{query_id}] Consulta vacía. Se marca como 'error' sin enviar.")
            state[query_id] = build_error_record(query_id, "El archivo de consulta está vacío.")
            save_state(state_path, state)
            continue

        try:
            response = call_n8n(webhook_url, {"id": query_id, "question": question})
        except Exception as exc:
            print(f"[{query_id}] Falló la conexión o respuesta: {exc}")
            state[query_id] = build_error_record(query_id, f"Fallo de conexión: {exc}")
            save_state(state_path, state)
            continue

        if isinstance(response, dict) and response.get("status") == "error":
            reason = response.get("reason") or "Error técnico informado por n8n."
            state[query_id] = build_error_record(query_id, str(reason))
            save_state(state_path, state)
            print(f"[{query_id}] Error informado por n8n: {reason}")
            continue

        is_valid, error_msg = validate_response(response, query_id)
        if not is_valid:
            print(f"[{query_id}] Respuesta inválida: {error_msg}")
            state[query_id] = build_error_record(query_id, error_msg)
            save_state(state_path, state)
            continue

        state[query_id] = response
        save_state(state_path, state)
        print(f"[{query_id}] Guardada con estado '{response['status']}'.")


if __name__ == "__main__":
    config_file = Path("config.json") if Path("config.json").exists() else Path("config.example.json")
    try:
        cfg = load_config(config_file)
        process_inbox(cfg)
    except Exception as exc:
        print(f"Error al iniciar: {exc}", file=sys.stderr)
        sys.exit(1)
