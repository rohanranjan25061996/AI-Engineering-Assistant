import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Symbol:
    name: str
    symbol_type: str
    line_number: int
    end_line_number: int
    parent: str | None = None


class SymbolVisitor(ast.NodeVisitor):

    def __init__(self):
        self.symbols: list[Symbol] = []
        self.class_stack: list[str] = []

    def visit_ClassDef(self, node: ast.ClassDef):
        self.symbols.append(
            Symbol(
                name=node.name,
                symbol_type="class",
                line_number=node.lineno,
                end_line_number=node.end_lineno,
                parent=(
                    self.class_stack[-1]
                    if self.class_stack
                    else None
                ),
            )
        )

        self.class_stack.append(node.name)

        self.generic_visit(node)

        self.class_stack.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef):
        if self.class_stack:
            symbol_type = "method"
            parent = self.class_stack[-1]
        else:
            symbol_type = "function"
            parent = None

        self.symbols.append(
            Symbol(
                name=node.name,
                symbol_type=symbol_type,
                line_number=node.lineno,
                end_line_number=node.end_lineno,
                parent=parent,
            )
        )

        self.generic_visit(node)

    def visit_AsyncFunctionDef(
        self,
        node: ast.AsyncFunctionDef,
    ):
        if self.class_stack:
            symbol_type = "async_method"
            parent = self.class_stack[-1]
        else:
            symbol_type = "async_function"
            parent = None

        self.symbols.append(
            Symbol(
                name=node.name,
                symbol_type=symbol_type,
                line_number=node.lineno,
                end_line_number=node.end_lineno,
                parent=parent,
            )
        )

        self.generic_visit(node)

    def get_symbols(self) -> list[Symbol]:
        self.symbols.sort(
            key=lambda symbol: symbol.line_number
        )

        return self.symbols


def extract_symbols(file_path: Path) -> list[Symbol]:

    try:
        source = file_path.read_text(
            encoding="utf-8"
        )

    except (UnicodeDecodeError, OSError):
        return []

    try:
        tree = ast.parse(source)

    except SyntaxError:
        return []

    visitor = SymbolVisitor()
    visitor.visit(tree)

    return visitor.get_symbols()