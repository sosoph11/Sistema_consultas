<div align="center">
  <img src="presentacion/logo-jas.png" alt="Logo Equipo JAS" width="140" />
  <h1>Sistema inteligente de gestión de consultas — Equipo JAS</h1>
  <p><strong>Centro Horizonte</strong> · Automatización con Python, n8n en Docker y Google Gemini</p>
  <p><em>Joaquín Vila · Avril Cabrera · Sofía da Silva (UTEC)</em></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11%2B-0E1638?style=for-the-badge&logo=python&logoColor=1AE5BE" alt="Python 3.11+" />
    <img src="https://img.shields.io/badge/n8n-2.46.5-6366F1?style=for-the-badge&logo=n8n&logoColor=white" alt="n8n 2.46.5" />
    <img src="https://img.shields.io/badge/Docker-Compose-0E1638?style=for-the-badge&logo=docker&logoColor=1AE5BE" alt="Docker Compose" />
    <img src="https://img.shields.io/badge/Gemini-3.5_Flash_Lite-6366F1?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini 3.5 Flash Lite" />
  </p>
</div>

---

> [!NOTE]
> Prototipo desarrollado por el **Equipo JAS** (**Joaquín Vila**, **Avril Cabrera** y **Sofía da Silva**) para procesar consultas sobre el **Centro Horizonte**, una institución ficticia. Python lee los archivos de entrada y conserva el estado local; n8n conecta la base institucional con Gemini (`gemini-3.5-flash-lite`), y el modelo responde con fuentes verificables o deriva la consulta a revisión humana según la política oficial.

## $\textsf{\color{#1AE5BE}Cómo\ funciona\ el\ sistema}$

1. Cada consulta llega como un archivo `.txt` en `inbox/` cuyo nombre sin extensión es su `id` (por ejemplo, `consulta_001.txt` → `consulta_001`).
2. `processor.py` carga el estado persistido en `data/state.json` (si el JSON está dañado, detiene la ejecución sin sobrescribirlo), omite consultas ya finalizadas (`resolved` o `needs_review`) y procesa las nuevas o en estado `error`.
3. Mediante `call_n8n` (`http_client.py`), envía `{"id", "question"}` por `POST` al webhook local de n8n (`http://127.0.0.1:5678/webhook/consultas`).
4. El workflow de n8n (`workflow.json`) lee `knowledge/knowledge_base.md` desde un volumen montado en solo lectura (`/files/knowledge/knowledge_base.md`), envía el documento completo y la consulta a Gemini, y normaliza la salida al contrato JSON de seis campos.
5. Python valida el contrato (`id`, `category`, `status`, `answer`, `reason`, `sources`), registra fallos técnicos como `error` y guarda los resultados tras cada consulta en `data/state.json`.

## $\textsf{\color{#818CF8}Documentación\ del\ equipo}$

| Documento | Contenido |
|---|---|
| [`docs/diseno.md`](docs/diseno.md) | Problema, límites, recorrido, responsabilidades, decisiones, arquitectura del workflow y uso responsable de IA |
| [`docs/bitacora.md`](docs/bitacora.md) | Registro cronológico de sesiones, aportes por integrante, dificultades y uso crítico de IA |
| [`docs/pruebas.md`](docs/pruebas.md) | 12 consultas públicas, 3 casos adicionales, pruebas técnicas, mejora del prompt con regresión y comparación antes/después |
| [`presentacion/README.md`](presentacion/README.md) | Presentación del proyecto, guion paso a paso de la demostración en vivo y preguntas para la defensa |
| [`especificacion_tecnica.md`](especificacion_tecnica.md) | Contrato JSON y política de estados (`resolved`, `needs_review`, `error`) |
| [`criterios_evaluacion.md`](criterios_evaluacion.md) | Rúbrica pública y evidencias evaluadas |
| [`guia_de_inicio.md`](guia_de_inicio.md) | Preparación y diagnóstico del entorno local |
| [Presentación (Canva)](https://canva.link/ou3y55rf0l0zvgu) | Diapositivas de la defensa oral y video de demostración |

## $\textsf{\color{#1AE5BE}Estructura\ principal\ de\ la\ entrega}$

| Archivo o carpeta | Función |
|---|---|
| `processor.py` | Procesador por lotes, validación de contrato, persistencia y manejo de errores |
| `http_client.py` | Función `call_n8n` para el transporte HTTP hacia el webhook local |
| `reporte.py` | Módulo auxiliar (solo lectura) que resume `data/state.json` por estado/categoría y lista la bandeja de revisión humana |
| `workflow.json` | Workflow exportado de n8n (6 nodos + prompt integrado, sin credenciales) |
| `compose.yaml` | Instancia local de n8n `2.46.5` con volumen persistente y montaje solo lectura de `knowledge/` |
| `config.example.json` | Configuración local de ejemplo, sin claves ni secretos |
| `knowledge/knowledge_base.md` | Documentación institucional ficticia del Centro Horizonte (5 secciones) |
| `inbox/consulta_*.txt` | Doce consultas públicas de entrada (`consulta_001.txt` a `consulta_012.txt`) |
| `data/.gitkeep` | Carpeta local para archivos de estado generados en ejecución (ignorados en Git) |

## $\textsf{\color{#818CF8}Configuración\ y\ ejecución\ desde\ una\ copia\ limpia}$

### Qué necesitás antes de empezar

- **Docker Desktop** instalado y abierto (se encarga de levantar n8n `2.46.5` con la carpeta `knowledge/` en modo solo lectura).
- **Python 3.11 o superior** instalado en tu computadora (no hace falta instalar librerías extra).
- Una **clave gratuita (API key) de Google Gemini** para cargar solo en tu n8n local (nunca se sube al repositorio).

> [!IMPORTANT]
> La clave de Google Gemini se configura únicamente dentro de tu instancia local de n8n y nunca se sube al repositorio ni a `workflow.json`.

### Pasos para ejecutar

1. Abrí una terminal dentro de la carpeta del proyecto e iniciá n8n:
   ```bash
   docker compose up -d --wait
   ```
   *(Podés comprobar que quedó listo con `docker compose ps`; tiene que figurar `healthy`).*
2. Entrá a `http://localhost:5678` desde el navegador, importá `workflow.json`, cargá o elegí tu credencial de **Google Gemini API** en el nodo *Message a model* y **publicá** el workflow.
3. Corré el procesador desde la carpeta del proyecto:
   - **En Windows:**
     ```cmd
     py processor.py
     ```
   - **En Linux/macOS:**
     ```bash
     python3 processor.py
     ```
   *(El programa usa `config.example.json` automáticamente; solo necesitás crear un `config.json` propio si querés usar otra carpeta o URL).*
4. Revisá los resultados en `data/state.json`, o ejecutá `py reporte.py` para ver en pantalla un resumen ordenado y la lista de consultas para revisión humana (`needs_review`).
5. Cuando termines, apagá n8n con `docker compose stop` para no perder tu cuenta ni tu credencial local (evitá `docker compose down -v`).

> [!TIP]
> Ejecutá `py reporte.py` en cualquier momento para ver el resumen por estado y la bandeja ordenada de revisión humana sin modificar `data/state.json`.

## $\textsf{\color{#1AE5BE}Cómo\ reproducir\ las\ pruebas}$

1. **Probar las 12 consultas:** con n8n prendido y sin un `data/state.json` previo, corré `py processor.py` y compará los resultados con [`docs/pruebas.md`](docs/pruebas.md) (podés correr `py reporte.py` para verlos resumidos).
2. **Comprobar que no repite consultas terminadas:** volvé a correr `py processor.py` con los mismos archivos. Vas a ver en consola que saltea las consultas en `resolved` y `needs_review`, y solo vuelve a intentar las que estén en `error`.
3. **Probar una consulta nueva:** trabajando sobre una copia de prueba, agregá un archivo con un nombre nuevo (por ejemplo `consulta_013.txt`) y corré `py processor.py` para comprobar que solo procesa la nueva y deja intactas las 12 anteriores.
4. **Probar fallos técnicos y recuperación:** sobre una copia de prueba, apagá n8n (`docker compose stop`), agregá una consulta nueva y corré `py processor.py` para comprobar que queda en `error` sin perder el resto; luego volvé a prender n8n (`docker compose up -d --wait`) y ejecutá otra vez para ver cómo se recupera. Si ponés texto roto en una copia de `data/state.json`, el programa muestra un mensaje de error y se detiene sin sobrescribir el archivo.

El detalle de todos los casos probados, sus resultados y la comparación antes/después está en [`docs/pruebas.md`](docs/pruebas.md).

## $\textsf{\color{#818CF8}Limitaciones\ conocidas}$

> [!WARNING]
> **Las respuestas de la IA pueden variar:** Gemini (`gemini-3.5-flash-lite`) no siempre responde exactamente igual en cada corrida, y que haya funcionado bien en estas pruebas no garantiza que acierte en cualquier pregunta nueva.

- **No avisa automáticamente a una persona:** cuando una consulta queda en `needs_review`, el sistema la guarda en `data/state.json` con su motivo (y se puede listar con `reporte.py`), pero no envía correos ni notificaciones a nadie.
- **Es un prototipo local con datos ficticios:** se ejecuta manualmente desde la consola usando la base de ejemplo (`knowledge/knowledge_base.md`) y depende de conexión a internet y de la cuota gratuita de Gemini.
- **Preguntas poco claras:** en `consulta_007`, la palabra «experiencia» no aclara si habla de programación o de experiencia laboral; dejamos esa observación anotada en [`docs/pruebas.md`](docs/pruebas.md) para revisarla con criterio humano.
