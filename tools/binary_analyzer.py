import math
import struct
import hashlib
from tools.base import ToolRegistry
from tools.file_ops import resolve_workspace_path

def compute_entropy(data: bytes) -> float:
    """Calculate Shannon entropy of byte data (0.0 to 8.0). Values > 7.0 typically indicate encryption or compression/packing."""
    if not data:
        return 0.0
    entropy = 0.0
    for x in range(256):
        p_x = float(data.count(x)) / len(data)
        if p_x > 0:
            entropy += - p_x * math.log(p_x, 2)
    return round(entropy, 3)

def analyze_binary(file_path: str) -> str:
    """Analyze a binary file (PE Windows .exe/.dll or ELF Linux) to extract architecture, sections, and entropy."""
    try:
        p = resolve_workspace_path(file_path)
    except PermissionError as e:
        return f"[Security Guard]: {e}"
    if not p.exists() or not p.is_file():
        return f"Error: Binary file '{file_path}' not found."

    data = p.read_bytes()
    file_size = len(data)
    entropy = compute_entropy(data)

    info = [
        f"=== Binary Analysis: {p.name} ===",
        f"Size: {file_size:,} bytes",
        f"Overall Entropy: {entropy} / 8.0 " + ("(HIGH: Likely packed/encrypted!)" if entropy > 7.1 else "(Normal)"),
    ]

    # Check PE Header (Windows)
    if data.startswith(b"MZ") and len(data) > 0x40:
        pe_offset = struct.unpack_from("<I", data, 0x3C)[0]
        if pe_offset + 4 < len(data) and data[pe_offset:pe_offset+4] == b"PE\x00\x00":
            machine = struct.unpack_from("<H", data, pe_offset + 4)[0]
            num_sections = struct.unpack_from("<H", data, pe_offset + 6)[0]
            machine_name = {0x014c: "x86 (32-bit)", 0x8664: "x64 (64-bit)", 0xAA64: "ARM64"}.get(machine, f"Unknown (0x{machine:04x})")
            info.append(f"Format: Windows PE Executable ({machine_name})")
            info.append(f"Sections Count: {num_sections}")

            # Parse section headers
            opt_header_size = struct.unpack_from("<H", data, pe_offset + 20)[0]
            sec_start = pe_offset + 24 + opt_header_size
            info.append("\nSections:")
            for i in range(min(num_sections, 12)):
                pos = sec_start + (i * 40)
                if pos + 40 <= len(data):
                    sec_name = data[pos:pos+8].rstrip(b"\x00").decode("latin-1", errors="ignore")
                    vsize = struct.unpack_from("<I", data, pos + 8)[0]
                    rsize = struct.unpack_from("<I", data, pos + 16)[0]
                    raw_ptr = struct.unpack_from("<I", data, pos + 20)[0]
                    sec_data = data[raw_ptr:raw_ptr+rsize] if raw_ptr + rsize <= len(data) else b""
                    sec_ent = compute_entropy(sec_data) if sec_data else 0.0
                    info.append(f"  - {sec_name:<8} VirtualSize: 0x{vsize:06x} RawSize: 0x{rsize:06x} Entropy: {sec_ent}")

    # Check ELF Header (Linux)
    elif data.startswith(b"\x7fELF"):
        elf_class = "64-bit" if data[4] == 2 else "32-bit"
        info.append(f"Format: Linux ELF ({elf_class})")

    else:
        info.append("Format: Generic Raw Binary / Unknown Executable Header")

    return "\n".join(info)

def extract_strings(file_path: str, min_length: int = 4, max_results: int = 100) -> str:
    """Extract printable ASCII and Unicode strings from a binary file."""
    try:
        p = resolve_workspace_path(file_path)
    except PermissionError as e:
        return f"[Security Guard]: {e}"
    if not p.exists() or not p.is_file():
        return f"Error: File '{file_path}' not found."

    data = p.read_bytes()
    strings_found = []

    # ASCII extraction
    current = []
    for b in data:
        if 32 <= b <= 126:
            current.append(chr(b))
        else:
            if len(current) >= min_length:
                strings_found.append("".join(current))
            current = []
            if len(strings_found) >= max_results:
                break

    lines = [f"=== Extracted Strings from {p.name} (showing up to {max_results}) ==="]
    # Filter for interesting strings (URLs, IPs, registry, file extensions, API names)
    interesting = []
    for s in strings_found:
        low = s.lower()
        if any(keyword in low for keyword in ["http", "https", "socket", "connect", ".exe", ".dll", "cmd.exe", "powershell", "password", "token", "key", "admin"]):
            interesting.append(f"[!] {s}")
        else:
            interesting.append(f"    {s}")

    lines.extend(interesting[:max_results])
    return "\n".join(lines)

def compute_hashes(file_path: str) -> str:
    """Calculate MD5, SHA-1, and SHA-256 hashes of a file."""
    try:
        p = resolve_workspace_path(file_path)
    except PermissionError as e:
        return f"[Security Guard]: {e}"
    if not p.exists() or not p.is_file():
        return f"Error: File '{file_path}' not found."

    data = p.read_bytes()
    md5 = hashlib.md5(data).hexdigest()
    sha1 = hashlib.sha1(data).hexdigest()
    sha256 = hashlib.sha256(data).hexdigest()

    return (
        f"=== Hashes for {p.name} ===\n"
        f"MD5:    {md5}\n"
        f"SHA-1:  {sha1}\n"
        f"SHA256: {sha256}\n"
    )

def register_binary_tools(registry: ToolRegistry):
    registry.register(
        "analyze_binary",
        "Inspect PE/ELF binary headers, architecture, sections, and entropy.",
        analyze_binary,
        "file_path: str"
    )
    registry.register(
        "extract_strings",
        "Extract printable ASCII strings from binary to find hidden URLs, tokens, commands.",
        extract_strings,
        "file_path: str, min_length: int (default 4)"
    )
    registry.register(
        "compute_hashes",
        "Compute MD5, SHA-1, and SHA-256 hashes of a file.",
        compute_hashes,
        "file_path: str"
    )
