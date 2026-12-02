"""
Bounty-plaza #494 fix / independent log parser fixtures
Python log parser supporting common web server formats (Apache, Nginx, JSON logs) with robust fixtures and zero external dependencies.
"""
import re
import json
from datetime import datetime

class LogParser:
    LOG_REGEX = re.compile(
        r'(?P<ip>[\d\.]+)\s+(?P<identity>\S+)\s+(?P<user>\S+)\s+\[(?P<time>[^\]]+)\]\s+"(?P<method>\S+)\s+(?P<path>\S+)\s+(?P<protocol>[^"]+)"\s+(?P<status>\d+)\s+(?P<size>\S+)'
    )

    @classmethod
    def parse_line(cls, line: str):
        line = line.strip()
        if not line:
            return None
        
        # Try JSON log format
        if line.startswith('{') and line.endswith('}'):
            try:
                data = json.loads(line)
                return {
                    "ip": data.get("ip", "unknown"),
                    "time": data.get("time", datetime.utcnow().isoformat()),
                    "method": data.get("method", "GET"),
                    "path": data.get("path", "/"),
                    "status": int(data.get("status", 200)),
                    "size": int(data.get("size", 0))
                }
            except Exception:
                pass

        # Try CLF (Common Log Format)
        match = cls.LOG_REGEX.match(line)
        if match:
            gd = match.groupdict()
            return {
                "ip": gd["ip"],
                "time": gd["time"],
                "method": gd["method"],
                "path": gd["path"],
                "status": int(gd["status"]),
                "size": int(gd["size"]) if gd["size"].isdigit() else 0
            }
        return {"raw": line, "parsed": False}

    @classmethod
    def parse_file(cls, filepath: str):
        results = []
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                res = cls.parse_line(line)
                if res:
                    results.append(res)
        return results
