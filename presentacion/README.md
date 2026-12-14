# Presentación y demostración — Equipo JAS

**Integrantes:** Joaquín Vila, Avril Cabrera y Sofía da Silva  
**Proyecto:** Sistema inteligente de gestión de consultas — Centro Horizonte

*(Enlace a diapositivas de apoyo: se agregará aquí antes de la defensa).*

---

## 1. El problema y nuestro alcance

El Centro Horizonte recibe consultas administrativas y académicas sobre cursos, inscripciones, horarios, calendario y certificaciones. Con este prototipo buscamos procesar lotes de consultas en texto plano respondiendo únicamente lo que está confirmado en la documentación oficial (`knowledge/knowledge_base.md`) y derivando a una persona cualquier caso ambiguo, incompleto, no publicado o fuera de alcance.

El sistema trabaja de forma local y con datos ficticios: no utiliza bases de datos externas, ni RAG, ni envía correos automáticos. Todas las decisiones quedan registradas en `data/state.json`.

## 2. Nuestra solución y el recorrido de una consulta


```text
inbox/consulta_*.txt → processor.py (+ http_client.py) → n8n Webhook (/consultas)
→ knowledge_base.md (solo lectura) → Gemini (gemini-3.5-flash-lite)
→ normalización JS → validación en Python → data/state.json (→ reporte.py)
```

- **Python (`processor.py`):** lee `inbox/*.txt` en UTF-8, omite las consultas ya finalizadas (`resolved` o `needs_review`), reintenta las que están en `error`, valida el contrato JSON de 6 campos y detiene la ejecución sin sobrescribir nada si `data/state.json` está dañado. Además, sumamos `reporte.py` (solo lectura) para ver en consola un resumen ordenado y la bandeja de revisión humana.
- **n8n (`workflow.json` en Docker `2.46.5`):** lee `knowledge_base.md` montado en modo solo lectura, arma el prompt para Gemini, normaliza el JSON en un nodo JavaScript y devuelve la respuesta por webhook.
- **Política de estados que aplicamos:**
  - `resolved`: todas las partes de la consulta tienen respaldo explícito en la documentación (`answer` con texto, `reason: null`, al menos una fuente válida).
  - `needs_review`: falta información publicada, la pregunta es ambigua, alguna parte no puede responderse o está fuera de alcance (`answer: null`, `reason` explicando el motivo). El sistema registra la derivación, sin enviar notificaciones automáticas a una persona.
  - `error`: fallo técnico (conexión, HTTP, archivo vacío o respuesta fuera de contrato) registrado por Python sin perder los resultados anteriores y reintentable en otra corrida.

## 3. Decisiones principales que tomamos

- **Separación de responsabilidades:** dejamos en Python el manejo de archivos, la persistencia, la validación de contrato y los errores técnicos; en n8n la lectura del documento y la normalización del JSON; y en Gemini únicamente el análisis y la clasificación contra la base oficial.
- **Documento completo sin RAG:** como `knowledge_base.md` tiene 5 secciones (~3 KB), decidimos enviarlo entero en el prompt para evitar recortes erróneos y mantener el alcance simple.
- **Diferencia entre categorías y fuentes:** manejamos 7 categorías (`institucion`, `cursos`, `inscripciones`, `horarios`, `calendario`, `certificaciones`, `fuera_de_alcance`), pero solo 5 fuentes válidas sin duplicados (`horarios` y `fuera_de_alcance` nunca se aceptan en `sources`).
- **Cambio de modelo de Gemini:** al probar `gemini-2.5-flash-lite` recibimos un error HTTP 404 para cuentas nuevas y la propia API indicó usar `gemini-3.5-flash-lite`; adoptamos ese modelo y avisamos al mentor.
- **Protección de credenciales y datos:** no subimos claves, `.env` ni credenciales de n8n al repositorio, y montamos `knowledge/` en modo solo lectura (`:ro`).

## 4. Resultados de nuestras pruebas, mejora y límites

- **12 consultas públicas:** en nuestra primera corrida obtuvimos 7 `resolved`, 4 `needs_review` y 1 error HTTP 500 en `consulta_002`. Al volver a ejecutar, se omitieron las 11 terminadas y `consulta_002` se recuperó a `resolved` (**8 `resolved` y 4 `needs_review` finales**). Al sumar `consulta_013`, se procesó solo esa sin alterar las 12 anteriores.
- **Diagnóstico y mejora del prompt:** en los 3 casos propios que agregamos, `extra_002` (*«¿Ofrecen asesoramiento migratorio?»*) salió erróneamente como `resolved` con el workflow original.
  - Probamos una **versión 1** del prompt que corrigió `extra_002`, pero provocó una **regresión en `consulta_011`** (pasó a `resolved` cuando debía derivarse).
  - Ajustamos a una **versión 2** (que conservamos e integramos en `workflow.json` en `main` mediante el PR #5), logrando **12/12 consultas públicas y 3/3 casos adicionales** con el estado esperado.
- **Pruebas técnicas:** verificamos tanto en pruebas aisladas como en entorno real en Windows desde una copia limpia los casos de archivo vacío, respuesta fuera de contrato, caída y recuperación de Docker, y `data/state.json` corrupto sin sobrescritura. El detalle completo está en [`docs/pruebas.md`](../docs/pruebas.md).
- **Límites que reconocemos:** las respuestas de Gemini pueden variar entre ejecuciones; `needs_review` no envía correos ni alertas automáticas; y en `consulta_007` la palabra «experiencia» queda abierta a revisión humana.

## 5. Instrucciones para nuestra demostración en vivo

Para la demostración utilizamos un entorno y archivo de estado separados para no modificar ejecuciones previas. Antes de iniciar verificamos que Docker y n8n estén activos, con `workflow.json` publicado y la credencial local configurada (sin mostrar claves ni la pantalla de credenciales en ningún momento).

1. **Consulta resuelta (`resolved`):** ejecutamos `py processor.py` y mostramos el resultado de una consulta resoluble (por ejemplo `consulta_001` o `consulta_004`), verificando `status: "resolved"`, la respuesta respaldada en `knowledge_base.md`, `reason: null` y sus `sources`.
2. **Consulta derivada (`needs_review`) y resumen:** mostramos un caso derivado (por ejemplo `consulta_011` sobre enero de 2027 o `consulta_012` ambigua), destacando `answer: null`, la explicación en `reason` y sus fuentes. Luego corremos `py reporte.py` para mostrar en consola el resumen de estados y la bandeja de revisión humana.
3. **Persistencia sin reprocesamiento:** volvemos a ejecutar `py processor.py` para comprobar en consola que las consultas ya finalizadas se omiten sin volver a llamar a Gemini.
4. **Fallo técnico y recuperación (`error` → `resolved`):** en el entorno de demostración agregamos una consulta con un identificador nuevo, detenemos n8n con `docker compose stop` (o usamos una URL local sin servicio) y corremos `py processor.py` para mostrar que se guarda como `error` conservando los registros anteriores. Finalmente levantamos n8n con `docker compose up -d --wait` y reejecutamos para mostrar que solo se reintenta el `error` y pasa a `resolved`.