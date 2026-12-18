"""Promote a consistent published widget date preference to the portal setting."""
import json
from alembic import op
import sqlalchemy as sa
revision='0038'
down_revision='0037'
branch_labels=depends_on=None
FORMATS={'yyyy-mm-dd','dd-mm-yyyy','mm-dd-yyyy','dd/mm/yyyy','mm/dd/yyyy'}


def upgrade():
    db=op.get_bind()
    if db.execute(sa.text("SELECT 1 FROM config WHERE key='date_format'")).first():return
    choices=set()
    def visit(value):
        if isinstance(value,dict):
            if value.get('kind')=='widget_tracearr' and value.get('date_format') in FORMATS:choices.add(value['date_format'])
            for item in value.values():visit(item)
        elif isinstance(value,list):
            for item in value:visit(item)
    sources=[row[0] for row in db.execute(sa.text("SELECT value FROM config WHERE key LIKE '%_published'"))]
    sources.extend(row[0] for row in db.execute(sa.text('SELECT published FROM content_pages WHERE published IS NOT NULL AND archived=0')))
    for raw in sources:
        try:visit(json.loads(raw))
        except (ValueError,TypeError):continue
    value=next(iter(choices)) if len(choices)==1 else 'yyyy-mm-dd'
    db.execute(sa.text("INSERT INTO config (key,value) VALUES ('date_format',:value)"),{'value':value})


def downgrade():
    pass  # Retain the administrator's presentation preference.
