import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class ParsedLog:
    raw: str
    error_lines: list[str]
    warning_lines: list[str]
    timeline: list[dict]
    summary: str
    
LOG_PATTERN = re.compile(
    r'(?P<timestamp>\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2})'
    r'.*?(?P<level>ERROR|WARN|WARNING|INFO|DEBUG|CRITICAL|FATAL)'
    r'.*?(?P<message>.+)',
    re.IGNORECASE
)

def parse_log(content: str) -> ParsedLog:
    lines = content.strip().splitlines()
    error_lines, warning_lines, timeline = [], [], []
    
    for line in lines: 
        match = LOG_PATTERN.search(line)
        
        if match:
            entry = {
                "time": match.group("timestamp"),
                "level": match.group("level").upper(),
                "message": match.group("message").strip()
            }
            
            timeline.append(entry)
            
            if entry["level"] in ("ERROR", "CRITICAL", "FATAL"):
                error_lines.append(line.strip())
            elif entry["level"] in ("WARN", "WARNING"):
                warning_lines.append(line.strip())
        
        else:
            if any(keyWord in line.lower() for keyWord in ["exception", "traceback", "error", "failed"]):
                error_lines.append(line.strip())
                
        
    summary = (
        f"{len(error_lines)} errors, {len(warning_lines)} warnings."
        f"First error at {timeline[0]['time'] if timeline else 'unknown'}"
        f"Last entry at {timeline[-1]['time'] if timeline else 'unknown'}"
    )   
    
    return ParsedLog(
        raw = content,
        error_lines=error_lines,
        warning_lines=warning_lines,
        timeline=timeline,
        summary=summary
    )