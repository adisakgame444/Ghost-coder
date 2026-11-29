import json
import re
import os
import ast
from typing import List, Dict
from providers.ollama_client import OllamaClient
from tools.base import ToolRegistry
from agent.prompts import SYSTEM_PROMPT

# Enable Windows ANSI colors
os.system('')

class Colors:
    CYAN = "\033[96m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    RESET = "\033[0m"
    BOLD = "\033[1m"

class GhostCoderAgent:
    def __init__(self, provider: OllamaClient, tools: ToolRegistry, model: str = None):
        self.provider = provider
        self.tools = tools
        self.model = model or provider.default_model
        self.history: List[Dict[str, str]] = []
        self.file_history: Dict[str, List[str]] = {}
        self.last_shell_output: str = ""
        self.last_shell_had_error: bool = False
        self._init_system_prompt()

    def _init_system_prompt(self):
        tools_doc = self.tools.format_tools_prompt()
        sys_content = SYSTEM_PROMPT.replace("{TOOLS_LIST}", tools_doc)
        self.history = [{"role": "system", "content": sys_content}]

    def reset_conversation(self):
        self.file_history = {}
        self.last_shell_output = ""
        self.last_shell_had_error = False
        self._init_system_prompt()

    def execute_user_query(self, user_input: str, max_turns: int = 12) -> str:
        """Run the ReAct agent loop with anti-loop, anti-cheating, and autonomous verification guards."""
        self.history.append({"role": "user", "content": user_input})

        current_turn = 0
        while current_turn < max_turns:
            current_turn += 1
            print(f"{Colors.CYAN}[Ghost-Coder Thinking... (Turn {current_turn}/{max_turns})]{Colors.RESET}")
            
            response_text = self.provider.chat(self.history, model=self.model)
            tool_calls = self._extract_tool_calls(response_text)
            
            if not tool_calls:
                # Check Verification Guard before allowing the agent to exit
                action_keywords = ["เขียน", "สคริปต์", "run_shell", "ทดสอบ", "เจาะ", "รัน", "attack", "exploit", "test", "audit", "แก้"]
                user_wants_action = any(k in user_input.lower() for k in action_keywords)

                if user_wants_action and current_turn < max_turns:
                    # 1. Guard: Check if run_shell was ever executed
                    shell_ever_run = any("Observation from run_shell" in h.get("content", "") for h in self.history)
                    if not shell_ever_run:
                        print(f"{Colors.RED}⚠️  [Verification Guard]: Model attempted to finish without running code. Forcing run_shell...{Colors.RESET}")
                        self.history.append({
                            "role": "user",
                            "content": "[System Enforcement]: You have NOT executed the script using `run_shell` yet! You are strictly forbidden from concluding without running the code. You MUST call `run_shell` now to test the script and observe real STDOUT."
                        })
                        continue

                    # 2. Guard: Check if the last shell run failed with an unhandled exception
                    if self.last_shell_had_error:
                        print(f"{Colors.RED}⚠️  [Verification Guard]: Model attempted to exit while script was still broken. Forcing self-healing...{Colors.RESET}")
                        self.history.append({
                            "role": "user",
                            "content": "[System Enforcement]: The script is still FAILING with an error from the last run! You are strictly forbidden from giving up or providing a final summary while the code is broken. You MUST call `write_file` to fix the code, then `run_shell` to verify it works."
                        })
                        continue

                    # 3. Guard: Anti-Slacking Check for Test Suites (prevent testing only happy paths)
                    test_files_with_only_happy_path = []
                    for p, contents in self.file_history.items():
                        if "test" in p.lower() and contents:
                            latest_c = contents[-1]
                            has_neg = any(neg in latest_c for neg in [
                                "assertFalse", "assert not", "== False", "is False", "assertRaises", "assertNotEqual"
                            ])
                            if not has_neg:
                                test_files_with_only_happy_path.append(p)

                    if test_files_with_only_happy_path and current_turn < max_turns - 1:
                        target_test_file = test_files_with_only_happy_path[0]
                        print(f"{Colors.RED}⚠️  [Verification Guard]: Test suite in {target_test_file} only tested happy path. Forcing negative test cases...{Colors.RESET}")
                        self.history.append({
                            "role": "user",
                            "content": f"[System Enforcement]: Incomplete Testing in '{target_test_file}'! Your test suite only asserts positive/valid cases. A real security audit MUST test negative cases (e.g. invalid signature, tampered data) and assert they return False or raise an exception. Update '{target_test_file}' to add negative assertions, then run `run_shell` to verify."
                        })
                        continue

                # No tool call and passed all verification checks, final response
                self.history.append({"role": "assistant", "content": response_text})
                return response_text

            self.history.append({"role": "assistant", "content": response_text})

            # Execute every tool call found in this turn
            for tool_call in tool_calls:
                tool_name = tool_call.get("tool")
                args = tool_call.get("args", {})

                # Ensure args is a dictionary mapping (fixes: argument after ** must be a mapping)
                if isinstance(args, str):
                    if tool_name == "run_shell":
                        args = {"command": args}
                    elif tool_name in ("read_file", "delete_file"):
                        args = {"path": args}
                    elif tool_name == "scan_vulnerabilities":
                        args = {"target_path_or_code": args}
                    elif tool_name == "query_security_knowledge":
                        args = {"topic_or_cwe": args}
                    else:
                        args = {"arg": args}
                elif isinstance(args, dict):
                    # Normalize common parameter name synonyms
                    if "filename" in args and "path" not in args:
                        args["path"] = args.pop("filename")
                    if "file" in args and "path" not in args:
                        args["path"] = args.pop("file")
                    if "filepath" in args and "path" not in args:
                        args["path"] = args.pop("filepath")
                    if "cmd" in args and "command" not in args:
                        args["command"] = args.pop("cmd")
                    if "shell" in args and "command" not in args:
                        args["command"] = args.pop("shell")
                else:
                    args = {}

                print(f"{Colors.YELLOW}🛠️  [Executing Tool: {tool_name}]{Colors.RESET} args={args}")

                tool = self.tools.get(tool_name)
                if not tool:
                    obs = f"Error: Tool '{tool_name}' not found."
                else:
                    skip_execution = False
                    if tool_name == "write_file":
                        p = args.get("path", "")
                        c = args.get("content", "")

                        # Anti-Cheating Check 1: Detect duplicate identical classes (e.g. Vulnerable vs Secure with copy-pasted code)
                        cheating_err = self._detect_identical_classes(c)
                        if cheating_err:
                            obs = cheating_err
                            skip_execution = True

                        # Anti-Loop Check 2: prevent writing identical code repeatedly
                        if not skip_execution and p and c and p in self.file_history:
                            past_writes = self.file_history[p]
                            if past_writes and past_writes[-1].strip() == c.strip():
                                obs = ("[Anti-Loop Intercept]: You are trying to write the EXACT SAME code to this file without making any changes! "
                                       "Re-saving identical code is prohibited. Either modify the logic or proceed to your final summary.")
                                skip_execution = True

                    if not skip_execution:
                        try:
                            obs = str(tool.run(**args))
                            if tool_name == "write_file":
                                p = args.get("path", "")
                                c = args.get("content", "")
                                if p and c:
                                    self.file_history.setdefault(p, []).append(c)
                        except Exception as e:
                            obs = f"[Tool Error in {tool_name}]: {e}"

                # Update shell execution status
                if tool_name == "run_shell":
                    self.last_shell_output = obs
                    obs_lower = obs.lower()
                    self.last_shell_had_error = any(err in obs_lower for err in [
                        "traceback", "syntaxerror", "indentationerror", "typeerror",
                        "nameerror", "keyerror", "valueerror", "indexerror", "attributeerror", "error:"
                    ])

                # Intelligent autonomous guidance hints
                obs_lower = obs.lower()
                if "no such file or directory" in obs_lower or "can't open file" in obs_lower:
                    obs += "\n[Autonomous Guidance: The target file is missing. Do not ask the user! Call `write_file` now to generate the complete script first.]"
                elif "indentationerror" in obs_lower:
                    obs += "\n[Autonomous Guidance: IndentationError detected! You wrote empty function or only comments. Call `write_file` now to write real executable Python statements inside the function.]"
                elif "syntaxerror: cannot delete function call" in obs_lower:
                    obs += "\n[Autonomous Guidance: SyntaxError 'cannot delete function call' detected! In Python, 'del' cannot be used on a function call like dict.get(). To delete builtins, simply pass an empty dict: {'__builtins__': {}} or use dict.pop(key, None). Call `write_file` to fix this now.]"
                elif "syntaxerror" in obs_lower:
                    obs += "\n[Autonomous Guidance: Python SyntaxError detected! Check syntax carefully (e.g. unterminated strings, illegal del statements, or quote conflicts). Use `write_file` to fix the syntax now!]"
                elif "keyerror" in obs_lower:
                    obs += "\n[Autonomous Guidance: KeyError detected! The key does not exist in the dictionary. Use dict.get(key) or dict.pop(key, None) to avoid KeyError, or initialize a clean dictionary.]"
                elif "(command executed successfully with no output)" in obs_lower:
                    obs += ("\n[Autonomous Guidance: The script ran successfully with no output (Exit Code 0)! "
                            "If this script used `assert` statements, all assertions passed cleanly. "
                            "If you need visible confirmation, call `write_file` to add `print('All tests passed successfully!')` at the bottom, "
                            "or conclude your final summary now.]")

                # Print brief preview of observation
                obs_preview = obs[:250] + "..." if len(obs) > 250 else obs
                print(f"{Colors.GREEN}👁️  [Observation]:{Colors.RESET} {obs_preview}\n")

                # Feed back observation to history
                self.history.append({"role": "user", "content": f"Observation from {tool_name}:\n{obs}"})

        # If turn limit reached, get final summary
        final_response = self.provider.chat(self.history, model=self.model)
        self.history.append({"role": "assistant", "content": final_response})
        return final_response

    def _detect_identical_classes(self, content: str) -> str:
        """AST check: Detect if the model copy-pasted identical method bodies between compared classes."""
        try:
            tree = ast.parse(content)
        except Exception:
            return ""

        classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
        if len(classes) >= 2:
            for i in range(len(classes)):
                for j in range(i + 1, len(classes)):
                    c1, c2 = classes[i], classes[j]
                    c1_n, c2_n = c1.name.lower(), c2.name.lower()

                    is_comparison = (
                        ("vulnerable" in c1_n or "vulnerable" in c2_n) or
                        ("secure" in c1_n or "secure" in c2_n) or
                        ("safe" in c1_n or "safe" in c2_n) or
                        (c1_n.replace("secure", "").replace("vulnerable", "") == c2_n.replace("secure", "").replace("vulnerable", ""))
                    )

                    if is_comparison:
                        m1 = {n.name: n for n in c1.body if isinstance(n, ast.FunctionDef)}
                        m2 = {n.name: n for n in c2.body if isinstance(n, ast.FunctionDef)}

                        common_methods = [m for m in (set(m1.keys()) & set(m2.keys())) if m != "__init__"]
                        if not common_methods:
                            common_methods = list(set(m1.keys()) & set(m2.keys()))

                        for method_name in common_methods:
                            dump1 = ast.dump(m1[method_name])
                            dump2 = ast.dump(m2[method_name])
                            if dump1 == dump2:
                                return (f"[Anti-Cheating Intercept]: REJECTED! You wrote IDENTICAL implementation code for method '{method_name}()' "
                                        f"in both '{c1.name}' and '{c2.name}'! When comparing vulnerable vs secure systems, you MUST implement "
                                        f"genuinely different logic (e.g. vulnerable has timing or delimiter flaw, secure has constant-time comparison "
                                        f"and proper sanitization). Do NOT copy-paste identical code!")
        return ""

    def _extract_tool_calls(self, text: str) -> List[dict]:
        """Extract all JSON tool calls from markdown code blocks, raw JSON, or resilient fallback."""
        calls = []

        # 1. Check if whole response or stripped text is valid JSON directly
        cleaned = text.strip()
        if cleaned.startswith("{") and cleaned.endswith("}"):
            try:
                data = json.loads(cleaned)
                parsed = self._normalize_tool_dict(data)
                if parsed:
                    return parsed
            except Exception:
                pass

        # 2. Check ```json ... ``` blocks
        matches = re.findall(r"```(?:json)?\s*({[\s\S]*?})\s*```", text)
        for m in matches:
            try:
                data = json.loads(m)
                parsed = self._normalize_tool_dict(data)
                if parsed:
                    calls.extend(parsed)
            except Exception:
                continue

        # 3. Match balanced curly braces { ... } to handle nested JSON objects reliably
        if not calls:
            start = -1
            depth = 0
            for i, char in enumerate(text):
                if char == '{':
                    if depth == 0:
                        start = i
                    depth += 1
                elif char == '}':
                    depth -= 1
                    if depth == 0 and start != -1:
                        snippet = text[start:i+1]
                        try:
                            data = json.loads(snippet)
                            parsed = self._normalize_tool_dict(data)
                            if parsed:
                                calls.extend(parsed)
                        except Exception:
                            pass
                        start = -1

        if not calls:
            # 4. Resilient Fallback: Regex extraction for tools if JSON was slightly malformed
            calls.extend(self._extract_fallback_tool_calls(text))

        return calls

    def _normalize_tool_dict(self, data: dict) -> List[dict]:
        """Normalize varied JSON formats from LLMs into standard tool call dicts."""
        res = []
        if not isinstance(data, dict):
            return res

        # Format A: {"tool": "write_file", "args": {...}}
        if "tool" in data:
            args = data.get("args", {})
            if isinstance(args, str):
                tool_name = data["tool"]
                if tool_name == "run_shell":
                    args = {"command": args}
                elif tool_name in ("read_file", "delete_file"):
                    args = {"path": args}
                elif tool_name == "scan_vulnerabilities":
                    args = {"target_path_or_code": args}
                else:
                    args = {"arg": args}
            elif not args:
                args = {k: v for k, v in data.items() if k != "tool"}
            res.append({"tool": data["tool"], "args": args})
            return res

        # Format B: {"write_file": {...}, "run_shell": "python ..."}
        for tool_name in self.tools.tools.keys():
            if tool_name in data:
                val = data[tool_name]
                if isinstance(val, dict):
                    res.append({"tool": tool_name, "args": val})
                elif isinstance(val, str):
                    if tool_name == "run_shell":
                        res.append({"tool": tool_name, "args": {"command": val}})
                    elif tool_name in ("read_file", "delete_file"):
                        res.append({"tool": tool_name, "args": {"path": val}})
                    elif tool_name == "scan_vulnerabilities":
                        res.append({"tool": tool_name, "args": {"target_path_or_code": val}})

        return res

    def _extract_fallback_tool_calls(self, text: str) -> List[dict]:
        """Extract tools when JSON formatting has unescaped quotes, or model wrote Python pseudo-code calls."""
        fallback = []

        # 1. Python pseudo-code call syntax fallback: write_file(path="...", content="""...""")
        py_write = re.search(r'write_file\s*\(\s*(?:path|filename)\s*=\s*["\']([^"\']+)["\']\s*,\s*content\s*=\s*("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"[^"]*"|\'[^\']*\')', text)
        if py_write:
            p_val = py_write.group(1)
            c_val = py_write.group(2)
            if c_val.startswith('"""') or c_val.startswith("'''"):
                c_val = c_val[3:-3]
            elif c_val.startswith('"') or c_val.startswith("'"):
                c_val = c_val[1:-1]
            fallback.append({"tool": "write_file", "args": {"path": p_val, "content": c_val.strip()}})

        # 2. Python pseudo-code call syntax fallback: run_shell(command="...")
        py_shell = re.search(r'run_shell\s*\(\s*(?:command|cmd)\s*=\s*["\']([^"\']+)["\']', text)
        if py_shell:
            fallback.append({"tool": "run_shell", "args": {"command": py_shell.group(1)}})

        # 3. Standard regex extraction if raw JSON had unescaped quotes or nested code
        if not fallback:
            if "write_file" in text:
                path_m = re.search(r'["\'](?:path|filename)["\']\s*:\s*["\']([^"\']+)["\']', text)
                content_m = re.search(r'["\']content["\']\s*:\s*["\']([\s\S]*?)(?:["\']\s*\}\s*\}|["\']\s*\}\s*```|["\']\s*\}\s*$)', text)
                if path_m and content_m:
                    raw_c = content_m.group(1).replace(r'\"', '"').replace(r'\t', '\t')
                    fallback.append({"tool": "write_file", "args": {"path": path_m.group(1), "content": raw_c}})

            if "run_shell" in text:
                cmd_m = re.search(r'["\'](?:command|cmd)["\']\s*:\s*"([^"]+)"', text)
                if cmd_m:
                    fallback.append({"tool": "run_shell", "args": {"command": cmd_m.group(1)}})

            if "scan_vulnerabilities" in text:
                target_m = re.search(r'"target_path_or_code"\s*:\s*"([^"]+)"', text)
                if target_m:
                    fallback.append({"tool": "scan_vulnerabilities", "args": {"target_path_or_code": target_m.group(1)}})

        # 4. Auto-wrap markdown python code block into write_file if model answered in text
        if not fallback:
            code_blocks = re.findall(r"```(?:python)?\s*([\s\S]*?)```", text)
            if code_blocks:
                target_path = None
                path_match = re.search(r'(?:workspace/|workspace\\)([a-zA-Z0-9_\-\.]+)\.py', text)
                if not path_match:
                    for h in reversed(self.history):
                        if h.get("role") == "user":
                            pm = re.search(r'(?:workspace/|workspace\\)([a-zA-Z0-9_\-\.]+)\.py', h.get("content", ""))
                            if pm:
                                target_path = f"workspace/{pm.group(1)}.py"
                                break
                else:
                    target_path = f"workspace/{path_match.group(1)}.py"

                if target_path:
                    best_code = max(code_blocks, key=len)
                    fallback.append({"tool": "write_file", "args": {"path": target_path, "content": best_code.strip()}})

        return fallback