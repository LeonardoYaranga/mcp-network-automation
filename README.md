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
   ```

   Obtén tu API Key registrándote en [https://openrouter.ai](https://openrouter.ai)

5. **Prueba el servidor:**

   ```bash
   python server.py
   ```

6. **Cierra el servidor:**

   ```bash
   CTRL+c
   ```

7. **(Opcional) Integra con MCP o LM Studio:**

   Si deseas que el servidor se ejecute automáticamente desde un cliente MCP o LM Studio, agrega la siguiente configuración en el archivo `mcp.json` del cliente que estés usando.
   Asegúrate de ajustar el valor de `"cwd"` al path donde tengas este proyecto en tu máquina:

   ```jsonc
   // "networkAutomation": {
   //   "command": "uv",
   //   "args": ["run", "python", "server.py"],
   //   "cwd": "/ruta/a/tu/mcp-network-automation"
   // }
   ```

---

## Nota

Si tienes problemas instalando todas las dependencias con `requirements.txt`, instala manualmente estas librerías en tu entorno virtual:

```bash
uv pip install mcp pydantic python-dotenv openai
```

Así podrás ejecutar correctamente `python server.py`.
