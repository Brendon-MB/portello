"""One-pass substitution for simple authored placeholders, without format evaluation."""
import re

TOKEN = re.compile(r'(?<![${])\{([A-Za-z_][A-Za-z0-9_]*)\}(?!})')
LEGACY = re.compile(r'\$\{[A-Za-z_][A-Za-z0-9_]*\}')

def substitute(text, values, *, strict=True):
    # Do not interpret CSS, JSON, attribute access or Python format expressions.
    # Values are inserted once, so names containing placeholders remain literal.
    if strict and LEGACY.search(text):
        raise ValueError('Use variables in {variable_name} format.')
    def replace(match):
        key=match.group(1)
        if key in values:return str(values[key])
        if strict:raise KeyError(key)
        return match.group(0)
    return TOKEN.sub(replace,text)
