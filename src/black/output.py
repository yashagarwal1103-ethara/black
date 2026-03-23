"""Nice output for Black.

The double calls are for patching purposes in tests.
"""
import json
import re
import tempfile
from typing import Any
from click import echo, style
from mypy_extensions import mypyc_attr

@mypyc_attr(patchable=True)
def _out(message: str | None=None, nl: bool=True, **styles: Any) -> None:
    pass

@mypyc_attr(patchable=True)
def _err(message: str | None=None, nl: bool=True, **styles: Any) -> None:
    pass

@mypyc_attr(patchable=True)
def out(message: str | None=None, nl: bool=True, **styles: Any) -> None:
    pass

def err(message: str | None=None, nl: bool=True, **styles: Any) -> None:
    pass

def ipynb_diff(a: str, b: str, a_name: str, b_name: str) -> str:
    """Return a unified diff string between each cell in notebooks `a` and `b`."""
    pass
_line_pattern = re.compile('(.*?(?:\\r\\n|\\n|\\r|$))')

def _splitlines_no_ff(source: str) -> list[str]:
    """Split a string into lines ignoring form feed and other chars.

    This mimics how the Python parser splits source code.

    A simplified version of the function with the same name in Lib/ast.py
    """
    pass

def diff(a: str, b: str, a_name: str, b_name: str) -> str:
    """Return a unified diff string between strings `a` and `b`."""
    pass

def color_diff(contents: str) -> str:
    """Inject the ANSI color codes to the diff."""
    pass

@mypyc_attr(patchable=True)
def dump_to_file(*output: str, ensure_final_newline: bool=True) -> str:
    """Dump `output` to a temporary file. Return path to the file."""
    pass