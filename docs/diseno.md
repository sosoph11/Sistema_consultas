Diseño de la solución

Problema y alcance:

El Centro Horizonte recibe consultas administrativas y académicas sobre cursos, inscripciones, horarios, calendario y constancias. Actualmente el equipo necesita separar de forma confiable qué consultas pueden responderse automáticamente usando solo la documentación oficial y cuáles deben derivarse a intervención humana.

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



## Recorrido de una consulta

```text
[inbox/consulta_NNN.txt]
          │
          ▼
┌──────────────────────────────────────────────────────────┐
│ 1. Procesador en Python (processor.py + http_client.py)  │
│  - Carga estado persistido (data/state.json)             │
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
```


## Diseño del workflow de consultas (n8n + Gemini)

### Arquitectura del workflow (`workflow.json`)

Se construyó un flujo lineal de seis nodos en n8n (`2.46.5`), publicado en el endpoint de producción `POST http://localhost:5678/webhook/consultas`:

1. **Webhook (`POST /consultas`):** recibe el JSON enviado por Python (`{"id", "question"}`) y delega la respuesta al nodo `Respond to Webhook`.
2. **Read/Write Files from Disk:** lee la documentación institucional montada en modo solo lectura desde `/files/knowledge/knowledge_base.md`.
3. **Extract from File (`Extract From Text File`):** convierte el archivo binario `data` en texto plano bajo el campo `knowledge_base` para inyectarlo completo en el contexto del modelo.
4. **Google Gemini (`Message a model`):** evalúa la consulta únicamente contra la documentación institucional, con `Simplify Output` y `Output Content as JSON` activados.
   - **Modelo:** al probar el modelo previsto (`models/gemini-2.5-flash-lite`), la API devolvió error 404 indicando que ya no está disponible para cuentas nuevas y recomendó `models/gemini-3.5-flash-lite`. Se adoptó `gemini-3.5-flash-lite` y se notificó al mentor para validar la sustitución según la consigna.
5. **Code in JavaScript:** extrae el JSON devuelto en `content.parts[0].text`, garantiza que el campo `id` coincida exactamente con el recibido en el Webhook, filtra y elimina duplicados en `sources` (limitándolas a las 5 fuentes válidas), asegura coherencia de `null` en `answer`/`reason` según `status`, y construye un objeto controlado con `status: "error"` si la salida del modelo no es JSON válido.
6. **Respond to Webhook:** devuelve el objeto JSON final al cliente HTTP (`processor.py`).

### Decisiones sobre el prompt y refinamiento iterativo

- El prompt queda embebido dentro del nodo de Gemini en `workflow.json` e inyecta dinámicamente el documento completo (`knowledge_base`), el `id` y la `question` en modo expresión.
- Se definieron reglas explícitas para:
  - Responder `resolved` solo cuando todas las partes de la consulta tienen respaldo explícito y no requieren intervención humana.
  - Derivar la consulta completa (`needs_review`) ante ambigüedad, falta de información, casos excepcionales o consultas compuestas donde alguna parte requiera revisión.
  - Separar **categorías** (7 valores, incluyendo `horarios` y `fuera_de_alcance`) de **fuentes** (5 valores: `institucion`, `cursos`, `inscripciones`, `calendario`, `certificaciones`).
  
- **Ajuste clave tras pruebas iniciales:** en la primera versión del prompt, ante *"¿Habrá cursos presenciales en enero?"* (`consulta_002`), Gemini interpretó *"no publica información / no hay fechas anunciadas"* como una negación definitiva y devolvió `resolved`. Se refinó la regla 5 para distinguir estrictamente entre **negación explícita de un hecho** (`resolved`) y **ausencia de información publicada o confirmada** (`needs_review` citando las fuentes donde consta la falta de confirmación). Tras el cambio, `consulta_002` pasó a devolver `needs_review` con `answer: null`, motivo fundamentado y `sources: ["cursos", "calendario"]`.

## Uso responsable de IA

### Datos y alcance

Las entradas son consultas sintéticas y la base institucional ficticia de cinco secciones. La base se incorpora como contexto en cada solicitud a Gemini; no se entrena ni ajusta el modelo con ella. Las personas que consultan pueden expresarse de maneras ambiguas o preguntar sobre información ausente: la política deriva esos casos a revisión humana. La documentación limitada puede quedar desactualizada o no representar todas las situaciones reales, y una respuesta segura en apariencia puede contener errores o una fuente poco pertinente.

### Decisiones, verificación y limitaciones

Python valida estructura y tipos; el workflow aporta la documentación y exige una respuesta fundamentada; el modelo decide la categoría y el estado. Las pruebas se contrastan con la base y el contrato, pero una validación sintáctica no demuestra que la respuesta sea verdadera ni que la fuente respalde cada afirmación. En `docs/pruebas.md` se documenta que una consulta fuera de alcance sobre asesoramiento migratorio fue resuelta en vez de derivarse. Eso podría impedir la revisión humana y dar una falsa impresión de cobertura; afecta a quien necesita una orientación adecuada. El resultado de la consulta 007 también requiere revisar la interpretación de «experiencia» y las fuentes.

La derivación `needs_review` deja constancia de la necesidad de intervención humana; el prototipo no implementa una cola ni envía por sí mismo la consulta a una persona. Conviene definir quién revisa esas consultas y cómo se informa a la persona usuaria. Se probó un prompt que prioriza fuera de alcance y ausencia de información: una primera versión produjo una regresión en la consulta 011, y una segunda pasó los 12 estados y tres casos adicionales en una corrida. Esa segunda versión se incorporó a `workflow.json` en la rama de integración; los ensayos se hicieron con una copia aislada del workflow. Hacen falta revisión humana y pruebas con más variaciones antes de afirmar que el problema está resuelto de forma general. Ver `docs/pruebas.md`.

### Seguridad, privacidad y equidad

La consulta y la base se envían a Google Gemini; el estado JSON queda local y contiene respuestas y motivos. La clave se configura en la credencial local de n8n y no debe incluirse en Git, capturas ni documentación. Antes de compartir, revisar archivos de estado, credenciales, logs y capturas. La base está montada en solo lectura, lo que evita que el contenedor la modifique por esa ruta, pero no garantiza por sí solo la confidencialidad.

Con datos reales aparecerían riesgos de exposición de datos personales y de tratamiento desigual por forma de escribir, idioma o información institucional incompleta. Serían necesarias minimización de datos, control de acceso y conservación, revisión de condiciones aplicables al servicio y pruebas con distintas formas de consulta. El equipo debe evaluar resultados y derivaciones para detectar efectos desiguales; estas medidas son propuestas, no controles demostrados en el prototipo.
