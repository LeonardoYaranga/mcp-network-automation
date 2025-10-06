from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from typing import Optional, Dict
from openai import OpenAI
from dotenv import load_dotenv
import os

# Configurar cliente de OpenRouter
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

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
        default=SSHConfigParameters(),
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
            f"Generate Cisco IOS configuration commands for router {parameters.router_name}."
            f"Configure interface {parameters.interface_0} with IP {parameters.network_0 or 'an appropriate IP address'} "
            f"and subnet mask {parameters.subnet_mask_0 or 'an appropriate subnet mask'}. "
            f"Configure interface {parameters.interface_1} with IP {parameters.network_1 or 'an appropriate IP address'} "
            f"Enable {parameters.protocol} with router-id {parameters.router_id or 'an appropriate router ID'} "
            f"and the networks needed. "
            f"Save the configuration."
            f"Additional specifications: {parameters.additional_specifications or 'None'}."
        ),
        "advanced": (
            f"Generate Cisco IOS configuration commands for router {parameters.router_name}."
            f"Configure interface {parameters.interface_0} with IP {parameters.network_0 or 'an appropriate IP address'} "
            f"and subnet mask {parameters.subnet_mask_0 or 'an appropriate subnet mask'}. "
            f"Configure interface {parameters.interface_1} with IP {parameters.network_1 or 'an appropriate IP address'} "
            f"Enable {parameters.protocol} with router-id {parameters.router_id or 'an appropriate router ID'} "
            f"and the networks needed. "
            f"Set enable password to {parameters.passwords.get('enable', 'cisco')}, console password to {parameters.passwords.get('console', 'cisco')}, "
            f"and VTY password to {parameters.passwords.get('vty', 'cisco')}. "
            f"Enable SSH with domain name {parameters.domain_name}, RSA key length {parameters.ssh_config_parameters.rsa_key_length}, "
            f"username {parameters.ssh_config_parameters.ssh_user}, password {parameters.ssh_config_parameters.ssh_password}, "
            f"and restrict VTY to SSH only for {parameters.ssh_config_parameters.max_users} users. "
            f"Configure a banner with message '{parameters.banner_message}'. Save the configuration."
            f"Additional specifications: {parameters.additional_specifications or 'None'}."

        ),
        "personalized": (
            f"Generate Cisco IOS configuration commands for router {parameters.router_name}."
            f"Configure interface {parameters.interface_0} with IP {parameters.network_0 or 'an appropriate IP address'} "
            f"and subnet mask {parameters.subnet_mask_0 or 'an appropriate subnet mask'}. "
            f"Configure interface {parameters.interface_1} with IP {parameters.network_1 or 'an appropriate IP address'} "
            f"Enable {parameters.protocol} with router-id {parameters.router_id or 'an appropriate router ID'} "
            f"and the networks needed. "
            f"and also do the following additional configurations: {parameters.additional_config_required}. "
            f"Save the configuration."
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
            model="deepseek/deepseek-r1-0528-qwen3-8b:free", #"x-ai/grok-4-fast:free",  
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert in network configuration for Cisco routers."
                },
                {
                    "role": "user",
                    "content": generated_prompt
                }
            ]
        )
        commands_text = completion.choices[0].message.content
    except Exception as e:
        commands_text = f"! Error generating commands from MCP server LLM: {str(e)}\n But the prompt sent was:\n{generated_prompt}"
        
    # Devolver objeto con prompt y comandos
    return {
        "prompt": generated_prompt,
        "commands": commands_text
    }

if __name__ == "__main__":
    mcp.run()