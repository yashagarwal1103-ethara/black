from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any, TypeVar, Union
from black.nodes import Visitor
from black.output import out
from black.parsing import lib2to3_parse
from blib2to3.pgen2 import token
from blib2to3.pytree import Leaf, Node, type_repr
LN = Union[Leaf, Node]
T = TypeVar('T')

@dataclass
class DebugVisitor(Visitor[T]):
    tree_depth: int = 0
    list_output: list[str] = field(default_factory=list)
    print_output: bool = True

    def out(self, message: str, *args: Any, **kwargs: Any) -> None:
        pass

    def visit_default(self, node: LN) -> Iterator[T]:
        pass

    @classmethod
    def show(cls, code: str | Leaf | Node) -> None:
        """Pretty-print the lib2to3 AST of a given string of `code`.

        Convenience method for debugging.
        """
        pass