import logging
from pygls.server import LanguageServer
from lsprotocol.types import TEXT_DOCUMENT_HOVER, TextDocumentPositionParams
from lateralus.lsp.features.hover import HoverProvider

class LateralusLanguageServer(LanguageServer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize the Hover Provider
        self.hover_provider = HoverProvider(self)
        # Placeholder for the compiler/analyzer integration
        self.compiler = None 

server = LateralusLanguageServer("lateralus-lsp", "v0.1.0")

@server.feature(TEXT_DOCUMENT_HOVER)
def lsp_hover(ls: LateralusLanguageServer, params: TextDocumentPositionParams):
    """
    LSP Hover implementation.
    """
    try:
        return ls.hover_provider.handle_hover(params)
    except Exception as e:
        logging.error(f"Error in hover provider: {e}")
        return None

if __name__ == "__main__":
    server.start_io()
