# Guion de demostración y defensa

## Contexto y recorrido

Centro Horizonte es una institución ficticia. El procesador lee una consulta de `inbox/`, usa el nombre como identificador y envía `id` y pregunta al webhook local. n8n lee la base Markdown montada en solo lectura y la envía con la pregunta a Gemini. El workflow normaliza la respuesta; Python comprueba el contrato y guarda el resultado en JSON.

- `resolved`: la documentación permite responder todas las partes.
- `needs_review`: existe ambigüedad, falta de información o necesidad de intervención humana. El prototipo registra esta decisión; no envía una notificación a una persona.
- `error`: se produjo un fallo técnico; se conserva un motivo y se reintenta en otra ejecución.

## Demostración sugerida

Preparar una copia de prueba con identificadores nuevos y estado separado; no borrar estados existentes. Con Docker y n8n activos, importar y publicar el workflow, seleccionar la credencial local sin mostrarla y comprobar el webhook. Ejecutar el procesador y mostrar el resultado y fuentes para un caso resoluble; luego mostrar uno que corresponda a revisión humana. Repetir para mostrar que los estados finalizados se omiten. Para una falla técnica, usar un entorno de prueba separado y una URL local sin servicio, verificar `error` y restaurar la URL en ese entorno antes del reintento. Evitar mostrar claves, datos personales o la consola de credenciales. Las respuestas de Gemini pueden variar.

## Evidencias y límites conocidos

La corrida documentada alcanzó 8 `resolved` y 4 `needs_review` en las 12 consultas después de reintentar una falla HTTP; la consulta 013 se resolvió sin alterar las anteriores. Los detalles están en [pruebas](../docs/pruebas.md). Una consulta adicional sobre asesoramiento migratorio obtuvo `resolved` cuando debía derivarse. Se ensayaron dos prompts separados: el primero corrigió ese caso pero produjo una regresión en la consulta 011; el segundo pasó los estados esperados de los 12 casos y tres adicionales en una corrida. El segundo prompt se incorporó a `workflow.json` en la rama de integración y requiere revisión; una corrida no garantiza su comportamiento general.

## Preguntas para preparar con todo el equipo

1. ¿Por qué la ausencia de información no confirma que un curso no exista?
2. ¿Qué diferencia hay entre categoría y fuente, y cómo se verifica su pertinencia?
3. ¿Qué pasa ante una respuesta inválida, una falla HTTP o un estado corrupto?
4. ¿Qué información sale a Gemini y cómo se protege la credencial?
5. ¿Qué se probó realmente y cuáles son las limitaciones de esas pruebas?

Cada integrante debe revisar y poder explicar el diseño, las decisiones y las pruebas; este guion es una preparación, no evidencia de que la defensa se haya realizado.
