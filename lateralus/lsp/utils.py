import re
from lsprotocol.types import Position

def get_word_at_position(source: str, position: Position) -> str:
    """
    Extracts the word at the given line and character position.
    """
    lines = source.splitlines()
    if position.line >= len(lines):
        return ""
    
    line = lines[position.line]
    char = position.character
    
    # Regex to find identifiers (alphanumeric + underscores)
    words = list(re.finditer(r'[a-zA-Z_][a-zA-Z0-9_]*', line))
    
    for match in words:
        if match.start() <= char <= match.end():
            return match.group(0)
            
    return ""
