# Diseño de la solución

## Problema y alcance

El Centro Horizonte recibe consultas administrativas y académicas sobre cursos, inscripciones, horarios, calendario y constancias. El equipo necesita separar de forma confiable qué consultas pueden responderse automáticamente usando solo la documentación oficial y cuáles deben derivarse a una persona.

### Qué resuelve el prototipo

El prototipo automatiza el procesamiento por lotes de consultas guardadas como archivos `.txt` en la carpeta `inbox/`, combinando **Python**, **n8n** y **Gemini (`gemini-3.5-flash-lite`)**:

- Lee cada consulta en UTF-8 tomando el nombre del archivo sin extensión como identificador (`id`).
- Llama a un workflow local en n8n (v2.46.5 en Docker) que lee `knowledge/knowledge_base.md` montado en modo solo lectura.
- Usa Gemini para clasificar la consulta y responderla únicamente con la documentación oficial, o derivarla a revisión humana según la política definida.
- Valida que la respuesta cumpla el contrato JSON y guarda los resultados en `data/state.json` indexados por `id`, evitando repetir consultas ya finalizadas y permitiendo reintentar las que tuvieron errores técnicos.

### Límites del prototipo

- Trabaja únicamente con datos ficticios locales y la base `knowledge/knowledge_base.md` (5 secciones: `institucion`, `cursos`, `inscripciones`, `calendario` y `certificaciones`).
- Se ejecuta manualmente desde la consola (no vigila `inbox/` de forma continua).
- No incluye interfaz web, envío de correos, bases de datos externas, RAG, embeddings ni despliegue público.
- No actualiza una consulta ya finalizada usando el mismo `id`: para una nueva prueba se utiliza un identificador nuevo.
- No resuelve casos que requieran criterio humano, información no publicada o temas fuera del alcance institucional.

## Recorrido de una consulta

```mermaid
flowchart TD
    A["inbox/consulta_NNN.txt<br/>(archivo UTF-8)"] --> B["1. processor.py + http_client.py"]
    B --> C{"¿data/state.json<br/>corrupto?"}
    C -- "Sí" --> C1["Muestra error y frena<br/>(no sobrescribe)"]
    C -- "No" --> D{"¿id ya está en<br/>resolved o needs_review?"}
    D -- "Sí" --> D1["Se omite<br/>(no llama a n8n)"]
    D -- "No (nuevo o error)" --> E["POST /webhook/consultas<br/>{id, question}"]

    subgraph N8N["n8n 2.46.5 en Docker"]
        F["2. Webhook"] --> G["3. Read/Write Files<br/>/files/knowledge/knowledge_base.md (:ro)"]
        G --> H["4. Extract from File<br/>(texto completo)"]
        H --> I["5. Google Gemini<br/>(gemini-3.5-flash-lite)"]
        I --> J["6. Code in JavaScript<br/>(normaliza 6 campos y fuentes)"]
        J --> K["7. Respond to Webhook"]
    end

    E --> F
    K --> L["8. Validación en Python<br/>(campos, tipos, null y fuentes)"]
    L -- "Válida" --> M["Guarda en data/state.json<br/>(resolved o needs_review)"]
    L -- "Fallo técnico / contrato" --> N["Guarda status: error<br/>(se reintenta en otra corrida)"]
    M --> O["reporte.py (solo lectura)<br/>Resumen y bandeja humana"]

    style M fill:#e6f4ea,stroke:#34a853,color:#111
    style N fill:#fce8e6,stroke:#ea4335,color:#111
    style C1 fill:#fce8e6,stroke:#ea4335,color:#111
    style D1 fill:#f1f3f4,stroke:#9aa0a6,color:#111
    style O fill:#e8f0fe,stroke:#4285f4,color:#111
```

## Responsabilidades y política de estados

| Componente | Qué hace | Qué NO hace |
|---|---|---|
| **Python (`processor.py` + `http_client.py`)** | Lee `inbox/*.txt`, guarda y lee `data/state.json`, saltea consultas ya terminadas, reintenta `error` en nuevas corridas, controla que el JSON recibido cumpla las reglas y registra fallos técnicos (`error`). | No clasifica consultas, no redacta respuestas ni reintenta en bucle infinito. |
| **n8n (`workflow.json` en Docker)** | Recibe la consulta por webhook (`POST /consultas`), lee `knowledge_base.md` en solo lectura, arma el prompt para Gemini, ordena la salida JSON con JavaScript y devuelve la respuesta. | No maneja archivos de entrada ni guarda el estado de las consultas. |
| **Gemini (`gemini-3.5-flash-lite`)** | Lee la base y la pregunta, elige la categoría principal, decide `resolved` o `needs_review`, redacta `answer` o `reason` y cita las secciones en `sources`. | No decide el estado técnico `error` ni usa información externa a la base. |

### Política de estados, categorías y fuentes

- **`resolved`:** se usa solo si todas las partes de la pregunta pueden contestarse con hechos explícitos de `knowledge_base.md` y no requieren intervención humana (por ejemplo, `consulta_001` a `consulta_008`, incluyendo negaciones explícitas dentro del alcance institucional como que un curso es gratuito o no da certificación internacional). Lleva `answer` con texto, `reason: null` y al menos una fuente válida.
- **`needs_review`:** se usa cuando falta información publicada (`consulta_011` sobre enero de 2027), la pregunta es ambigua (`consulta_012` dice «el curso» sin aclarar cuál), tiene varias partes y alguna no puede resolverse (`consulta_009`, `consulta_010`) o está fuera del alcance institucional (`extra_002` sobre asesoramiento migratorio). Lleva `answer: null` y un `reason` claro explicando el motivo.
- **`error`:** lo registra únicamente Python ante fallos técnicos (archivo vacío, caída de conexión/n8n, error HTTP o respuesta que incumple el contrato). No borra resultados anteriores y se vuelve a intentar en la siguiente ejecución.
- **Categorías vs. fuentes:** `category` tiene 7 opciones (`institucion`, `cursos`, `inscripciones`, `horarios`, `calendario`, `certificaciones`, `fuera_de_alcance`), mientras que `sources` solo acepta las 5 secciones reales del documento (`institucion`, `cursos`, `inscripciones`, `calendario`, `certificaciones`) y sin repetirlas. `horarios` y `fuera_de_alcance` son solo categorías, nunca fuentes.

## Decisiones y alternativas consideradas

| Qué elegimos | Qué descartamos | Por qué lo decidimos así |
|---|---|---|
| **Guardar el estado en un archivo JSON local (`data/state.json`)** | Usar una base de datos externa | La consigna pide un diccionario JSON indexado por `id` usando solo Python estándar; además es fácil de revisar y reproducir. |
| **Enviar `knowledge_base.md` entero en el prompt** | Implementar RAG o embeddings | El documento es corto (~3 KB, 5 secciones); pasarlo completo evita recortes erróneos y respeta el alcance del proyecto. |
| **Validar la salida en n8n (JavaScript) y otra vez en Python** | Confiar directo en el JSON de Gemini | Si el modelo devuelve tipos inválidos, fuentes duplicadas o campos vacíos, Python lo frena antes de dañar `data/state.json` (comprobado en `docs/pruebas.md`). |
| **Frenar sin sobrescribir si `data/state.json` está dañado** | Reiniciar el archivo a `{}` automáticamente | Evita perder silenciosamente el trabajo ya procesado ante un archivo corrupto. |
| **Usar `gemini-3.5-flash-lite`** | Mantener `gemini-2.5-flash-lite` | La API devolvió HTTP 404 para cuentas nuevas y sugirió `gemini-3.5-flash-lite`; se aplicó el cambio y se avisó al mentor. |
| **Reforzar la regla 5 del prompt (versión 2)** | Dejar el prompt original o la versión 1 | El original resolvió por error una consulta fuera de alcance (`extra_002`); la versión 1 rompió `consulta_011`; la versión 2 corrigió ambos casos (ver `docs/pruebas.md`). |

## Diseño del workflow de consultas (n8n + Gemini)

### Arquitectura del workflow (`workflow.json`)

Se construyó un flujo lineal de seis nodos en n8n (`2.46.5`), publicado en `POST http://localhost:5678/webhook/consultas`:

1. **Webhook (`POST /consultas`):** recibe el JSON enviado por Python (`{"id", "question"}`) y delega la respuesta al nodo `Respond to Webhook`.
2. **Read/Write Files from Disk:** lee la documentación institucional montada en modo solo lectura desde `/files/knowledge/knowledge_base.md`.
3. **Extract from File (`Extract From Text File`):** convierte el archivo binario en texto plano bajo el campo `knowledge_base` para enviarlo completo al modelo.
4. **Google Gemini (`Message a model`):** evalúa la consulta únicamente contra la documentación institucional, con `Simplify Output` y `Output Content as JSON` activados.
   - **Modelo:** al probar `models/gemini-2.5-flash-lite`, la API devolvió error 404 indicando que ya no está disponible para cuentas nuevas y recomendó `models/gemini-3.5-flash-lite`. Se adoptó `gemini-3.5-flash-lite` y se notificó al mentor según la consigna.
5. **Code in JavaScript:** extrae el JSON devuelto por Gemini, asegura que `id` coincida con el recibido en el Webhook, filtra y elimina duplicados en `sources`, garantiza `null` en `answer`/`reason` según el estado, y devuelve `status: "error"` si la salida del modelo no es JSON válido.
6. **Respond to Webhook:** devuelve el objeto JSON final a `processor.py`.

### Decisiones sobre el prompt y refinamiento iterativo

- El prompt queda guardado dentro del nodo de Gemini en `workflow.json` e inserta dinámicamente `knowledge_base`, `id` y `question`.
- Se establecieron reglas explícitas para:
  - Usar `resolved` solo si todas las partes de la consulta tienen respaldo directo en el documento.
  - Usar `needs_review` ante ambigüedad, falta de información publicada, temas fuera de alcance o preguntas compuestas donde alguna parte requiera revisión.
  - Separar **categorías** (7 valores) de **fuentes** (5 valores).
- **Ajustes tras pruebas reales:** en la primera prueba inicial, ante *"¿Habrá cursos presenciales en enero?"*, Gemini interpretó *"no hay fechas anunciadas"* como una negación definitiva y devolvió `resolved`. Se ajustó la regla 5 para diferenciar negación explícita de falta de información publicada. Luego, en la Tarea 5, se volvió a ajustar la misma regla (versión 2) para priorizar la derivación de temas fuera de alcance sin volver a romper los casos de oferta futura.

## Uso responsable de IA

### Datos y alcance

Las entradas son consultas sintéticas y la base institucional ficticia de cinco secciones. La base se incorpora como contexto en cada solicitud a Gemini; no se entrena ni ajusta el modelo con ella. Las personas que consultan pueden expresarse de maneras ambiguas o preguntar sobre información ausente: la política deriva esos casos a revisión humana. La documentación limitada puede quedar desactualizada o no representar todas las situaciones reales, y una respuesta segura en apariencia puede contener errores o una fuente poco pertinente.

### Decisiones, verificación y limitaciones

Python valida estructura y tipos; el workflow aporta la documentación y exige una respuesta fundamentada; el modelo decide la categoría y el estado. Las pruebas se contrastan con la base y el contrato, pero una validación sintáctica no demuestra que la respuesta sea verdadera ni que la fuente respalde cada afirmación. En `docs/pruebas.md` se documenta que, con el prompt original, una consulta fuera de alcance sobre asesoramiento migratorio fue resuelta en vez de derivarse. Eso podría impedir la revisión humana y dar una falsa impresión de cobertura; afecta a quien necesita una orientación adecuada. El resultado de la consulta 007 también requiere revisar la interpretación de «experiencia» y las fuentes.

La derivación `needs_review` deja constancia de la necesidad de intervención humana; el prototipo no implementa una cola ni envía por sí mismo la consulta a una persona. Conviene definir quién revisa esas consultas y cómo se informa a la persona usuaria. Se probó un prompt que prioriza fuera de alcance y ausencia de información: una primera versión produjo una regresión en la consulta 011, y una segunda pasó los 12 estados y tres casos adicionales en una corrida. Esa segunda versión fue revisada por el equipo e incorporada a `workflow.json` en `main` (Pull Request #5); los ensayos previos se hicieron con copias aisladas del workflow. Hacen falta revisión humana y pruebas con más variaciones antes de afirmar que el problema está resuelto de forma general. Ver `docs/pruebas.md`.

### Seguridad, privacidad y equidad

La consulta y la base se envían a Google Gemini; el estado JSON queda local y contiene respuestas y motivos. La clave se configura en la credencial local de n8n y no debe incluirse en Git, capturas ni documentación. Antes de compartir, revisar archivos de estado, credenciales, logs y capturas. La base está montada en solo lectura, lo que evita que el contenedor la modifique por esa ruta, pero no garantiza por sí solo la confidencialidad.

Con datos reales aparecerían riesgos de exposición de datos personales y de tratamiento desigual por forma de escribir, idioma o información institucional incompleta. Serían necesarias minimización de datos, control de acceso y conservación, revisión de condiciones aplicables al servicio y pruebas con distintas formas de consulta. El equipo debe evaluar resultados y derivaciones para detectar efectos desiguales; estas medidas son propuestas, no controles demostrados en el prototipo.