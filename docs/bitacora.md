---

### Archivo 2: `docs/bitacora.md`

```markdown
# Bitácora del equipo

## Integrantes y acuerdos

### Equipo
- **Nombre del equipo:** *(Pendiente de definir en la próxima reunión)*
- **Integrantes:**
  - Joaquín Vila
  - Avril Cabrera
  - Sofía da Silva

### Responsabilidades iniciales
El reparto definitivo de liderazgo por módulo (procesador Python, workflow n8n/Gemini, y pruebas/documentación) se acordará en Discord antes de iniciar la implementación de la siguiente tarea. Independientemente del liderazgo por tarea, los tres integrantes participarán en el diseño, las pruebas y la comprensión completa del sistema de cara a la defensa oral.

### Acuerdos de coordinación y repositorio
- **Canal de comunicación:** Discord (coordinación diaria, dudas técnicas y acuerdos de revisión).
- **Repositorio Git:** `https://github.com/sosoph11/Sistema_consultas.git`
- **Flujo de trabajo y revisión entre pares:**
  - Trabajar cambios significativos en ramas separadas (o commits pequeños y descriptivos por tarea) antes de integrarlos a `main`.
  - Al menos un compañero revisa cada cambio antes de integrarlo, verificando cumplimiento del contrato de `especificacion_tecnica.md` y legibilidad.
  - Nunca subir claves de API, archivos `.env`, credenciales exportadas de n8n ni copias del volumen de Docker al repositorio.

### Protocolo acordado de uso de IA *(propuesto para confirmar por el equipo)*
1. **Transparencia:** registrar en cada sesión qué herramienta de IA se utilizó y para qué tarea concreta (análisis, redacción, código, prompt o diagnóstico).
2. **Verificación obligatoria:** no aceptar salidas de IA sin contrastarlas manualmente contra `especificacion_tecnica.md`, `knowledge/knowledge_base.md`, `criterios_evaluacion.md` y pruebas reales en el entorno local.
3. **Registro crítico:** documentar explícitamente en esta bitácora qué contenido generado con IA se aceptó, qué se corrigió y qué se descartó con su motivo.
4. **Comprensión compartida:** todo archivo incorporado al repositorio debe ser entendido y explicable por cualquiera de los tres integrantes.

---

## Registro de trabajo

### Sesión 1 — Análisis del problema y diseño inicial (Tarea 0)

- **Fecha y participantes:** *[Completar fecha exacta]* — Avril Cabrera, Sofía da Silva *(ajustar quienes participaron en esta sesión)*.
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
  - *Verificación pendiente/realizada:* contrastar cada regla de estado, los 6 campos del contrato, las 7 categorías, las 5 fuentes y la clasificación esperada de las 12 consultas directamente contra `especificacion_tecnica.md` y `knowledge_base.md` antes de hacer commit.
- **Material generado que se corrigió o descartó y motivo:**
  - *[Completar luego de la revisión del equipo en Discord: por ejemplo, ajustes al reparto de tareas, correcciones de redacción o decisiones que el equipo haya modificado respecto del borrador inicial].*
- **Próximos pasos y responsables:**
  - Confirmar en Discord el nombre del equipo, el reparto inicial de tareas y el protocolo de uso de IA, y subir `docs/diseno.md` y `docs/bitacora.md` al repositorio (`https://github.com/sosoph11/Sistema_consultas.git`) — *Responsables: todo el equipo*.
  - Iniciar la siguiente tarea: preparar y verificar el entorno local (Docker con n8n 2.46.5, Python 3.11+ y clave de Gemini API siguiendo `guia_de_inicio.md`) — *Responsable: a definir en Discord*.