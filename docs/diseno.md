# Diseño de la solución

## Problema y alcance

El Centro Horizonte (institución educativa ficticia) recibe consultas administrativas y académicas sobre cursos, inscripciones, horarios, calendario y constancias. Actualmente el equipo necesita separar de forma confiable qué consultas pueden responderse automáticamente usando solo la documentación oficial y cuáles deben derivarse a intervención humana.

### Qué resuelve el prototipo

El prototipo automatiza el procesamiento por lotes de consultas almacenadas como archivos `.txt` en la carpeta `inbox/`, combinando **Python**, **n8n** y **Gemini (`gemini-3.5-flash-lite`)**:

- Lee cada consulta en UTF-8 tomando el nombre del archivo sin extensión como identificador (`id`).
- Consulta un workflow local en n8n (v2.46.5 en Docker) que accede a `knowledge/knowledge_base.md` montada en modo de solo lectura.
- Usa Gemini para clasificar la consulta, redactar una respuesta fundamentada exclusivamente en la base de conocimiento o derivarla a revisión humana según la política oficial.
- Valida el contrato JSON de respuesta y persiste los resultados en un archivo JSON local indexado por `id`, evitando reprocesar consultas ya finalizadas y permitiendo reintentar las que fallaron por motivos técnicos.

### Límites del prototipo

- Trabaja exclusivamente con datos sintéticos locales y la base `knowledge/knowledge_base.md` (5 secciones identificables: `institucion`, `cursos`, `inscripciones`, `calendario` y `certificaciones`).
- Se ejecuta bajo demanda desde consola (no monitorea continuamente `inbox/`).
- No incluye interfaz gráfica, envío de correos, bases de datos externas, RAG, embeddings, agentes múltiples ni despliegue público.
- No actualiza el contenido de consultas ya finalizadas reutilizando el mismo `id`: cada nueva prueba utiliza un identificador nuevo.
- No intenta resolver casos que requieran criterio administrativo humano, información no publicada o temas fuera del alcance institucional.

---

## Recorrido de una consulta

```text
[inbox/consulta_NNN.txt]
          │
          ▼
┌──────────────────────────────────────────────────────────┐
│ 1. Procesador en Python (processor.py + http_client.py)  │
│  - Carga estado persistido (data/resultados.json)        │
│    * Si el JSON está corrupto -> detiene con error       │
│  - Recorre inbox/*.txt ordenados (UTF-8)                 │
│  - Si id ya está en resolved o needs_review -> omite     │
│  - Si id es nuevo o está en error -> envía por HTTP      │
└───────────────────────────┬──────────────────────────────┘
                            │ POST JSON: {"id", "question"}
                            ▼
┌──────────────────────────────────────────────────────────┐
│ 2. Workflow en n8n (Docker - n8n 2.46.5)                 │
│  - Nodo Webhook recibe {"id", "question"}                │
│  - Lee knowledge/knowledge_base.md (volumen solo lectura)│
│  - Extrae el texto Markdown en UTF-8                     │
│  - Construye prompt con instrucciones + base + consulta  │
└───────────────────────────┬──────────────────────────────┘
                            │ Prompt + reglas de salida JSON
                            ▼
┌──────────────────────────────────────────────────────────┐
│ 3. Modelo de lenguaje (Gemini - gemini-3.5-flash-lite)   │
│  - Analiza todas las partes de la consulta               │
│  - Contrastado únicamente contra knowledge_base.md       │
│  - Clasifica (category), decide estado (resolved o       │
│    needs_review), redacta answer/reason y cita sources   │
└───────────────────────────┬──────────────────────────────┘
                            │ Salida estructurada
                            ▼
┌──────────────────────────────────────────────────────────┐
│ 4. Normalización y respuesta en n8n                      │
│  - Limpia/parsea el JSON generado por el modelo          │
│  - Respond to Webhook devuelve los 6 campos del contrato │
└───────────────────────────┬──────────────────────────────┘
                            │ Respuesta HTTP JSON
                            ▼
┌──────────────────────────────────────────────────────────┐
│ 5. Validación y persistencia en Python                   │
│  - Valida transporte HTTP y contrato de 6 campos         │
│  - Si es válido -> guarda como resolved o needs_review   │
│  - Si hay fallo técnico/contrato -> registra como error  │
│  - Persiste diccionario indexado por id en JSON (UTF-8)  │
└──────────────────────────────────────────────────────────┘