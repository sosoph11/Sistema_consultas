# Sistema inteligente de gestión de consultas — starter

Este paquete prepara el entorno de trabajo del Centro Horizonte, una institución ficticia. El equipo construirá el procesador Python y el workflow de n8n que utiliza Gemini para responder consultas con evidencia o derivarlas a revisión humana.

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

El equipo desarrollará `processor.py` y `workflow.json` siguiendo la consigna de la plataforma y la especificación técnica.

Pueden usar las plantillas de `plantillas/` para crear los documentos de `docs/` al comenzar el primer hito. Si ya escribieron sus documentos, conserven ese trabajo. Las plantillas no son evidencias de trabajo hasta que el equipo las complete.

## Documentación de la solución del equipo

Durante el proyecto, reemplacen esta sección con información concreta:

- Nombre del equipo e integrantes.
- Qué construyeron y cómo recorre el sistema una consulta.
- Cómo configurar e importar el workflow, seleccionar la credencial y ejecutar el procesador desde una copia limpia. Pueden enlazar la guía común para la instalación.
- Cómo reproducir las pruebas y dónde consultar sus evidencias.
- Decisiones, resultados y limitaciones, con enlaces a `docs/diseno.md`, `docs/bitacora.md` y `docs/pruebas.md`.
- Presentación y demostración en `presentacion/README.md`.

Antes de entregar, el README debe describir su solución y contener comandos que hayan comprobado.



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

## Conexión y ejecución del sistema completo (Tarea 4)

### Entorno necesario
- **n8n (2.46.5)** corriendo en Docker mediante el archivo de [Docker Compose](https://utec.hbtn.io/rltoken/bDml5rw8pn5cieTlHPfAdw) del starter, con la documentación institucional montada en modo de solo lectura en `/files/knowledge/knowledge_base.md` y el workflow *Gestion de Consultas - Centro Horizonte* activo y publicado en `http://localhost:5678/webhook/consultas`.
- **Python 3.11 o posterior** en la máquina anfitriona (fuera del contenedor), utilizando únicamente la biblioteca estándar de Python y el transporte `call_n8n`.

### Pasos para ejecutar
1. Verificá que la URL de producción (`http://localhost:5678/webhook/consultas`) esté configurada en tu archivo de configuración local (`config.json`, sin subir claves ni credenciales al repositorio).
2. Ejecutá el procesador desde la raíz del proyecto:
   ```bash
   python3 processor.py