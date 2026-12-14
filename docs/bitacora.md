### Equipo
- **Nombre del equipo:** (No se sabe)
- **Integrantes:**
  - Joaquín Vila
  - Avril Cabrera
  - Sofía da Silva

### Responsabilidades iniciales
El reparto de liderazgo por módulo (procesador Python, workflow n8n/Gemini, y pruebas/documentación) se acordará en Discord antes de iniciar la siguiente tarea. Independientemente del liderazgo por tarea, los tres integrantes participarán en el diseño, las pruebas y la comprensión completa del sistema de cara a la defensa oral.

### Acuerdos de coordinación y repositorio
- **Canal de comunicación:** Discord (se hará una coordinación diaria para plantear dudas técnicas y acuerdos de revisión).
- **Repositorio Git:** "https://github.com/sosoph11/Sistema_consultas"
- **Flujo de trabajo y revisión entre pares:**
  - Trabajar cambios significativos en ramas separadas antes de integrarlos a `main`.
  - Al menos un compañero revisa cada cambio antes de integrarlo, verificando cumplimiento del contrato de `especificacion_tecnica.md` y legibilidad.
  - Nunca subir claves de API, archivos `.env`, credenciales exportadas de n8n ni copias del volumen de Docker al repositorio.

### Protocolo acordado de uso de IA *(propuesto para confirmar por el equipo)*
1. **Transparencia:** registrar en cada sesión qué herramienta de IA se utilizó y para qué tarea concreta (análisis, redacción, código, prompt o diagnóstico).
2. **Verificación obligatoria:** no aceptar salidas de IA sin contrastarlas manualmente contra `especificacion_tecnica.md`, `knowledge/knowledge_base.md`, `criterios_evaluacion.md` y pruebas reales en el entorno local.
3. **Registro crítico:** documentar explícitamente en esta bitácora qué contenido generado con IA se aceptó, qué se corrigió y qué se descartó con su motivo.
4. **Comprensión compartida:** todo archivo incorporado al repositorio debe ser entendido y explicable por cualquiera de los tres integrantes.



## Registro de trabajo

### Sesión 1 — Análisis del problema y diseño inicial (Tarea 0)

- **Fecha y participantes:** 1/12 — Avril Cabrera, Sofía da Silva
- **Propósito de la sesión:** Analizar la consigna, `especificacion_tecnica.md`, `knowledge/knowledge_base.md`, las 12 consultas públicas de `inbox/` y `criterios_evaluacion.md`, y redactar el diseño inicial (`docs/diseno.md`) junto con la apertura de la bitácora (`docs/bitacora.md`).
- **Cambios realizados y evidencia asociada:**
  - Creación de `docs/diseno.md` a partir de `plantillas/diseno.md` con alcance, diagrama de recorrido, responsabilidades por componente, política de estados aplicada a ejemplos reales de `inbox/` y alternativas consideradas.
  - Creación de `docs/bitacora.md` a partir de `plantillas/bitacora.md` con integrantes, repositorio, canal de comunicación y protocolo inicial de trabajo y uso de IA.
- **Decisiones y motivos:**
  - Se fijó una separación estricta de responsabilidades: Python administra archivos, validación de contrato, estado técnico `error` y persistencia; n8n lee `knowledge_base.md` desde el volumen de solo lectura e integra Gemini; Gemini solo clasifica, fundamenta y decide `resolved` o `needs_review`.
  - Se decidió validar en Python todos los campos y restricciones del contrato (incluyendo la diferencia entre la categoría `horarios` y las 5 fuentes válidas) para proteger el archivo de estado ante salidas malformadas del modelo.
  - Se decidió derivar completas las consultas mixtas (`consulta_009`, `consulta_010`) y las ambiguas o sobre oferta futura no publicada (`consulta_011`, `consulta_012`), respetando la política de la especificación técnica.
  - Se descartó el uso de RAG o bases externas por estar fuera de alcance y no ser necesario dado el tamaño de `knowledge_base.md`.
- **Dificultades y cómo se investigaron:**
  - Se identificó un matiz importante al cruzar `especificacion_tecnica.md` con `knowledge_base.md`: `horarios` es una categoría válida, pero no un ID de fuente válido (la fuente correcta es `calendario`). Se documentó en `docs/diseno.md` para evitar errores posteriores en el prompt y en la validación de Python.
  - También se revisó cuidadosamente la diferencia entre una negación explícita institucional (`resolved`, como gratuidad o ausencia de sede presencial) y la falta de información publicada sobre disponibilidad futura (`needs_review`, como cursos presenciales en enero de 2027).
- **Uso de IA o ayuda externa y cómo se verificó:**
  - Se utilizó un asistente de IA para estructurar el borrador inicial de `docs/diseno.md` y `docs/bitacora.md` a partir de los documentos oficiales del starter (`especificacion_tecnica.md`, `knowledge_base.md`, `inbox/consulta_*.txt`, `criterios_evaluacion.md` y `plantillas/`).

- **Próximos pasos y responsables:**
  - Confirmar en Discord el nombre del equipo, el reparto inicial de tareas y el protocolo de uso de IA, y subir `docs/diseno.md` y `docs/bitacora.md` al repositorio (`https://github.com/sosoph11/Sistema_consultas.git`) — *Responsables: todo el equipo*.
  - Iniciar la siguiente tarea: preparar y verificar el entorno local (Docker con n8n 2.46.5, Python 3.11+ y clave de Gemini API siguiendo `guia_de_inicio.md`)




### Sesión 2 — Preparación y verificación del entorno local y estrategia de ramas (Tarea 1)

- **Fecha y participantes:** 05/12 — Todo el equipo.
- **Propósito de la sesión:** Preparar y verificar el entorno local con Python, Docker Compose, n8n 2.46.5, credencial de Google Gemini y acceso a `knowledge_base.md` dentro del contenedor, además de definir la estructura de ramas en GitHub para organizar el trabajo en equipo.
- **Cambios realizados y evidencia asociada:**
  - Verificación de Python local: `python --version` → `Python 3.13.17` (cumple requisito ≥ 3.11).
  - Inicio del servicio con `docker compose up -d --wait` y verificación con `docker compose ps`: contenedor `sistema_consultas-n8n-1` en estado `healthy` expuesto en `127.0.0.1:5678`.
  - Verificación de versión de n8n: `docker compose exec n8n n8n --version` → `2.46.5`.
  - Verificación del montaje en solo lectura: `docker compose exec n8n ls -l /files/knowledge/knowledge_base.md` → disponible (`3020` bytes).
  - Creación de la cuenta local en `http://localhost:5678` y alta de la credencial de Google Gemini API (proyecto en capa gratuita, sin claves guardadas en el repositorio).
  - Actualización de `docs/bitacora.md` incorporando esta sesión y la estrategia de ramas/PRs para el equipo (subida en la rama `tarea-1-entorno`).
- **Decisiones y motivos:**
  - Se conservó `compose.yaml` del starter sin cambios para respetar la versión fijada (`2.46.5`), el puerto `5678` y el montaje de solo lectura en `/files/knowledge`.
  - Se acordó detener el entorno con `docker compose stop` (evitando `docker compose down -v`) para conservar cuenta local, credenciales y workflows.
  - Se adoptó un flujo de trabajo con ramas por bloque (`tarea-1-entorno`, `feature/procesador-python`, `feature/workflow-n8n`, `feature/pruebas`, `docs/entrega`) y Pull Requests hacia `main` para ordenar el trabajo en paralelo de los tres integrantes y minimizar conflictos.
  - Se aclaró que cada integrante creará su propia cuenta local de n8n y cargará su propia API key gratuita de Gemini en su equipo, compartiendo únicamente el repositorio (y más adelante `workflow.json` sin credenciales).
- **Dificultades y cómo se investigaron:**
  - Durante el alta de la API key en Google AI Studio y la credencial en n8n surgieron dudas sobre la selección de proyecto y el campo opcional `Allowed HTTP Request Domains`; se utilizó un proyecto en capa gratuita sin facturación y se mantuvieron los valores por defecto en n8n.
- **Uso de IA o ayuda externa y cómo se verificó:**
  - Se utilizó un asistente de IA para guiarse paso a paso con Docker Compose en Windows, la configuración de la credencial de Gemini en n8n.


- **Próximos pasos y responsables:**
  - Abrir el Pull Request de `tarea-1-entorno` hacia `main` para revisión en equipo y coordinar por Discord la réplica del entorno en las computadoras de Joaquín y Avril — *Responsables: todo el equipo*.
  - Confirmar en Discord la asignación de las ramas `feature/workflow-n8n` y `feature/procesador-python` para iniciar la Tarea 2 — *Responsables: todo el equipo*.


### Sesión 3 — Implementación del procesador Python (Tarea 2)

- **Fecha y participantes:** 7/12/2026 — Todo el equipo
- **Propósito de la sesión:** Implementar `processor.py` para leer consultas desde `inbox/`, validar la estructura de respuestas según el contrato JSON, persistir los estados por identificador (`resolved`, `needs_review`, `error`), contemplar casos borde y documentar la ejecución en `README.md`.
- **Cambios realizados y evidencia asociada:**
  - Creación de `processor.py` usando la biblioteca estándar de Python y `call_n8n` desde `http_client.py`, con lectura en UTF-8, omisión de `resolved` y `needs_review`, reintento de `error`, validación de campos/tipos/coherencia/fuentes y manejo de casos borde (`inbox` vacío, consulta vacía, fallos de conexión/respuesta y archivo de estado corrupto).
  - Documentación de la configuración y ejecución de `processor.py` en `README.md`.
  - Apertura del Pull Request #2 desde la rama `feat/procesador-python` hacia `main` para revisión entre pares.
- **Decisiones y motivos:**
  - Se validó en Python el contrato de respuesta y se restringieron las fuentes a `institucion`, `cursos`, `inscripciones`, `calendario` y `certificaciones` (tratando `horarios` solo como categoría, no como fuente).
  - Ante un archivo de estado corrupto, se decidió informar el error y detener la ejecución sin sobrescribirlo para proteger los datos existentes.
  - Se guardó el estado tras cada consulta procesada para conservar avances ante fallos.
- **Dificultades y cómo se investigaron:**
  - En Windows el comando `python` no respondía al inicio y se verificó la instalación usando `py --version` (`Python 3.15.2`) y `py -m py_compile processor.py`.
  - Al ejecutar `py processor.py`, se obtuvo `[WinError 10061]` porque no había un servicio escuchando en el webhook local (`http://127.0.0.1:5678/webhook/consultas`), confirmando que el procesador registra el error de conexión sin romperse.
- **Uso de IA o ayuda externa y cómo se verificó:**
  - Se utilizó asistencia de IA para corregir errores en la sintaxis del borrador de `processor.py`.
  - Se revisó manualmente `http_client.py` para confirmar la firma de `call_n8n` y la excepción `WebhookError`, se comprobó la sintaxis con `py_compile` y se contrastaron los requisitos frente a la consigna y `docs/diseno.md`.
- **Próximos pasos y responsables:**
  - Solicitar revisión entre pares del Pull Request #3 (`feat/procesador-python`) antes de fusionarlo a `main`.
  - Probar `processor.py` contra el workflow de n8n activo y verificar el comportamiento de `resolved`, `needs_review`, `error` y reejecuciones.


### Sesión 4 — Construcción del workflow de consultas en n8n y Gemini (Tarea 3)

- **Fecha y participantes:** 7/12/2026 —  Todo el equipo
- **Propósito de la sesión:** Construir desde cero el workflow de n8n que lee `knowledge_base.md`, consulta a Gemini aplicando la política de respuesta y el contrato JSON oficial, probar casos `resolved` y `needs_review`, publicar el endpoint de producción, exportar `workflow.json` y documentar las decisiones en `docs/diseno.md`.
- **Cambios realizados y evidencia asociada:**
  - Creación y publicación del workflow de 6 nodos en n8n (`Webhook` → `Read/Write Files from Disk` → `Extract from File` → `Google Gemini` → `Code in JavaScript` → `Respond to Webhook`) y exportación en `workflow.json` (sin credenciales).
  - Prueba individual de `consulta_001` (*"¿Cómo puedo contactar al área administrativa?"*) tanto en URL de prueba como en URL de producción (`POST http://localhost:5678/webhook/consultas`), devolviendo `status: "resolved"`, `category: "institucion"`, `reason: null` y `sources: ["institucion"]`.
  - Prueba y refinamiento del prompt con `consulta_002` (*"¿Habrá cursos presenciales en enero?"*): pasó de `resolved` (v1) a `needs_review` (v2) con `answer: null`, motivo claro y `sources: ["cursos", "calendario"]`.
  - Actualización de `docs/diseno.md` con la arquitectura del workflow y las decisiones del prompt.
- **Decisiones y motivos:**
  - Se activó `Output Content as JSON` en Gemini y se añadió un nodo `Code in JavaScript` para normalizar el contrato (preservar `id`, eliminar fuentes duplicadas, garantizar `null` en `answer`/`reason` y devolver `status: "error"` si el parseo falla).
  - Se sustituyó `gemini-2.5-flash-lite` por `gemini-3.5-flash-lite` ante la baja del modelo para cuentas nuevas, registrando el aviso al mentor.
- **Dificultades y cómo se investigaron:**
  - Al ejecutar las pruebas iniciales antes de agregar `Respond to Webhook`, n8n devolvió `No Respond to Webhook node found in the workflow`; se completó la cadena de nodos antes de reintentar.
  - La API de Gemini devolvió 404 para `models/gemini-2.5-flash-lite` (*"is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite"*); se verificó el cambio a `models/gemini-3.5-flash-lite` y el nodo respondió correctamente.
  - En la primera prueba de `consulta_002`, el modelo confundió la ausencia de fechas anunciadas con una negación explícita; se revisó `knowledge_base.md` y se ajustó la regla 5 del prompt.
  - Al contrastar el contrato oficial de la Tarea 3 con `processor.py` en `main`, se detectó que `processor.py` todavía no incluye las categorías `calendario` y `fuera_de_alcance`, exige texto en `answer`/`reason` en lugar de `null` según estado, y no valida fuentes duplicadas.
- **Uso de IA o ayuda externa y cómo se verificó:**
  - Se utilizó un asistente de IA para estructurar el workflow en n8n, redactar y refinar el prompt.
  - Se verificó cada etapa ejecutando peticiones reales con `curl` contra los endpoints de prueba y producción y contrastando las salidas JSON frente a `knowledge_base.md` y el contrato de la consigna.
- **Próximos pasos y responsables:**
  - Abrir el Pull Request de `feature/workflow-n8n` hacia `main` para revisión de Avril y Joaquín.
  - Ajustar las validaciones de `processor.py` al contrato oficial (`null` en `answer`/`reason`, 7 categorías y fuentes sin duplicados) antes de ejecutar el inbox completo e iniciar la Tarea 4 (integración y pruebas).

### Sesión 5 — Preparación de integración y documentación de la Tarea 4

- **Fecha y participantes:** 10/12/2026 — (avance individual en entorno local)
- **Propósito de la sesión:** Alinear `processor.py` con el contrato oficial definido en la Tarea 3 (`workflow.json` y `docs/diseno.md`), redactar las instrucciones de ejecución en `README.md` y preparar la plantilla de pruebas y persistencia en `docs/pruebas.md` para la Tarea 4.
- **Cambios realizados y evidencia asociada:**
  - Actualización de `processor.py` para aceptar las 7 categorías (`institucion`, `cursos`, `inscripciones`, `horarios`, `calendario`, `certificaciones`, `fuera_de_alcance`), validar `sources` sin duplicados sobre las 5 fuentes permitidas y admitir `null` en `answer` o `reason` según el `status` (`resolved` o `needs_review`), comprobando la sintaxis con `py_compile`.
  - Redacción de instrucciones de conexión y ejecución en `README.md` y creación del borrador de `docs/pruebas.md` con las secciones de las corridas (12 consultas iniciales, reejecución con el mismo inbox y consulta nueva con ID inédito).
- **Decisiones y motivos:**
  - Se adelantó en local la adaptación de `processor.py` y la estructura documental para dejar listo el trabajo previo a la ejecución completa contra el webhook de producción (`POST http://localhost:5678/webhook/consultas`).
- **Dificultades y cómo se investigaron:**
  - Docker no corrió en la computadora local al iniciar el trabajo de la sesión; se resolvió avanzando en el código Python y la documentación y coordinando la ejecución con n8n en Docker con el equipo para completar los resultados reales en `docs/pruebas.md`.
- **Uso de IA o ayuda externa y cómo se verificó:**
  - Se utilizó asistencia de IA para corroborar la correcta sintaxis del código.
  - Se verificó la sintaxis de `processor.py` mediante `py_compile` y se contrastaron los campos y reglas frente a la consigna y `docs/diseno.md`; queda pendiente la verificación en ejecución real contra n8n activo en Docker.
- **Próximos pasos y responsables:**
  - Ejecutar el procesador apuntando al webhook de producción con n8n activo en Docker, completar los resultados reales de las 3 corridas en `docs/pruebas.md` y abrir el Pull Request hacia `main` para revisión del equipo.

### Sesión 6 — Integración y pruebas locales (Tarea 4)

- **Fecha y participantes:** 13/12/2026 — Joaquín Vila.
- **Propósito:** Comprobar el recorrido de las consultas, la persistencia y el manejo de errores sin modificar GitHub.
- **Cambios y evidencia:** Se preparó una copia de la rama `feat/integracion-tarea-4` en el commit `af91d55`. En su `processor.py` se restauró el retorno de éxito del validador y se agregaron comprobaciones de tipo para `status` y `category`. Se importó y publicó el workflow en n8n local; Joaquín configuró su credencial de Gemini sin incorporarla al repositorio. Las salidas y comparaciones se describen en `docs/pruebas.md`.
- **Resultados:** La primera corrida de las 12 consultas produjo 7 `resolved`, 4 `needs_review` y un error HTTP 500 en la 002. En la segunda se omitieron las 11 finalizadas y la 002 se resolvió al reintentarse: 8 `resolved` y 4 `needs_review` finales, acordes con los estados esperados. En la tercera se procesó solo una consulta 013 nueva, con respuesta correcta de seis semanas, conservando iguales los 12 registros anteriores.
- **Dificultades y decisiones:** Los registros de n8n mostraron un HTTP 503 durante las pruebas, compatible con una indisponibilidad transitoria, sin confirmar que corresponda al 500 de la 002. Se conservaron los resultados reales y se documentaron por separado las pruebas simuladas. Se señaló para revisión la ambigüedad de «experiencia» en la consulta 007 y sus fuentes.
- **Verificación:** Se contrastaron las respuestas con la base ficticia y se verificaron casos aislados de validación, errores, persistencia y continuación tras una respuesta malformada. La comparación antes/después completa requerida para la Tarea 5 sigue pendiente.
- **Próximos pasos:** Revisar con el equipo los cambios y resultados locales, validar la observación sobre la consulta 007 y decidir cómo incorporar las correcciones y la evidencia a la rama compartida mediante el flujo acordado. No se hizo commit, push ni modificación en GitHub durante esta sesión.

### Sesión 7 — Cobertura adicional y preparación de la entrega

- **Fecha y participantes:** 13/12/2026 — Joaquín Vila.
- **Propósito y evidencia:** Se contrastaron los criterios de evaluación con la copia local; se añadieron la sección de uso responsable en `docs/diseno.md`, tres casos adicionales y la comparación de integración en `docs/pruebas.md`, y un borrador de demostración en `presentacion/README.md`. Se actualizó el README. La consulta adicional sobre duración se ejecutó por Python; las otras dos, directamente por webhook.
- **Resultados y dificultad:** El modelo resolvió correctamente la duración y la pregunta por certificación internacional, pero devolvió `resolved` ante una consulta sobre asesoramiento migratorio, cuando la política exige `needs_review` por estar fuera de alcance. Se conserva el fallo en la evidencia. Una copia limpia de `af91d55` se detuvo en la primera respuesta válida por la falta de retorno; no completó las 12 consultas. La copia con el retorno corregido había terminado las 12 con un reintento. Las corridas no son simultáneas ni permiten comparar la calidad semántica de todo el conjunto antes y después.
- **Decisiones y límites:** No se modificó el prompt ni el workflow para ocultar el fallo. Se requiere acordar y evaluar una mejora con el conjunto completo y los casos adicionales. La protección de claves, el alcance de la revisión humana y los riesgos de usar datos reales se explican en el diseño; las propuestas pendientes no se presentan como implementadas.
- **Próximos pasos:** Joaquín y el equipo deben revisar las pruebas y borradores y poder explicarlos. Quedan pendientes la mejora y regresión de clasificación, revisión humana de la documentación y preparación de la defensa. No se modificó GitHub.

### Sesión 8 — Mejora y regresión del workflow

- **Fecha y participantes:** 13/12/2026 — Joaquín Vila.
- **Problema y cambio:** El prompt original podía tratar una negación explícita de un servicio fuera de alcance como respuesta definitiva. Se prepararon dos copias separadas en n8n local: la primera prioriza derivar temas fuera de alcance; la segunda agrega que la ausencia de información no resuelve una consulta sobre disponibilidad futura. No se alteró el workflow original durante las pruebas.
- **Resultados:** La primera versión derivó correctamente asesoramiento migratorio, pero produjo una regresión en la consulta 011. La segunda obtuvo 8 `resolved` y 4 `needs_review` en las 12 consultas y el estado esperado en tres adicionales. Se documentaron ambos resultados en `docs/pruebas.md`. La 007 requiere juicio humano sobre la precisión de «experiencia». Una corrida no garantiza consistencia futura.
- **Pendientes:** Revisar la propuesta sin credencial, repetir con otras formulaciones si el tiempo permite, decidir su incorporación y preparar la defensa. No se hicieron cambios en GitHub durante esta sesión.


