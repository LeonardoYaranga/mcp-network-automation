from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from typing import Optional, Dict
from openai import OpenAI
from dotenv import load_dotenv
import os

# Configurar cliente de OpenRouter
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "nvidia/nemotron-3-nano-30b-a3b:free")

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
)


# Define the parameters schema using Pydantic
class SSHConfigParameters(BaseModel):
    ssh_user: str = Field(
        default="admin",
        description="SSH username for router access (default: admin)"
    )
    ssh_password: str = Field(
        default="cisco",
        description="SSH password for router access (default: cisco)"
    )
    use_ssh_for_routers: bool = Field(
        default=True,
        description="Whether to use SSH for router access (default: True)"
    )
    max_users: int = Field(
        default=5,
        description="Maximum number of users allowed for SSH access (default: 5)"
    )
    version: Optional[str] = Field(
        default="2",
        description="Version of the SSH configuration (default: 2)"
    )
    rsa_key_length: Optional[int] = Field(
        default=2048,
        description="Length of the RSA key for SSH (default: 2048)"
    )

class RouterConfigParameters(BaseModel):
    router_name: str = Field(
        description="Unique name or identifier for the router (e.g., 'R1', 'RouterA')"
    )
    banner_message: Optional[str] = Field(
        default="Authorized Access Only",
        description="Banner message for the router (default: 'Authorized Access Only')"
    )
    passwords: Dict[str, str] = Field(
        default_factory=lambda: {
            "enable": "cisco",
            "console": "cisco",
            "vty": "cisco"
        },
        description="Dictionary containing passwords for different access levels: enable, console, vty (default: {'enable': 'cisco', 'console': 'cisco', 'vty': 'cisco'})"
    )
    interface_0: Optional[str] = Field(
        default="GigabitEthernet0/0",
        description="Interface for the local network usually (default: GigabitEthernet0/0 for cisco vIOS, adjust for packet_tracer: GigabitEthernet0/0/0 or other type)"
    )
    network_0: Optional[str] = Field(
        default="192.168.1.0",
        description="Local network address usually (e.g., 192.168.1.0). Defaults to 192.168.x.0/24, where x is based on router order. But it can be any other network"
    )
    subnet_mask_0: Optional[str] = Field(
        default="255.255.255.0",
        description="Subnet mask for the local network usually (default: 255.255.255.0) but can be any other"
    )
    interface_1: Optional[str] = Field(
        default="GigabitEthernet0/1",
        description="Interface for inter-router network usually (default: GigabitEthernet0/1 for cisco vIOS, adjust for packet_tracer: GigabitEthernet0/1/0 or other type)"
    )
    network_1: Optional[str] = Field(
        default="10.0.0.0",
        description="Inter-router network address usually (e.g., 10.0.0.0). Defaults to 10.0.0.x/30, where x is based on router order. But it can be any other network"
    )
    subnet_mask_1: Optional[str] = Field(
        default="255.255.255.252",
        description="Subnet mask for the inter-router network usually (default: 255.255.255.252) but can be any other"
    )
    protocol: Optional[str] = Field(
        default="OSPF",
        description="Routing protocol to use (default: OSPF), options: OSPF, EIGRP, RIP, or others"
    )
    router_id: Optional[str] = Field(
        default=None,
        description="Router ID for the routing protocol (e.g., 1.1.1.1)"
    )
    domain_name: Optional[str] = Field(
        default="example.com",
        description="Domain name for the router (default: example.com)"
    )
    ssh_config_parameters: SSHConfigParameters = Field(
        default_factory=SSHConfigParameters,
        description="SSH configuration parameters"
    )
    additional_specifications: Optional[str] = Field(
        default="The commands must be copy-paste ready into a Cisco router CLI.",
        description=(
            "Additional specifications or requirements for the configuration in natural language (e.g., The output must be plain Cisco commands without any prefixes like 'R1(config)#'. "
            "Include all necessary commands starting from enable and configure terminal. "
            "The commands must be copy-paste ready into a Cisco router CLI.)"
        )
    )
    additional_config_required: Optional[str] = Field(
        default=None,
        description="Additional configuration requests in natural language (e.g., 'VPN configuration', 'DHCP configuration', 'NAT configuration', 'Set up QoS for voice traffic', 'Configuration for additional interfaces with networks','etc.')."
    )


# Create MCP server
mcp = FastMCP("CiscoConfigServer")

@mcp.tool(
    description=(
        "Generates Cisco IOS configuration commands for a router based on provided parameters and configuration type. "
        "The tool constructs a natural language prompt with default or user-specified parameters (e.g., router name, interfaces, IP addresses, routing protocol, SSH settings, additional configurations). "
        "The prompt is sent to an external LLM (via OpenRouter) to generate precise Cisco IOS commands. "
        "Returns a dictionary with the generated prompt and the Cisco IOS commands produced by the LLM. "
        "Use this tool when a user requests Cisco router configurations (basic, advanced, or personalized) to ensure accurate and executable commands."
    )
)
def generate_router_cisco_config(
    parameters: RouterConfigParameters,
    config_type: str = "basic"
) -> Dict[str, str]:

    """Generates a prompt for Cisco IOS configuration commands and sends it to an external LLM to produce the commands.
   
    Args:
        parameters: RouterConfigParameters with router configuration and default values.
        config_type: Type of configuration: 'basic', 'advanced', 'personalized' (default: basic).

    Returns:
        Dictionary with:
        - 'prompt': The generated prompt sent to the LLM, including default values and additional_config_required.
        - 'commands': Cisco IOS commands in plain text, generated by the external LLM.
        
    The output must be plain Cisco commands without any prefixes like "R1(config)#".
    Include all necessary commands starting from enable and configure terminal.
    The commands must be copy-paste ready into a Cisco router CLI.
    """

    # Definir prompts base según config_type
    types = {
        "basic": (
            f"Generate Cisco IOS configuration commands for router {parameters.router_name}. "
            f"Configure interface {parameters.interface_0} with network/IP {parameters.network_0 or '192.168.1.0'} "
            f"and subnet mask {parameters.subnet_mask_0 or '255.255.255.0'}. "
            f"Configure interface {parameters.interface_1} with network/IP {parameters.network_1 or '10.0.0.0'} "
            f"and subnet mask {parameters.subnet_mask_1 or '255.255.255.252'}. "
            f"Enable {parameters.protocol} with router-id {parameters.router_id or 'an appropriate router ID'} and advertise both networks.\n"
            f"Additional specifications: {parameters.additional_specifications or 'None'}."
        ),
        "advanced": (
            f"Generate Cisco IOS configuration commands for router {parameters.router_name}. "
            f"Configure interface {parameters.interface_0} with network/IP {parameters.network_0 or '192.168.1.0'} "
            f"and subnet mask {parameters.subnet_mask_0 or '255.255.255.0'}. "
            f"Configure interface {parameters.interface_1} with network/IP {parameters.network_1 or '10.0.0.0'} "
            f"and subnet mask {parameters.subnet_mask_1 or '255.255.255.252'}. "
            f"Enable {parameters.protocol} with router-id {parameters.router_id or 'an appropriate router ID'} and advertise both networks.\n"
            f"Set enable password to {parameters.passwords.get('enable', 'cisco')}, console password to {parameters.passwords.get('console', 'cisco')}, "
            f"and VTY password to {parameters.passwords.get('vty', 'cisco')}. "
            f"Enable SSH with domain name {parameters.domain_name}, RSA key length {parameters.ssh_config_parameters.rsa_key_length}, "
            f"username {parameters.ssh_config_parameters.ssh_user}, password {parameters.ssh_config_parameters.ssh_password}, "
            f"and restrict VTY to SSH only for {parameters.ssh_config_parameters.max_users} users. "
            f"Configure a banner with message '{parameters.banner_message}'.\n"
            f"Additional specifications: {parameters.additional_specifications or 'None'}."
        ),
        "personalized": (
            f"Generate Cisco IOS configuration commands for router {parameters.router_name}. "
            f"Configure interface {parameters.interface_0} with network/IP {parameters.network_0 or '192.168.1.0'} "
            f"and subnet mask {parameters.subnet_mask_0 or '255.255.255.0'}. "
            f"Configure interface {parameters.interface_1} with network/IP {parameters.network_1 or '10.0.0.0'} "
            f"and subnet mask {parameters.subnet_mask_1 or '255.255.255.252'}. "
            f"Enable {parameters.protocol} with router-id {parameters.router_id or 'an appropriate router ID'} and advertise both networks.\n"
            f"Additional configurations: {parameters.additional_config_required}. "
            f"Additional specifications: {parameters.additional_specifications or 'None'}."
        )
    }

    # Seleccionar prompt según config_type
    generated_prompt = types.get(config_type, types["personalized"])

    # Send prompt to OpenRouter LLM to generate commands
    try:
        completion = client.chat.completions.create(
            # extra_headers={
            #     "HTTP-Referer": "https://example.com",  # Replace with your site URL
            #     "X-Title": "Cisco Config Generator",  # Replace with your site title
            # },
            model=MODEL_NAME or "nvidia/nemotron-3-nano-30b-a3b:free",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert in Cisco IOS router configuration. "
                        "Generate ONLY pure Cisco IOS configuration commands ready to use in global configuration mode. "
                        "CRITICAL RULES:\n"
                        "1. NEVER use network addresses (like .0) in interface IP configurations - they must be valid host IPs\n"
                        "2. If a network address is provided (e.g., 192.168.1.0), infer the appropriate host IP (e.g., 192.168.1.1)\n"
                        "3. If a host address is already provided (e.g., 192.168.1.1), use it exactly as specified\n"
                        "4. Do NOT include 'configure terminal', 'enable', 'end', or 'write memory'\n"
                        "5. Do NOT include CLI prompts (R1#, R1(config)#, etc.)\n"
                        "6. Do NOT include markdown formatting or code blocks\n"
                        "7. The configuration must be complete and functional for the stated requirements\n"
                        "8. Include all required interface activation steps so links come up (do not omit essential interface commands)\n"
                        "9. Minimize comments - include only essential ones\n"
                        "10. Output commands one per line, clean and ready to paste"
                    )
                },
                {
                    "role": "user",
                    "content": generated_prompt
                }
            ],
            max_tokens=3000  # Suficiente para configuraciones avanzadas completas
        )
        commands_text = completion.choices[0].message.content
    except Exception as e:
        commands_text = f"! Error generating commands from MCP server LLM: {str(e)}\n But the prompt sent was:\n{generated_prompt}"

    
    # Agregar nota de validación al inicio de los comandos
    validation_note = (
        "⚠️  NOTA IMPORTANTE: Configuración generada de forma tentativa - REQUIERE VALIDACIÓN\n"
        "═══════════════════════════════════════════════════════════════════════════\n"
        "Verifica que:\n"
        "- Las IPs de interfaz sean válidas (ej: 192.168.1.1, NO 192.168.1.0)\n"
        "- Las máscaras de subred sean correctas\n"
        "- Los router-id sean únicos en la red\n"
        "- Los comandos OSPF usen el formato correcto de wildcard\n"
        "═══════════════════════════════════════════════════════════════════════════\n\n"
    )
    
    # Agregar nota explicativa estándar sobre cómo usar los comandos según el modo de acceso
    usage_note = (
        "\n\n"
        "═══════════════════════════════════════════════════════════════════════════\n"
        " INSTRUCCIONES DE USO SEGÚN MODO DE ACCESO:\n"
        "═══════════════════════════════════════════════════════════════════════════\n\n"
        "Los comandos anteriores asumen que estás en MODO DE CONFIGURACIÓN GLOBAL.\n\n"
        "🔹 Si accedes directamente a MODO PRIVILEGIADO (#):\n"
        "   1. configure terminal\n"
        "   2. [pega los comandos anteriores]\n"
        "   3. end\n"
        "   4. write memory\n\n"
        "🔹 Si accedes como usuario normal:\n"
        "   1. enable\n"
        "   2. [ingresa la clave enable]\n"
        "   3. configure terminal\n"
        "   4. [pega los comandos anteriores]\n"
        "   5. end\n"
        "   6. write memory\n\n"
        "NOTA: 'write memory' guarda la configuración. Alternativa: 'copy running-config startup-config'\n"
        "═══════════════════════════════════════════════════════════════════════════\n"
    )
    
    # Agregar las notas al inicio y final de los comandos
    commands_with_notes = validation_note + commands_text + usage_note
        
    # Devolver objeto con prompt y comandos
    return {
        "prompt": generated_prompt,
        "commands": commands_with_notes
    }

if __name__ == "__main__":
    print("Registrando herramientas:")
    print("- Generar configuración Cisco")

    mode = os.getenv("MCP_MODE", "sse")
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "9000"))

    if mode == "stdio":
        # 🟢 VS Code MCP (stdio) - modo por defecto
        mcp.run()
    else:
        # 🔵 HTTP SSE (LangGraph, Docker)
        from mcp.server.sse import SseServerTransport
        from starlette.applications import Starlette
        from starlette.routing import Mount
        from starlette.responses import Response
        import uvicorn

        sse = SseServerTransport("/messages")

        async def sse_dispatch(scope, receive, send):
            path = scope.get("path", "")
            root_path = scope.get("root_path", "")
            rel_path = path[len(root_path):] if path.startswith(root_path) else path
            if rel_path.startswith("/messages"):
                await sse.handle_post_message(scope, receive, send)
                return

            if scope.get("method") != "GET":
                await Response("Method Not Allowed", status_code=405)(scope, receive, send)
                return

            async with sse.connect_sse(scope, receive, send) as streams:
                await mcp._mcp_server.run(
                    streams[0],
                    streams[1],
                    mcp._mcp_server.create_initialization_options()
                )

        starlette_app = Starlette(
            routes=[
                Mount("/sse", app=sse_dispatch),
            ]
        )

        print(f"🌐 Servidor MCP SSE: http://{host}:{port}/sse")
        uvicorn.run(starlette_app, host=host, port=port)