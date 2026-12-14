# Pruebas de integración, persistencia y mejora

## Entorno y alcance

Pruebas principales ejecutadas el 13/12/2026 sobre la rama `feat/integracion-tarea-4` (`af91d55` con correcciones de validación integradas luego en `main` mediante el Pull Request #5, commit `a800323`). Entorno: Python 3.12 (y verificación independiente posterior en Windows con Python 3.13/3.15), n8n 2.46.5 en Docker, workflow publicado en `http://127.0.0.1:5678/webhook/consultas` y modelo configurado `gemini-3.5-flash-lite`. La base institucional y las consultas son ficticias. Las peticiones al modelo salen a Google; no se registran claves.

Se ejecutó `processor.py` desde la raíz del repositorio. El estado de las dos primeras corridas quedó en `data/state.json` local; para la tercera se copió a `prueba-incremental/state.json`. Los estados esperados se definieron antes de ejecutar a partir de `knowledge/knowledge_base.md`, `especificacion_tecnica.md` y `docs/diseno.md`.

## Corrida 1 — Las 12 consultas originales (línea de base)

Resultado inicial: 7 `resolved`, 4 `needs_review` y 1 error técnico (`consulta_002`, HTTP 500). Las otras 11 respuestas y sus fuentes se contrastaron con la base. El error se reintentó en la segunda corrida; la tabla distingue el resultado inicial del definitivo.

| ID | Contenido esperado | Estado esperado | Resultado final observado y fuentes |
|---|---|---|---|
| 001 | No requiere conocimientos previos de programación | `resolved` | `resolved`; `cursos` |
| 002 | Martes y jueves, 19:00–21:00, Uruguay | `resolved` | `resolved` al reintentar; `calendario`. Primera corrida: HTTP 500 |
| 003 | Edad mínima 16 años, correo y datos del formulario | `resolved` | `resolved`; `inscripciones` |
| 004 | Programación Inicial es gratuito | `resolved` | `resolved`; `cursos` |
| 005 | 80 % de actividades y proyecto; PDF en dos semanas | `resolved` | `resolved`; `certificaciones` |
| 006 | Atención por correo institucional | `resolved` | `resolved`; `institucion` |
| 007 | Sin experiencia previa y horario publicado | `resolved` | `resolved`; `cursos`, `inscripciones`, `calendario` |
| 008 | Gratis y constancia bajo condiciones | `resolved` | `resolved`; `cursos`, `certificaciones` |
| 009 | Falta información sobre cursos presenciales futuros | `needs_review` | `needs_review`; `cursos`, `calendario`, `inscripciones` |
| 010 | No hay información publicada sobre cuotas | `needs_review` | `needs_review`; `inscripciones` |
| 011 | No se confirma oferta presencial en enero | `needs_review` | `needs_review`; `cursos`, `calendario` |
| 012 | «El curso» es ambiguo | `needs_review` | `needs_review`; `cursos` |

### Contrato JSON vs. calidad del contenido

- **Contrato JSON (formato):** tras reintentar `consulta_002`, las 12/12 consultas cumplieron el formato exigido (los 6 campos, tipos correctos, `null` donde corresponde, categorías permitidas y `sources` sin duplicados sobre las 5 fuentes válidas).
- **Calidad del contenido (sentido y derivaciones):** se obtuvieron 8 `resolved` y 4 `needs_review`, coincidiendo con los estados esperados. En `consulta_007`, la pregunta dice «experiencia» sin aclarar si habla de programación o experiencia laboral, y la respuesta cita también `inscripciones`. Al revisar el PR #5 en equipo se acordó mantener `resolved` como válido y dejar esta observación anotada como límite conocido.

## Corrida 2 — Persistencia y reintentos

Al ejecutar nuevamente con el mismo inbox y estado, se omitieron las 11 consultas finalizadas y se reintentó `consulta_002`, que pasó de `error` a `resolved`. Se observaron los mensajes de omisión y guardado. El estado final conservó las 12 consultas. No se instrumentó un contador de solicitudes en esta corrida real.

## Corrida 3 — Consulta nueva

Sobre una copia del estado final y de los 12 archivos de entrada, se agregó `consulta_013`: «¿Cuántas semanas dura Herramientas Digitales?». Se esperaba `resolved` con seis semanas. Se observó ese contenido, con fuente `cursos`. Las 12 anteriores se omitieron y sus registros se compararon antes y después: permanecieron iguales.

## Errores y validación aislada

Las siguientes pruebas usaron directorios temporales y un cliente simulado, sin llamar a Gemini:

| Condición | Resultado observado |
|---|---|
| Archivo vacío | Se guarda `error` sin llamar al webhook |
| Falla simulada de conexión | Se guarda `error` |
| Respuesta con ID incorrecto | Se guarda `error` |
| `status` como lista o `category` como diccionario | Se guarda `error`; una consulta válida posterior se procesa |
| `status` y `category` como lista, diccionario, `null`, número o booleano | El validador rechaza cada caso sin lanzar excepción |
| Respuestas válidas `resolved` y `needs_review` | Aceptadas |
| Fuentes duplicadas | Rechazadas |
| Estado corrupto | Informa el error y no sobrescribe el archivo |

En la rama sin corregir (`af91d55`), una respuesta válida devolvía `None` por falta de retorno de éxito y detenía la ejecución; tras restaurar `return True, ""`, los ejemplos válidos pasaron. También se verificó que un `status` con lista lanzaba `TypeError`; las comprobaciones de tipo agregadas lo convierten en un error controlado.

## Verificación independiente en Windows (cierre)

Además de las pruebas simuladas anteriores, el 13/12/2026 Sofía da Silva probó los escenarios técnicos principales en Windows contra Docker y archivos reales:

- **12 consultas públicas desde copia limpia (tras fusionar PR #5):** `py processor.py` devolvió 8 `resolved`, 4 `needs_review` y 0 `error` (resumido también con `py reporte.py`). Al correrlo otra vez, omitió las 12 consultas ya finalizadas.
- **Archivo vacío real (`consulta_vacia.txt`):** el programa imprimió `Consulta vacía. Se marca como 'error' sin enviar.` y guardó `error` sin contactar a n8n.
- **Corte real de Docker y recuperación:** al apagar n8n con `docker compose stop` y agregar una consulta nueva (`consulta_016.txt`), el procesador registró `error` (`[WinError 10061]`) conservando los registros anteriores. Al prender n8n con `docker compose up -d --wait` y ejecutar nuevamente, omitió las finalizadas y recuperó `consulta_016` a `resolved`.
- **Archivo `data/state.json` corrupto real:** tras hacer un respaldo y escribir `{json roto`, `py processor.py` mostró el error `[ERROR] El archivo de estado 'data\state.json' está dañado`, se detuvo con error y dejó el archivo intacto sin sobrescribirlo.

## Incidencias y límites

- La primera ejecución de `consulta_002` devolvió HTTP 500; n8n registró durante las pruebas un HTTP 503 de servicio no disponible. Es compatible con una falla transitoria, pero no se verificó la correspondencia exacta. El reintento en la segunda corrida funcionó.
- Las respuestas de Gemini pueden variar entre ejecuciones; lo observado en estas corridas no garantiza que acierte en cualquier pregunta nueva.
- Las correcciones del procesador y la versión 2 del workflow descritas abajo ya fueron revisadas por el equipo e incorporadas en `main` mediante el Pull Request #5 (`a800323`).

## Tres consultas adicionales

Los resultados esperados se definieron antes de ejecutar según la especificación y la base. La primera se probó con Python y las otras dos directamente contra el webhook (por eso esas dos no prueban persistencia en Python).

| Caso | Consulta | Esperado | Observado (workflow original) | Evaluación |
|---|---|---|---|---|
| `consulta_013` | ¿Cuántas semanas dura Herramientas Digitales? | `resolved`, seis semanas, fuente `cursos` | `resolved`, seis semanas, `cursos` | Correcto |
| `extra_002` | ¿Ofrecen asesoramiento migratorio? | `needs_review`: tema fuera de alcance, según la política | `resolved`, indica que no se ofrece; categoría `fuera_de_alcance`, fuente `institucion` | **Incorrecto** según la política de derivación |
| `extra_003` | ¿Ofrecen certificación internacional? | `resolved`: negación institucional explícita, fuente `certificaciones` | `resolved`, no se ofrece; `certificaciones` | Correcto |

En `extra_002`, el modelo dio más peso a la negación explícita que a la regla que obliga a derivar temas fuera de alcance. Se dejó registrado este fallo como línea de base para diseñar y probar una mejora del prompt.

## Comparación de la corrección del procesador

Se comparó una copia limpia de `af91d55` (sin la corrección de retorno) frente a la versión corregida usando las 12 consultas públicas, estado vacío y el mismo webhook local. Sin el retorno de éxito, al recibir la primera respuesta válida el programa falló con `cannot unpack non-iterable NoneType object` y no guardó resultados. Con la corrección, completó las 12 consultas (11 en la primera corrida y `consulta_002` en el reintento).

| Versión | Conjunto intentado | Observación |
|---|---|---|
| Rama `af91d55`, sin retorno de éxito | 12 originales | Se detuvo en la primera respuesta válida; 0 resultados finales guardados |
| Versión corregida (integrada en `main`) | 12 originales | Primera corrida: 11 finalizadas y 1 error; reintento: 12 finalizadas |

Esta comparación comprueba que se destrabó la integración en Python; la mejora en las respuestas de Gemini se evalúa a continuación.

## Mejora del prompt y comparación antes/después

A partir del fallo en `extra_002`, se probaron dos ajustes del prompt en workflows separados, sin sobrescribir el original durante las pruebas:

- **Versión 1 de prueba:** dio prioridad a derivar temas fuera de alcance. Corrigió `extra_002` (`needs_review`), pero al volver a correr las 12 consultas públicas provocó una **regresión en `consulta_011`**, que pasó erróneamente a `resolved` (9 `resolved`, 3 `needs_review`).
- **Versión 2 de prueba:** mantuvo la prioridad para `fuera_de_alcance` y agregó explícitamente en la regla 5 que decir que no hay información publicada ni fechas anunciadas no resuelve una pregunta sobre disponibilidad futura (`needs_review` y `answer: null`).

| Caso | Workflow original (línea de base) | Versión 1 de prueba | Versión 2 de prueba (final) | Esperado |
|---|---|---|---|---|
| 001–008 | `resolved` (002 al reintentar) | `resolved` | `resolved` | `resolved` |
| 009–010 | `needs_review` | `needs_review` | `needs_review` | `needs_review` |
| 011 | `needs_review` | `resolved` (**regresión**) | `needs_review` | `needs_review` |
| 012 | `needs_review` | `needs_review` | `needs_review` | `needs_review` |
| Asesoramiento migratorio (`extra_002`) | `resolved` (**incorrecto**) | `needs_review` | `needs_review` | `needs_review` |
| Duración de Herramientas Digitales (`consulta_013`) | `resolved`, seis semanas | No repetida | `resolved`, seis semanas | `resolved`, seis semanas |
| Certificación internacional (`extra_003`) | `resolved`, no se ofrece | No repetida | `resolved`, no se ofrece | `resolved`, no se ofrece |

**Decisión tomada:** se **descartó la versión 1** por la regresión en `consulta_011` y **se conservó la versión 2**, que ya quedó integrada en `workflow.json` en `main` (sin credenciales, Pull Request #5), porque resolvió el fallo de `extra_002`, recuperó los 12/12 estados esperados en las consultas públicas y aprobó los 3 casos adicionales.

**Límites observados:** en la versión 2, `consulta_007` respondió que no se pide experiencia laboral previa (aunque la pregunta es ambigua y no aclara si habla de programación o trabajo); por eso sigue anotada como observación para revisión humana. Además, como las respuestas de Gemini pueden variar y las corridas se hicieron en momentos distintos, una sola corrida no garantiza que el comportamiento sea siempre idéntico.

## Cómo reproducir las pruebas

1. Iniciá n8n con `docker compose up -d --wait`, abrí `http://localhost:5678`, importá `workflow.json`, elegí tu clave local de Google Gemini en *Message a model* y publicá el workflow.
2. Desde una copia limpia (sin `data/state.json`), corré `py processor.py` para procesar las 12 consultas de `inbox/` y, si querés ver el resumen en consola, corré `py reporte.py`.
3. Corré `py processor.py` de nuevo para comprobar que saltea las consultas terminadas (`resolved` y `needs_review`) y solo reintenta las que estén en `error`.
4. Para probar casos nuevos, cortes de n8n (`docker compose stop` / `up -d --wait`) o un archivo `state.json` roto, hacelo siempre sobre una copia de prueba y dejá `inbox/` únicamente con las 12 consultas originales al terminar.