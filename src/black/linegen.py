"""
Generating lines of code.
"""
import re
import sys
from collections.abc import Collection, Iterator
from dataclasses import replace
from enum import Enum, auto
from functools import partial, wraps
from typing import Union, cast
from black.brackets import COMMA_PRIORITY, DOT_PRIORITY, STRING_PRIORITY, get_leaves_inside_matching_brackets, max_delimiter_priority_in_atom
from black.comments import FMT_OFF, FMT_ON, contains_fmt_directive, generate_comments, list_comments
from black.lines import Line, RHSResult, append_leaves, can_be_split, can_omit_invisible_parens, is_line_short_enough, line_to_string
from black.mode import Feature, Mode, Preview
from black.nodes import ASSIGNMENTS, BRACKETS, CLOSING_BRACKETS, OPENING_BRACKETS, STANDALONE_COMMENT, STATEMENT, WHITESPACE, Visitor, ensure_visible, fstring_tstring_to_string, get_annotation_type, has_sibling_with_type, is_arith_like, is_async_stmt_or_funcdef, is_atom_with_invisible_parens, is_docstring, is_empty_tuple, is_generator, is_lpar_token, is_multiline_string, is_name_token, is_one_sequence_between, is_one_tuple, is_parent_function_or_class, is_part_of_annotation, is_rpar_token, is_stub_body, is_stub_suite, is_tuple, is_tuple_containing_star, is_tuple_containing_walrus, is_type_ignore_comment_string, is_vararg, is_walrus_assignment, is_yield, syms, wrap_in_parentheses
from black.numerics import normalize_numeric_literal
from black.strings import fix_multiline_docstring, get_string_prefix, normalize_string_prefix, normalize_string_quotes, normalize_unicode_escape_sequences
from black.trans import CannotTransform, StringMerger, StringParenStripper, StringParenWrapper, StringSplitter, Transformer, hug_power_op
from blib2to3.pgen2 import token
from blib2to3.pytree import Leaf, Node
LeafID = int
LN = Union[Leaf, Node]

class CannotSplit(CannotTransform):
    """A readable split that fits the allotted line length is impossible."""

class LineGenerator(Visitor[Line]):
    """Generates reformatted Line objects.  Empty lines are not emitted.

    Note: destroys the tree it's visiting by mutating prefixes of its leaves
    in ways that will no longer stringify to valid Python code on the tree.
    """

    def __init__(self, mode: Mode, features: Collection[Feature]) -> None:
        self.mode = mode
        self.features = features
        self.current_line: Line
        self.__post_init__()

    def line(self, indent: int=0) -> Iterator[Line]:
        """Generate a line.

        If the line is empty, only emit if it makes sense.
        If the line is too long, split it first and then generate.

        If any lines were generated, set up a new current_line.
        """
        pass

    def visit_default(self, node: LN) -> Iterator[Line]:
        """Default `visit_*()` implementation. Recurses to children of `node`."""
        pass

    def visit_test(self, node: Node) -> Iterator[Line]:
        """Visit an `x if y else z` test"""
        pass

    def visit_INDENT(self, node: Leaf) -> Iterator[Line]:
        """Increase indentation level, maybe yield a line."""
        pass

    def visit_DEDENT(self, node: Leaf) -> Iterator[Line]:
        """Decrease indentation level, maybe yield a line."""
        pass

    def visit_stmt(self, node: Node, keywords: set[str], parens: set[str]) -> Iterator[Line]:
        """Visit a statement.

        This implementation is shared for `if`, `while`, `for`, `try`, `except`,
        `def`, `with`, `class`, `assert`, and assignments.

        The relevant Python language `keywords` for a given statement will be
        NAME leaves within it. This methods puts those on a separate line.

        `parens` holds a set of string leaf values immediately after which
        invisible parens should be put.
        """
        pass

    def visit_typeparams(self, node: Node) -> Iterator[Line]:
        pass

    def visit_typevartuple(self, node: Node) -> Iterator[Line]:
        pass

    def visit_paramspec(self, node: Node) -> Iterator[Line]:
        pass

    def visit_dictsetmaker(self, node: Node) -> Iterator[Line]:
        pass

    def visit_funcdef(self, node: Node) -> Iterator[Line]:
        """Visit function definition."""
        pass

    def visit_match_case(self, node: Node) -> Iterator[Line]:
        """Visit either a match or case statement."""
        pass

    def visit_suite(self, node: Node) -> Iterator[Line]:
        """Visit a suite."""
        pass

    def visit_simple_stmt(self, node: Node) -> Iterator[Line]:
        """Visit a statement without nested statements."""
        pass

    def visit_async_stmt(self, node: Node) -> Iterator[Line]:
        """Visit `async def`, `async for`, `async with`."""
        pass

    def visit_decorators(self, node: Node) -> Iterator[Line]:
        """Visit decorators."""
        pass

    def visit_power(self, node: Node) -> Iterator[Line]:
        pass

    def visit_SEMI(self, leaf: Leaf) -> Iterator[Line]:
        """Remove a semicolon and put the other statement on a separate line."""
        pass

    def visit_ENDMARKER(self, leaf: Leaf) -> Iterator[Line]:
        """End of file. Process outstanding comments and end with a newline."""
        pass

    def visit_STANDALONE_COMMENT(self, leaf: Leaf) -> Iterator[Line]:
        pass

    def visit_factor(self, node: Node) -> Iterator[Line]:
        """Force parentheses between a unary op and a binary power:

        -2 ** 8 -> -(2 ** 8)
        """
        pass

    def visit_tname(self, node: Node) -> Iterator[Line]:
        """
        Add potential parentheses around types in function parameter lists to be made
        into real parentheses in case the type hint is too long to fit on a line
        Examples:
        def foo(a: int, b: float = 7): ...

        ->

        def foo(a: (int), b: (float) = 7): ...
        """
        pass

    def visit_STRING(self, leaf: Leaf) -> Iterator[Line]:
        pass

    def visit_NUMBER(self, leaf: Leaf) -> Iterator[Line]:
        pass

    def visit_atom(self, node: Node) -> Iterator[Line]:
        """Visit any atom"""
        pass

    def visit_fstring(self, node: Node) -> Iterator[Line]:
        pass

    def visit_tstring(self, node: Node) -> Iterator[Line]:
        pass

    def visit_comp_for(self, node: Node) -> Iterator[Line]:
        pass

    def visit_old_comp_for(self, node: Node) -> Iterator[Line]:
        pass

    def __post_init__(self) -> None:
        """You are in a twisty little maze of passages."""
        self.current_line = Line(mode=self.mode)
        v = self.visit_stmt
        Ø: set[str] = set()
        self.visit_assert_stmt = partial(v, keywords={'assert'}, parens={'assert', ','})
        self.visit_if_stmt = partial(v, keywords={'if', 'else', 'elif'}, parens={'if', 'elif'})
        self.visit_while_stmt = partial(v, keywords={'while', 'else'}, parens={'while'})
        self.visit_for_stmt = partial(v, keywords={'for', 'else'}, parens={'for', 'in'})
        self.visit_try_stmt = partial(v, keywords={'try', 'except', 'else', 'finally'}, parens=Ø)
        self.visit_except_clause = partial(v, keywords={'except'}, parens={'except'})
        self.visit_with_stmt = partial(v, keywords={'with'}, parens={'with'})
        self.visit_classdef = partial(v, keywords={'class'}, parens=Ø)
        self.visit_expr_stmt = partial(v, keywords=Ø, parens=ASSIGNMENTS)
        self.visit_return_stmt = partial(v, keywords={'return'}, parens={'return'})
        self.visit_import_from = partial(v, keywords=Ø, parens={'import'})
        self.visit_del_stmt = partial(v, keywords=Ø, parens={'del'})
        self.visit_async_funcdef = self.visit_async_stmt
        self.visit_decorated = self.visit_decorators
        self.visit_match_stmt = self.visit_match_case
        self.visit_case_block = self.visit_match_case
        self.visit_guard = partial(v, keywords=Ø, parens={'if'})

def _hugging_power_ops_line_to_string(line: Line, features: Collection[Feature], mode: Mode) -> str | None:
    pass

def transform_line(line: Line, mode: Mode, features: Collection[Feature]=()) -> Iterator[Line]:
    """Transform a `line`, potentially splitting it into many lines.

    They should fit in the allotted `line_length` but might not be able to.

    `features` are syntactical features that may be used in the output.
    """
    pass

def should_split_funcdef_with_rhs(line: Line, mode: Mode) -> bool:
    """If a funcdef has a magic trailing comma in the return type, then we should first
    split the line with rhs to respect the comma.
    """
    pass

class _BracketSplitComponent(Enum):
    head = auto()
    body = auto()
    tail = auto()

def left_hand_split(line: Line, _features: Collection[Feature], mode: Mode) -> Iterator[Line]:
    """Split line into many lines, starting with the first matching bracket pair.

    Note: this usually looks weird, only use this for function definitions.
    Prefer RHS otherwise.  This is why this function is not symmetrical with
    :func:`right_hand_split` which also handles optional parentheses.
    """
    pass

def right_hand_split(line: Line, mode: Mode, features: Collection[Feature]=(), omit: Collection[LeafID]=()) -> Iterator[Line]:
    """Split line into many lines, starting with the last matching bracket pair.

    If the split was by optional parentheses, attempt splitting without them, too.
    `omit` is a collection of closing bracket IDs that shouldn't be considered for
    this split.

    Note: running this function modifies `bracket_depth` on the leaves of `line`.
    """
    pass

def _first_right_hand_split(line: Line, omit: Collection[LeafID]=()) -> RHSResult:
    """Split the line into head, body, tail starting with the last bracket pair.

    Note: this function should not have side effects. It's relied upon by
    _maybe_split_omitting_optional_parens to get an opinion whether to prefer
    splitting on the right side of an assignment statement.
    """
    pass

def _maybe_split_omitting_optional_parens(rhs: RHSResult, line: Line, mode: Mode, features: Collection[Feature]=(), omit: Collection[LeafID]=()) -> Iterator[Line]:
    pass

def _prefer_split_rhs_oop_over_rhs(rhs_oop: RHSResult, rhs: RHSResult, mode: Mode) -> bool:
    """
    Returns whether we should prefer the result from a split omitting optional parens
    (rhs_oop) over the original (rhs).
    """
    pass

def bracket_split_succeeded_or_raise(head: Line, body: Line, tail: Line) -> None:
    """Raise :exc:`CannotSplit` if the last left- or right-hand split failed.

    Do nothing otherwise.

    A left- or right-hand split is based on a pair of brackets. Content before
    (and including) the opening bracket is left on one line, content inside the
    brackets is put on a separate line, and finally content starting with and
    following the closing bracket is put on a separate line.

    Those are called `head`, `body`, and `tail`, respectively. If the split
    produced the same line (all content in `head`) or ended up with an empty `body`
    and the `tail` is just the closing bracket, then it's considered failed.
    """
    pass

def _ensure_trailing_comma(leaves: list[Leaf], original: Line, opening_bracket: Leaf) -> bool:
    pass

def bracket_split_build_line(leaves: list[Leaf], original: Line, opening_bracket: Leaf, *, component: _BracketSplitComponent) -> Line:
    """Return a new line with given `leaves` and respective comments from `original`.

    If it's the head component, brackets will be tracked so trailing commas are
    respected.

    If it's the body component, the result line is one-indented inside brackets and as
    such has its first leaf's prefix normalized and a trailing comma added when
    expected.
    """
    pass

def dont_increase_indentation(split_func: Transformer) -> Transformer:
    """Normalize prefix of the first leaf in every line returned by `split_func`.

    This is a decorator over relevant split functions.
    """
    pass

def _get_last_non_comment_leaf(line: Line) -> int | None:
    pass

def _can_add_trailing_comma(leaf: Leaf, features: Collection[Feature]) -> bool:
    pass

def _safe_add_trailing_comma(safe: bool, delimiter_priority: int, line: Line) -> Line:
    pass
MIGRATE_COMMENT_DELIMITERS = {STRING_PRIORITY, COMMA_PRIORITY}

@dont_increase_indentation
def delimiter_split(line: Line, features: Collection[Feature], mode: Mode) -> Iterator[Line]:
    """Split according to delimiters of the highest priority.

    If the appropriate Features are given, the split will add trailing commas
    also in function signatures and calls that contain `*` and `**`.
    """
    pass

@dont_increase_indentation
def standalone_comment_split(line: Line, features: Collection[Feature], mode: Mode) -> Iterator[Line]:
    """Split standalone comments from the rest of the line."""
    pass

def normalize_invisible_parens(node: Node, parens_after: set[str], *, mode: Mode, features: Collection[Feature]) -> None:
    """Make existing optional parentheses invisible or create new ones.

    `parens_after` is a set of string leaf values immediately after which parens
    should be put.

    Standardizes on visible parentheses for single-element tuples, and keeps
    existing visible parentheses for other tuples and generator expressions.
    """
    pass

def _normalize_import_from(parent: Node, child: LN, index: int) -> None:
    pass

def remove_await_parens(node: Node, mode: Mode, features: Collection[Feature]) -> None:
    pass

def _maybe_wrap_cms_in_parens(node: Node, mode: Mode, features: Collection[Feature]) -> None:
    """When enabled and safe, wrap the multiple context managers in invisible parens.

    It is only safe when `features` contain Feature.PARENTHESIZED_CONTEXT_MANAGERS.
    """
    pass

def remove_with_parens(node: Node, parent: Node, mode: Mode, features: Collection[Feature]) -> None:
    """Recursively hide optional parens in `with` statements."""
    pass

def _atom_has_magic_trailing_comma(node: LN, mode: Mode) -> bool:
    """Check if an atom node has a magic trailing comma.

    Returns True for single-element tuples with trailing commas like (a,),
    which should be preserved to maintain their tuple type.
    """
    pass

def _is_atom_multiline(node: LN) -> bool:
    """Check if an atom node is multiline (indicating intentional formatting)."""
    pass

def maybe_make_parens_invisible_in_atom(node: LN, parent: LN, mode: Mode, features: Collection[Feature], remove_brackets_around_comma: bool=False, allow_star_expr: bool=False) -> bool:
    """If it's safe, make the parens in the atom `node` invisible, recursively.
    Additionally, remove repeated, adjacent invisible parens from the atom `node`
    as they are redundant.

    Returns whether the node should itself be wrapped in invisible parentheses.
    """
    pass

def should_split_line(line: Line, opening_bracket: Leaf) -> bool:
    """Should `line` be immediately split with `delimiter_split()` after RHS?"""
    pass

def generate_trailers_to_omit(line: Line, line_length: int) -> Iterator[set[LeafID]]:
    """Generate sets of closing bracket IDs that should be omitted in a RHS.

    Brackets can be omitted if the entire trailer up to and including
    a preceding closing bracket fits in one line.

    Yielded sets are cumulative (contain results of previous yields, too).  First
    set is empty, unless the line should explode, in which case bracket pairs until
    the one that needs to explode are omitted.
    """
    pass

def run_transformer(line: Line, transform: Transformer, mode: Mode, features: Collection[Feature], *, line_str: str='') -> list[Line]:
    pass