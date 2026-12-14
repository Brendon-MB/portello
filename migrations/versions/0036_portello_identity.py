"""Update uncustomised application identity, retaining user branding and data."""
from alembic import op
import sqlalchemy as sa
import json
revision = '0036'
down_revision = '0035'
branch_labels = depends_on = None


def upgrade():
    db = op.get_bind()
    db.execute(sa.text("UPDATE config SET value='Portello' WHERE key='app_name' AND value='Gatearr'"))
    db.execute(sa.text("DELETE FROM config WHERE key LIKE 'release_check%'"))
    for key, value in db.execute(sa.text("SELECT key,value FROM config")).fetchall():
        if not isinstance(value, str):
            continue
        updated = value.replace('/static/gatearr-logo.png', '/static/portello-logo.png').replace('/static/branding-variants/gatearr-', '/static/branding-variants/portello-')
        if updated != value:
            db.execute(sa.text("UPDATE config SET value=:value WHERE key=:key"), {'key': key, 'value': updated})

    # Rename persisted policy keys without changing effective permissions.
    for table, identity, field in [('permission_groups', 'id', 'access_policy'), ('group_baselines', 'user_id', 'values')]:
        for row_id, raw in db.execute(sa.text(f'SELECT {identity}, "{field}" FROM {table}')).fetchall():
            value = json.loads(raw or '{}')
            if 'gatearr_admin' in value:
                value.setdefault('portello_admin', value.pop('gatearr_admin'))
                db.execute(sa.text(f'UPDATE {table} SET "{field}"=:value WHERE {identity}=:id'), {'value': json.dumps(value), 'id': row_id})


def downgrade():
    pass  # Identity changes must not replace customised branding on rollback.
