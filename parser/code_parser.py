import re
from dataclasses import dataclass

@dataclass
class ParsedCode:
    raw: str
    language: str
    chunks: list[dict]
    file_hint: str
    
def detect_language(code: str) -> str:
    """Simple heuristic language detection"""
    if re.search(r'def |import |:\s*$', code): return "python"
    if re.search(r'function |const |=>|require\(', code): return "javascript"
    if re.search(r'public class|void |System\.out', code): return "java"
    if re.search(r'func |package main|:=', code): return "go"
    return "unknown"

def chunk_by_function(code: str, language: str) -> list[dict]:
    """ 
    Split code into function/class-level chunks.
    Falls back to fixed-size chunks for unknown languages.
    """
    
    chunks = []
    
    if language == "python":
        # Match function and class definitions
        
        pattern = re.compile(r'^(def |class )\s*(\w+)', re.MULTILINE)
        matches = list(pattern.finditer(code))
        
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(code)
            
            chunks.append({
                "name": match.group(2),
                "type": "class" if match.group(1).strip() == "class" else "function",
                "content": code[start:end].strip()
            })
            
    if not chunks:
        lines = code.splitlines()
        
        for i in range(0, len(lines), 50):
            chunk_lines = lines[i:i+50]
            chunks.append({
                "name": f"chunk_{i//50 + 1}",
                "type": "block",
                "content": "\n".join(chunk_lines)
            })
            
        return chunks;

def parse_code(raw_code: str, file_hint: str = "unknown") -> ParsedCode:
    language = detect_language(raw_code)
    chunks = chunk_by_function(raw_code, language)
    
    return ParsedCode(
        raw=raw_code,
        language=language,
        chunks=chunks,
        file_hint=file_hint
    )