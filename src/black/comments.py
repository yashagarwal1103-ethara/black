import re
from collections.abc import Collection, Iterator
from dataclasses import dataclass
from functools import lru_cache
from typing import Final, Union
from black.mode import Mode
from black.nodes import CLOSING_BRACKETS, STANDALONE_COMMENT, STATEMENT, WHITESPACE, container_of, first_leaf_of, is_type_comment_string, make_simple_prefix, preceding_leaf, syms
from blib2to3.pgen2 import token
from blib2to3.pytree import Leaf, Node
LN = Union[Leaf, Node]
FMT_OFF: Final = {'# fmt: off', '# fmt:off', '# yapf: disable'}
FMT_SKIP: Final = {'# fmt: skip', '# fmt:skip'}
FMT_ON: Final = {'# fmt: on', '# fmt:on', '# yapf: enable'}
_COMPOUND_STATEMENTS: Final = STATEMENT - {syms.except_clause, syms.case_block}
COMMENT_EXCEPTIONS = " !:#'"
_COMMENT_PREFIX = '# '
_COMMENT_LIST_SEPARATOR = ';'

@dataclass
class ProtoComment:
    """Describes a piece of syntax that is a comment.

    It's not a :class:`blib2to3.pytree.Leaf` so that:

    * it can be cached (`Leaf` objects should not be reused more than once as
      they store their lineno, column, prefix, and parent information);
    * `newlines` and `consumed` fields are kept separate from the `value`. This
      simplifies handling of special marker comments like ``# fmt: off/on``.
    """
    type: int
    value: str
    newlines: int
    consumed: int
    form_feed: bool
    leading_whitespace: str

def generate_comments(leaf: LN, mode: Mode) -> Iterator[Leaf]:
    """Clean the prefix of the `leaf` and generate comments from it, if any.

    Comments in lib2to3 are shoved into the whitespace prefix.  This happens
    in `pgen2/driver.py:Driver.parse_tokens()`.  This was a brilliant implementation
    move because it does away with modifying the grammar to include all the
    possible places in which comments can be placed.

    The sad consequence for us though is that comments don't "belong" anywhere.
    This is why this function generates simple parentless Leaf objects for
    comments.  We simply don't know what the correct parent should be.

    No matter though, we can live without this.  We really only need to
    differentiate between inline and standalone comments.  The latter don't
    share the line with any code.

    Inline comments are emitted as regular token.COMMENT leaves.  Standalone
    are emitted with a fake STANDALONE_COMMENT token identifier.
    """
    pass

@lru_cache(maxsize=4096)
def list_comments(prefix: str, *, is_endmarker: bool, mode: Mode) -> list[ProtoComment]:
    """Return a list of :class:`ProtoComment` objects parsed from the given `prefix`."""
    pass

def normalize_trailing_prefix(leaf: LN, total_consumed: int) -> None:
    """Normalize the prefix that's left over after generating comments.

    Note: don't use backslashes for formatting or you'll lose your voting rights.
    """
    pass

def make_comment(content: str, mode: Mode) -> str:
    """Return a consistently formatted comment from the given `content` string.

    All comments (except for "##", "#!", "#:", '#'") should have a single
    space between the hash sign and the content.

    If `content` didn't start with a hash sign, one is provided.

    Comments containing fmt directives are preserved exactly as-is to respect
    user intent (e.g., `#no space # fmt: skip` stays as-is).
    """
    pass

def normalize_fmt_off(node: Node, mode: Mode, lines: Collection[tuple[int, int]]) -> None:
    """Convert content between `# fmt: off`/`# fmt: on` into standalone comments."""
    pass

def _should_process_fmt_comment(comment: ProtoComment, leaf: Leaf) -> tuple[bool, bool, bool]:
    """Check if comment should be processed for fmt handling.

    Returns (should_process, is_fmt_off, is_fmt_skip).
    """
    pass

def _is_valid_standalone_fmt_comment(comment: ProtoComment, leaf: Leaf, is_fmt_off: bool, is_fmt_skip: bool) -> bool:
    """Check if comment is a valid standalone fmt directive.

    We only want standalone comments. If there's no previous leaf or if
    the previous leaf is indentation, it's a standalone comment in disguise.
    """
    pass

def _handle_comment_only_fmt_block(leaf: Leaf, comment: ProtoComment, previous_consumed: int, mode: Mode) -> bool:
    """Handle fmt:off/on blocks that contain only comments.

    Returns True if a block was converted, False otherwise.
    """
    pass

def convert_one_fmt_off_pair(node: Node, mode: Mode, lines: Collection[tuple[int, int]]) -> bool:
    """Convert content of a single `# fmt: off`/`# fmt: on` into a standalone comment.

    Returns True if a pair was converted.
    """
    pass

def _handle_regular_fmt_block(ignored_nodes: list[LN], comment: ProtoComment, previous_consumed: int, is_fmt_skip: bool, lines: Collection[tuple[int, int]], leaf: Leaf) -> None:
    """Handle fmt blocks with actual AST nodes."""
    pass

def generate_ignored_nodes(leaf: Leaf, comment: ProtoComment, mode: Mode) -> Iterator[LN]:
    """Starting from the container of `leaf`, generate all leaves until `# fmt: on`.

    If comment is skip, returns leaf only.
    Stops at the end of the block.
    """
    pass

def _find_compound_statement_context(parent: Node) -> Node | None:
    """Return the body node of a compound statement if we should respect fmt: skip.

    This handles one-line compound statements like:
        if condition: body  # fmt: skip

    When Black expands such statements, they temporarily look like:
        if condition:
            body  # fmt: skip

    In both cases, we want to return the body node (either the simple_stmt directly
    or the suite containing it).
    """
    pass

def _should_keep_compound_statement_inline(body_node: Node, simple_stmt_parent: Node) -> bool:
    """Check if a compound statement should be kept on one line.

    Returns True only for compound statements with semicolon-separated bodies,
    like: if True: print("a"); print("b")  # fmt: skip
    """
    pass

def _get_compound_statement_header(body_node: Node, simple_stmt_parent: Node) -> list[LN]:
    """Get header nodes for a compound statement that should be preserved inline."""
    pass

def _generate_ignored_nodes_from_fmt_skip(leaf: Leaf, comment: ProtoComment, mode: Mode) -> Iterator[LN]:
    """Generate all leaves that should be ignored by the `# fmt: skip` from `leaf`."""
    pass

def is_fmt_on(container: LN, mode: Mode) -> bool:
    """Determine whether formatting is switched on within a container.
    Determined by whether the last `# fmt:` comment is `on` or `off`.
    """
    pass

def children_contains_fmt_on(container: LN, mode: Mode) -> bool:
    """Determine if children have formatting switched on."""
    pass

def contains_pragma_comment(comment_list: list[Leaf]) -> bool:
    """
    Returns:
        True iff one of the comments in @comment_list is a pragma used by one
        of the more common static analysis tools for python (e.g. mypy, flake8,
        pylint).
    """
    pass

def contains_fmt_directive(comment_line: str, directives: set[str]=FMT_OFF | FMT_ON | FMT_SKIP) -> bool:
    """
    Checks if the given comment contains format directives, alone or paired with
    other comments.

    Defaults to checking all directives (skip, off, on, yapf), but can be
    narrowed to specific ones.

    Matching styles:
      # foobar                    <-- single comment
      # foobar # foobar # foobar  <-- multiple comments
      # foobar; foobar            <-- list of comments (; separated)
    """
    pass