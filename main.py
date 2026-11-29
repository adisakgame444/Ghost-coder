import sys
import os
from pathlib import Path

# Enable ANSI colors in Windows CMD / PowerShell
if os.name == "nt":
    os.system('')

from config import DEFAULT_MODEL, OLLAMA_BASE_URL, WORKSPACE_DIR, CONFIRM_SHELL, ALLOW_FILE_DELETE
from providers.ollama_client import OllamaClient
from tools import build_default_registry
from agent.core import GhostCoderAgent, Colors

BANNER = f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════════════════════════╗
║   ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗                          ║
║  ██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝                          ║
║  ██║  ███╗███████║██║   ██║███████╗   ██║     CODER                   ║
║  ██║   ██║██╔══██║██║   ██║╚════██║   ██║     Autonomous RE & Intel   ║
║  ╚██████╔╝██║  ██║╚██████╔╝███████║   ██║     Zero-Cost Local AI      ║
║   ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝                             ║
╚═══════════════════════════════════════════════════════════════════════╝{Colors.RESET}
  Workspace : {Colors.YELLOW}{WORKSPACE_DIR}{Colors.RESET}
  Safety    : {Colors.GREEN}Workspace Jail ON{Colors.RESET} | {Colors.GREEN if CONFIRM_SHELL else Colors.YELLOW}Shell Confirm {'ON' if CONFIRM_SHELL else 'OFF'}{Colors.RESET} | {Colors.GREEN if not ALLOW_FILE_DELETE else Colors.YELLOW}File Delete {'BLOCKED' if not ALLOW_FILE_DELETE else 'CONFIRM'}{Colors.RESET}
  Commands  : {Colors.GREEN}/help, /models, /tools, /clear, /exit{Colors.RESET}
"""

def print_help():
    print(f"""
{Colors.YELLOW}Commands:{Colors.RESET}
  {Colors.GREEN}/models{Colors.RESET}       List models available in local Ollama
  {Colors.GREEN}/model <name>{Colors.RESET} Switch active Ollama model
  {Colors.GREEN}/tools{Colors.RESET}        List loaded Reverse Engineering & Code tools
  {Colors.GREEN}/clear{Colors.RESET}        Clear conversation memory
  {Colors.GREEN}/exit{Colors.RESET}         Quit Ghost-Coder

{Colors.YELLOW}Example Queries:{Colors.RESET}
  - "Deobfuscate the script in workspace/sample.js"
  - "Analyze binary file workspace/app.exe and check if it's packed"
  - "Extract strings and find potential API keys or URLs in target.bin"
  - "Write a Python script to monitor TCP connections"
""")

def main():
    print(BANNER)
    
    provider = OllamaClient()
    registry = build_default_registry()

    # Check Ollama connection
    local_models = []
    if not provider.is_available():
        print(f"{Colors.RED}[!] Warning: Ollama service is not running at {OLLAMA_BASE_URL}{Colors.RESET}")
        print(f"{Colors.YELLOW}    To start Ollama, run:{Colors.RESET} ollama serve")
        print(f"{Colors.YELLOW}    To download model:{Colors.RESET} ollama pull {DEFAULT_MODEL}\n")
    else:
        local_models = provider.list_local_models()
        print(f"{Colors.GREEN}[✓] Connected to local Ollama!{Colors.RESET}")
        print(f"    Available models: {Colors.CYAN}{', '.join(local_models) if local_models else 'None'}{Colors.RESET}")

    # Auto-select downloaded model if DEFAULT_MODEL is missing or was deleted
    active_model = DEFAULT_MODEL
    if local_models:
        if active_model not in local_models:
            active_model = local_models[0]
    print(f"    Active model    : {Colors.GREEN}{active_model}{Colors.RESET}\n")

    agent = GhostCoderAgent(provider=provider, tools=registry, model=active_model)

    while True:
        try:
            user_input = input(f"{Colors.BLUE}Ghost-Coder>{Colors.RESET} ").strip()
            if not user_input:
                continue

            if user_input == "/exit":
                print(f"{Colors.YELLOW}Goodbye, Operative.{Colors.RESET}")
                break
            elif user_input == "/help":
                print_help()
                continue
            elif user_input == "/tools":
                print(f"\n{Colors.YELLOW}Registered Tools:{Colors.RESET}")
                print(registry.format_tools_prompt())
                print()
                continue
            elif user_input == "/models":
                models = provider.list_local_models()
                print(f"\n{Colors.CYAN}Local Ollama Models:{Colors.RESET} {models}\n")
                continue
            elif user_input.startswith("/model "):
                selected_model = user_input.split(" ", 1)[1].strip()
                agent.model = selected_model
                print(f"{Colors.GREEN}[✓] Switched active model to: {selected_model}{Colors.RESET}\n")
                continue
            elif user_input == "/clear":
                agent.reset_conversation()
                print(f"{Colors.GREEN}[✓] Conversation reset.{Colors.RESET}\n")
                continue

            # Run agent loop
            response = agent.execute_user_query(user_input)
            print(f"\n{Colors.CYAN}Ghost-Coder:{Colors.RESET}\n{response}\n")

        except KeyboardInterrupt:
            print("\nInterrupted.")
            break
        except Exception as e:
            print(f"{Colors.RED}[Error]: {e}{Colors.RESET}")

if __name__ == "__main__":
    main()
