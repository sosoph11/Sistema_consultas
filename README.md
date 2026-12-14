# Sistema inteligente de gestión de consultas

El prototipo procesa consultas sobre el Centro Horizonte, una institución ficticia. Python lee los archivos de entrada y conserva el estado; n8n conecta la base institucional con Gemini, y el modelo responde con fuentes o propone revisión humana. El equipo está integrado por Joaquín Vila, Avril Cabrera y Sofía da Silva.

## Por dónde empezar

1. Consulten la consigna oficial y las tareas del proyecto en la plataforma.
2. Consulten los [criterios de evaluación](criterios_evaluacion.md).
3. Comiencen con las tareas de la plataforma y registren las decisiones del equipo. En «Preparar y verificar el entorno», sigan la [guía de inicio](guia_de_inicio.md).
4. Durante el diseño, la implementación y las pruebas, consulten la [especificación técnica](especificacion_tecnica.md).

La plataforma presenta el proyecto y sus tareas. La especificación define el intercambio de datos y los estados; la guía explica cómo preparar y comprobar las herramientas. Este README se actualizará para explicar cómo funciona y cómo se reproduce la solución del equipo.

## Qué incluye el paquete

| Archivo o carpeta | Función |
|---|---|
| `compose.yaml` | Instancia local de n8n con versión fijada y volumen persistente |
| `knowledge/knowledge_base.md` | Documentación sintética del Centro Horizonte |
| `inbox/consulta_*.txt` | Doce consultas públicas de entrada |
| `http_client.py` | Función `call_n8n` para el transporte HTTP |
| `config.example.json` | Configuración local de ejemplo, sin claves |
| `data/.gitkeep` | Carpeta para los archivos de ejecución locales |
| `plantillas/` | Modelos vacíos de diseño, bitácora y pruebas |
| `guia_de_inicio.md` | Preparación, verificaciones del entorno y diagnóstico |
| `especificacion_tecnica.md` | Contrato JSON y política de estados requeridos para implementar y probar |
| `criterios_evaluacion.md` | Rúbrica pública y evidencias evaluadas |

El procesador y el workflow están implementados en `processor.py` y `workflow.json` conforme al contrato que debe verificarse durante las pruebas.

Pueden usar las plantillas de `plantillas/` para crear los documentos de `docs/` al comenzar el primer hito. Si ya escribieron sus documentos, conserven ese trabajo. Las plantillas no son evidencias de trabajo hasta que el equipo las complete.

## Documentación de la solución

El [diseño](docs/diseno.md) explica el recorrido y el uso responsable de IA; la [bitácora](docs/bitacora.md) registra decisiones y avances; [pruebas](docs/pruebas.md) reúne resultados y limitaciones; y el [guion de presentación](presentacion/README.md) propone una demostración. Las consultas que requieren revisión quedan registradas: el prototipo no implementa su envío automático a una persona.



## Ejecución del procesador (`processor.py`)

El programa principal es `processor.py` y utiliza únicamente la biblioteca estándar de Python (3.11 o superior) junto con `call_n8n` en `http_client.py`.

### 1. Configuración
1. Revisa `config.example.json` como referencia (sin claves ni secretos).
2. Si necesitas apuntar a otra URL o ruta local, crea un archivo `config.json` en la raíz del proyecto con las claves `webhook_url`, `inbox_dir` y `state_file` (no subas `config.json` al repositorio si contiene datos locales sensibles).

### 2. Ejecutar el procesador
Desde la raíz del repositorio en la terminal:

* **En Windows:**
  ```cmd
  py processor.py
  ```

## Conexión y ejecución del sistema completo (Tarea 4)

### Entorno necesario
- **n8n (2.46.5)** corriendo con `compose.yaml`, con la documentación institucional montada en modo de solo lectura en `/files/knowledge/knowledge_base.md` y el workflow *Gestion de Consultas - Centro Horizonte* publicado para recibir solicitudes en `http://localhost:5678/webhook/consultas`.
- **Python 3.11 o posterior** en la máquina anfitriona (fuera del contenedor), utilizando únicamente la biblioteca estándar de Python y el transporte `call_n8n`.

### Pasos para ejecutar
1. Iniciá Docker Desktop y ejecutá `docker compose up -d --wait` desde la raíz del proyecto. Comprobá el servicio con `docker compose ps`.
2. Abrí `http://localhost:5678`, importá `workflow.json` si aún no existe, configurá tu credencial de Gemini directamente en n8n y seleccionála en el nodo correspondiente. Publicá el workflow en la instancia local. No compartas ni subas claves o credenciales.
3. Revisá `config.example.json`. El procesador lo usa por defecto si no existe `config.json`; creá este último solo si necesitás otras rutas o URL. La URL configurada debe apuntar al webhook local.
4. Ejecutá `py processor.py` en Windows, desde la raíz. El procesador lee `inbox/` y guarda en `data/state.json` salvo que la configuración indique otra ruta. No borres ni sobrescribas un estado existente sin revisarlo: repetir la ejecución omite consultas finalizadas y reintenta errores.
5. Consultá [las pruebas de integración](docs/pruebas.md), [el diseño](docs/diseno.md) y [la bitácora](docs/bitacora.md). Las consultas y la documentación ficticia se envían a la API de Gemini; la clave no debe incluirse en el repositorio.

En la copia local de revisión se probaron las tres corridas descritas en `docs/pruebas.md`. Los cambios aún requieren revisión del equipo antes de incorporarlos a la rama compartida.
