# mcp-network-automation

Este proyecto permite la generación y automatización de configuraciones de red a través de inteligencia artificial. Está pensado para facilitar la creación de scripts de configuración para dispositivos de red de manera centralizada utilizando OpenRouter AI.

## Requisitos

- Python 3.13.7
- uv (para gestión de entornos virtuales y dependencias)
- git
- Una API Key de OpenRouter (obtén la tuya en [https://openrouter.ai](https://openrouter.ai))

## Instalación y uso

1. **Clona el repositorio:**

   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd mcp-network-automation
   ```

2. **Crea y activa el entorno virtual con uv (Python 3.13.7):**

   ```bash
   uv venv .venv --python=3.13.7
   source .venv/bin/activate
   ```

3. **Instala las dependencias:**

   ```bash
   uv pip install -r requirements.txt
   ```

4. **Configura las variables de entorno:**

   Crea un archivo `.env` en la raíz del proyecto (puedes usar `.env-template` como base):

   ```bash
   cp .env-template .env
   ```

   Edita el archivo `.env` y agrega tu API Key de OpenRouter:

   ```
   OPENROUTER_API_KEY="sk-or-v1-tu-api-key-aqui"
   MODEL_NAME="nvidia/nemotron-3-nano-30b-a3b:free"
   ```

   Obtén tu API Key registrándote en [https://openrouter.ai](https://openrouter.ai)
   y coloca en `MODEL_NAME` el nombre exacto del modelo que quieras usar en OpenRouter.

5. **Prueba el servidor:**

   ```bash
   python server.py
   ```

6. **Cierra el servidor:**

   ```bash
   CTRL+c
   ```

7. **(Opcional) Integra con MCP:**
   El servidor soporta dos modos de operación MCP configurables en el archivo `.env`:

   ### Modo STDIO (Conexión directa - VS Code)

   Este es el modo estándar para conectar con clientes como VS Code. El servidor se ejecuta como un proceso hijo y se comunica a través de entrada/salida estándar. Para esto el server MCP debe estar apagado, ya que la configuración colocada en el VS Code lo iniciará automáticamente.

   **Configuración en `mcp.json` de VS Code:**

   ```jsonc
   // "networkAutomation": {
   //   "command": "uv",
   //   "args": ["run", "python", "server.py"],
   //   "cwd": "/ruta/a/tu/mcp-network-automation"
   // }
   ```

   En el archivo `.env`, asegúrate de establecer `MCP_MODE="stdio"`.

   ### Modo SSE (Server-Sent Events - Remote/Docker)

   Este es el modo recomendado para ejecutar el servidor en entornos remotos, Docker, o con agentes como LangGraph. El servidor se ejecuta como un servicio HTTP que se comunica a través de Server-Sent Events.

   **Ventajas:**
   - Permite ejecutar el servidor en una máquina diferente
   - Ideal para arquitecturas con Docker o Kubernetes
   - Múltiples clientes pueden conectarse simultáneamente
   - No requiere que el cliente tenga acceso directo al código del proyecto

   **Configuración en el `.env`:**

   ```env
   MODEL_NAME="nvidia/nemotron-3-nano-30b-a3b:free"
   MCP_MODE="sse"
   MCP_HOST="0.0.0.0"
   MCP_PORT="9000"
   ```

   **Configuración en LangGraph (Docker):**

   Cuando ejecutas LangGraph en Docker y el `mcp-network-automation` está en el host, usa la IP que Docker detecta (172.17.0.1):

   ```jsonc
   "networkAutomation": {
     "transport": "sse",
     "url": "http://172.17.0.1:9000/sse"
   }
   ```

   **Nota sobre la IP:** `172.17.0.1` es la dirección IP que Docker asigna al host desde dentro de un contenedor. Asegúrate de que el puerto 9000 esté expuesto en tu red local.

---

## Nota

Si tienes problemas instalando todas las dependencias con `requirements.txt`, instala manualmente estas librerías en tu entorno virtual:

```bash
uv pip install mcp pydantic python-dotenv openai
```

Así podrás ejecutar correctamente `python server.py`.
