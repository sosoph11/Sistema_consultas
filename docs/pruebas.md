```markdown
# Pruebas de integración y persistencia — Tarea 4

## Entorno de prueba
- **Procesador:** Python 3.11+ (`processor.py`) con codificación UTF-8.
- **Orquestación:** n8n 2.46.5 en Docker (`workflow.json` publicado en `POST http://localhost:5678/webhook/consultas`).
- **Modelo:** `gemini-3.5-flash-lite` sobre `knowledge_base.md` (solo lectura).
- **Archivo de estado:** JSON en UTF-8 indexado por `id` de consulta.

## Corrida 1 — Ejecución inicial con las 12 consultas del starter
- **Estado de la corrida:** Pendiente de ejecutar con n8n activo en Docker.
- **Recorrido verificado:** `archivo de consulta -> Python -> n8n -> Gemini -> Python -> estado guardado`.
- **Resumen de resultados (línea de base):**
  - `resolved`: [completar cantidad]
  - `needs_review`: [completar cantidad]
  - `error`: [completar cantidad]
- **Observaciones:** [anotar ejemplos relevantes, como `consulta_001` o `consulta_002`, y el estado general de las respuestas].

## Corrida 2 — Reejecución con el mismo inbox (persistencia y reintentos)
- **Estado de la corrida:** Pendiente de ejecutar con n8n activo en Docker.
- **Consultas `resolved` y `needs_review`:** [verificar que no se envían nuevas solicitudes a n8n ni se altera su resultado previo].
- **Consultas `error`:** [verificar que se vuelven a intentar y registrar su nuevo estado].

## Corrida 3 — Consulta nueva con identificador inédito
- **Estado de la corrida:** Pendiente de ejecutar con n8n activo en Docker.
- **ID de consulta nueva:** `[completar ID nuevo, por ejemplo consulta_013]`.
- **Comportamiento verificado:** [verificar que solo se envía a n8n la consulta con el ID nuevo sin repetir las consultas ya finalizadas; este caso puede reutilizarse luego en los casos adicionales de la tarea de probar y mejorar la solución].

## Incidencias detectadas y notas para el equipo
- [Anotar errores HTTP, cuotas, validaciones o problemas de entorno si aparecen al correr con n8n].