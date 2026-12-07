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

## Sesión — Implementación del procesador Python (Tarea 2)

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
  - Solicitar revisión entre pares del Pull Request #2 (`feat/procesador-python`) antes de fusionarlo a `main`.
  - Probar `processor.py` contra el workflow de n8n activo y verificar el comportamiento de `resolved`, `needs_review`, `error` y reejecuciones.





