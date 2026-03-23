"""
Formatting numeric literals.
"""
from blib2to3.pytree import Leaf

def format_hex(text: str) -> str:
    """
    Formats a hexadecimal string like "0x12B3"
    """
    pass

def format_scientific_notation(text: str) -> str:
    """Formats a numeric string utilizing scientific notation"""
    pass

def format_complex_number(text: str) -> str:
    """Formats a complex string like `10j`"""
    pass

def format_float_or_int_string(text: str) -> str:
    """Formats a float string like "1.0"."""
    pass

def normalize_numeric_literal(leaf: Leaf) -> None:
    """Normalizes numeric (float, int, and complex) literals.

    All letters used in the representation are normalized to lowercase."""
    pass