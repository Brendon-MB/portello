"""Store explicit opt-in preferences for the two fixed media newsletters."""
from alembic import op
import sqlalchemy as sa
revision='0042'
down_revision='0041'
branch_labels=depends_on=None

def upgrade():
    # Early migrations create current metadata on a fresh database.
    columns={column['name'] for column in sa.inspect(op.get_bind()).get_columns('library_preferences')}
    for name in ('newsletter_viewing','newsletter_recent'):
        if name not in columns:
            op.add_column('library_preferences',sa.Column(name,sa.Boolean(),nullable=False,server_default=sa.false()))


def downgrade():
    op.drop_column('library_preferences','newsletter_recent')
    op.drop_column('library_preferences','newsletter_viewing')
