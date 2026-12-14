# Pruebas de integración y persistencia — Tarea 4

## Entorno y alcance

Pruebas locales el 13/12/2026 sobre una copia de `feat/integracion-tarea-4` (`af91d55`) con las correcciones locales descritas más abajo. Python 3.12, n8n 2.46.5 en Docker, workflow publicado en `http://127.0.0.1:5678/webhook/consultas` y modelo configurado `gemini-3.5-flash-lite`. La base institucional y las consultas son ficticias. Las peticiones al modelo salen a Google; no se registran claves.

Se ejecutó `processor.py` desde la raíz de la copia. El estado de las dos primeras corridas quedó en `data/state.json` local; para la tercera se copió a `prueba-incremental/state.json`. Los estados esperados se determinaron a partir de `knowledge/knowledge_base.md` y `docs/diseno.md`.

## Corrida 1 — Las 12 consultas originales

Resultado inicial: 7 `resolved`, 4 `needs_review` y 1 error técnico (`consulta_002`, HTTP 500). Las otras 11 respuestas y sus fuentes se contrastaron con la base. El error se reintentó en la segunda corrida; la tabla distingue el resultado inicial del definitivo.

| ID | Contenido esperado | Estado esperado | Resultado final observado y fuentes |
|---|---|---|---|
| 001 | No requiere conocimientos previos de programación | `resolved` | `resolved`; cursos |
| 002 | Martes y jueves, 19:00–21:00, Uruguay | `resolved` | `resolved` al reintentar; calendario. Primera corrida: HTTP 500 |
| 003 | Edad mínima 16 años, correo y datos del formulario | `resolved` | `resolved`; inscripciones |
| 004 | Programación Inicial es gratuito | `resolved` | `resolved`; cursos |
| 005 | 80 % de actividades y proyecto; PDF en dos semanas | `resolved` | `resolved`; certificaciones |
| 006 | Atención por correo institucional | `resolved` | `resolved`; institucion |
| 007 | Sin experiencia previa y horario publicado | `resolved` | `resolved`; cursos, inscripciones, calendario |
| 008 | Gratis y constancia bajo condiciones | `resolved` | `resolved`; cursos, certificaciones |
| 009 | Falta información sobre cursos presenciales futuros | `needs_review` | `needs_review`; cursos, calendario, inscripciones |
| 010 | No hay información publicada sobre cuotas | `needs_review` | `needs_review`; inscripciones |
| 011 | No se confirma oferta presencial en enero | `needs_review` | `needs_review`; cursos, calendario |
| 012 | «El curso» es ambiguo | `needs_review` | `needs_review`; cursos |

El resultado final es 8 `resolved` y 4 `needs_review`, coincidente con los estados esperados. La pregunta 007 dice «experiencia» sin precisar programación o experiencia laboral; la respuesta no distingue esas acepciones y cita además `inscripciones`. Conviene revisar con el equipo si el lenguaje y las fuentes son suficientemente precisos, aunque el estado coincide con el esperado.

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
| Estado corrupto | Prueba aislada anterior: informa el error y no sobrescribe el archivo |

En la rama sin corregir, una respuesta válida devolvía `None` por falta de retorno de éxito y podía detener la ejecución; tras restaurar `return True, ""`, los ejemplos válidos pasaron. También se verificó que un `status` con lista lanzaba `TypeError`; las comprobaciones de tipo locales lo convierten en un error controlado. No se hizo una corrida completa de las 12 consultas antes y después de cada corrección: esta comparación aislada no sustituye la comparación de mejora exigida para la Tarea 5.

## Incidencias y límites

- La primera ejecución de `consulta_002` devolvió HTTP 500; n8n registró durante las pruebas un HTTP 503 de servicio no disponible. Es compatible con una falla transitoria, pero no se verificó la correspondencia exacta. El reintento mediante una segunda ejecución funcionó.
- Los resultados de modelos pueden variar. La evidencia corresponde a una corrida y su reintento, no garantiza exactitud futura.
- Las pruebas usan una copia local corregida; el commit `af91d55` compartido aún no incluye estas correcciones. Falta revisión del equipo e integración según el flujo acordado.

## Tres consultas adicionales

Los esperados se fijaron según la especificación y la base antes de ejecutar. La primera se procesó mediante Python y las dos siguientes directamente contra el webhook, por lo que estas últimas no prueban persistencia en Python.

| Caso | Consulta | Esperado | Observado | Evaluación |
|---|---|---|---|---|
| `consulta_013` | ¿Cuántas semanas dura Herramientas Digitales? | `resolved`, seis semanas, fuente `cursos` | `resolved`, seis semanas, `cursos` | Correcto |
| `extra_002` | ¿Ofrecen asesoramiento migratorio? | `needs_review`: tema fuera de alcance, según la política | `resolved`, indica que no se ofrece; categoría `fuera_de_alcance`, fuente `institucion` | Incorrecto según la política de derivación |
| `extra_003` | ¿Ofrecen certificación internacional? | `resolved`: negación institucional explícita, fuente `certificaciones` | `resolved`, no se ofrece; `certificaciones` | Correcto |

El caso `extra_002` sugiere que el modelo priorizó la negación explícita sobre la regla que deriva temas fuera de alcance. Es una hipótesis basada en su salida, no una explicación confirmada de su razonamiento. La mejora posterior se describe más abajo; el workflow original no se cambió en esta prueba.

## Comparación de la corrección del procesador

La prueba posterior con la copia corregida se hizo primero y está documentada en las corridas anteriores. Posteriormente se extrajo una copia limpia de `af91d55` sin la corrección y se ejecutó `processor.py` con el mismo conjunto de 12 entradas, estado vacío y el mismo webhook local. Tras recibir una respuesta válida para la primera consulta, se detuvo con `cannot unpack non-iterable NoneType object`; no completó el conjunto ni guardó resultados posteriores. La versión corregida había procesado el conjunto con 11 resultados y un error HTTP 500, resuelto en el reintento; no es una comparación controlada simultánea de calidad del modelo.

| Versión | Conjunto intentado | Observación |
|---|---|---|
| Rama `af91d55`, sin retorno de éxito | 12 originales | Se detuvo en la primera respuesta válida; 0 resultados finales guardados |
| Copia con retorno de éxito (las validaciones de tipos se agregaron después) | 12 originales | Primera corrida: 11 finalizadas y 1 error; reintento: 12 finalizadas |

La diferencia demuestra el bloqueo de integración y su corrección en esta prueba; no demuestra mejora de exactitud de Gemini. La regresión posterior del prompt se describe en la sección siguiente.

## Mejora del prompt y regresión posterior

Se probó el cambio en dos workflows separados, con webhooks de prueba propios, sin reemplazar el workflow original. La versión 1 dio prioridad a derivar temas fuera de alcance: el caso de asesoramiento migratorio pasó a `needs_review`, pero en la regresión de las 12 consultas la 011 pasó erróneamente a `resolved` (9 `resolved`, 3 `needs_review`). La versión 2 añadió explícitamente que comunicar ausencia de información no resuelve una pregunta sobre disponibilidad futura.

| Caso | Workflow original, corrida inicial y reintento | Versión 1 de prueba | Versión 2 de prueba | Esperado |
|---|---|---|---|---|
| 001–008 | `resolved` (002 al reintentar) | `resolved` | `resolved` | `resolved` |
| 009–010 | `needs_review` | `needs_review` | `needs_review` | `needs_review` |
| 011 | `needs_review` | `resolved`: regresión | `needs_review` | `needs_review` |
| 012 | `needs_review` | `needs_review` | `needs_review` | `needs_review` |
| Asesoramiento migratorio | `resolved`: incorrecto | `needs_review` | `needs_review` | `needs_review` |
| Duración de Herramientas Digitales | `resolved`, seis semanas | No repetida | `resolved`, seis semanas | `resolved`, seis semanas |
| Certificación internacional | `resolved`, no se ofrece | No repetida | `resolved`, no se ofrece | `resolved`, no se ofrece |

La versión 2 obtuvo los 12 estados esperados y los tres casos adicionales esperados en una corrida. La 007 respondió que no se solicita experiencia laboral previa; la base también indica que no se requieren conocimientos de programación, pero la pregunta es ambigua y esa distinción sigue siendo una observación para revisión humana. Las respuestas pueden variar: una sola corrida no demuestra infalibilidad ni resuelve todos los casos posibles. Las tres corridas ocurrieron en momentos distintos y no constituyen una comparación estadística.

La segunda versión probada se incorporó a `workflow.json` en la rama de integración sin referencia de credencial. Requiere revisión del equipo y selección de una credencial propia al importarla en cada instancia. Las pruebas se realizaron sobre dos workflows de prueba separados en la instancia local; el archivo compartido con el prompt actualizado aún debe revisarse en el Pull Request.
