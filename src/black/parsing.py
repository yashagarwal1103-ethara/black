"""
Parse Python code and perform AST validation.
"""
import ast
import sys
import warnings
from collections.abc import Collection, Iterator
from black.mode import VERSION_TO_FEATURES, Feature, TargetVersion, supports_feature
from black.nodes import syms
from blib2to3 import pygram
from blib2to3.pgen2 import driver
from blib2to3.pgen2.grammar import Grammar
from blib2to3.pgen2.parse import ParseError
from blib2to3.pgen2.tokenize import TokenError
from blib2to3.pytree import Leaf, Node

class InvalidInput(ValueError):
    """Raised when input source code fails all parse attempts."""

def get_grammars(target_versions: set[TargetVersion]) -> list[Grammar]:
    pass

def lib2to3_parse(src_txt: str, target_versions: Collection[TargetVersion]=()) -> Node:
    """Given a string with source, return the lib2to3 Node."""
    pass

class ASTSafetyError(Exception):
    """Raised when Black's generated code is not equivalent to the old AST."""

def _parse_single_version(src: str, version: tuple[int, int], *, type_comments: bool) -> ast.AST:
    pass

def parse_ast(src: str) -> ast.AST:
    pass

def _normalize(lineend: str, value: str) -> str:
    pass

def stringify_ast(node: ast.AST) -> Iterator[str]:
    """Simple visitor generating strings to compare ASTs by content."""
    pass

def _stringify_ast_with_new_parent(node: ast.AST, parent_stack: list[ast.AST], new_parent: ast.AST) -> Iterator[str]:
    pass

def _stringify_ast(node: ast.AST, parent_stack: list[ast.AST]) -> Iterator[str]:
    pass

def _unwrap_tuples(node: ast.Tuple) -> Iterator[ast.AST]:
    pass