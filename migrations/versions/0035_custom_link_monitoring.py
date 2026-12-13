"""Opt-in connection monitoring for custom application links."""
from alembic import op
import sqlalchemy as sa

revision = '0035'
down_revision = '0034'
branch_labels = depends_on = None


def upgrade():
    op.add_column('menu_items', sa.Column('monitor_status', sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade():
    op.drop_column('menu_items', 'monitor_status')
