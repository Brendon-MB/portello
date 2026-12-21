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


# Meaningful variables supplied by each real system-email send path.
EMAIL_TEMPLATE_VARIABLES = {
    'invite': ('app_name','username','link','minutes'),
    'verify': ('app_name','username','link','minutes'),
    'reset': ('app_name','username','link','minutes'),
    'email_changed': ('app_name','username','link'),
    'password_changed': ('app_name','username','link'),
    'maintenance': ('app_name','username','link','maintenance_title','maintenance_reason'),
    'new_season': ('app_name','username','link','series_title','season'),
}
