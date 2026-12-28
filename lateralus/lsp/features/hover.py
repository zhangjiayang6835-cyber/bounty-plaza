from typing import Optional
from lsprotocol.types import Hover, MarkupContent, MarkupKind, Position, TextDocumentPositionParams
from lateralus.lsp.utils import get_word_at_position

class HoverProvider:
    def __init__(self, server):
        self.server = server

    def handle_hover(self, params: TextDocumentPositionParams) -> Optional[Hover]:
        """
        Handles the textDocument/hover request.
        """
        uri = params.text_document.uri
        position = params.position
        document = self.server.workspace.get_document(uri)
        
        # 1. Get the word/identifier at the current cursor position
        word = get_word_at_position(document.source, position)
        if not word:
            return None

        # 2. Lookup the symbol in the compiler's symbol table or AST
        # This assumes the server has access to a compiled state or symbol manager
        symbol = self.server.compiler.lookup_symbol(word, uri, position.line)
        
        if not symbol:
            return None

        # 3. Format the hover content
        # We prioritize showing the signature and then the documentation
        content = self._format_symbol_info(symbol)
        
        return Hover(
            contents=MarkupContent(
                kind=MarkupKind.Markdown,
                value=content
            )
        )

    def _format_symbol_info(self, symbol) -> str:
        """
        Formats symbol data into a Markdown string.
        """
        # Example format:
        # ```lateralus
        # fn name(arg1: type) -> ret_type
        # ```
        # ---
        # Docstring here...
        
        signature = ""
        if symbol.kind == "function":
            params = ", ".join([f"{p.name}: {p.type}" for p in symbol.parameters])
            signature = f"fn {symbol.name}({params}) -> {symbol.return_type}"
        elif symbol.kind == "variable":
            signature = f"let {symbol.name}: {symbol.type}"
        else:
            signature = symbol.name

        markdown = f"```lateralus\n{signature}\n```"
        
        if hasattr(symbol, 'docstring') and symbol.docstring:
            markdown += f"\n\n---\n\n{symbol.docstring}"
            
        return markdown
