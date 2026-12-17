"""Maintenance notices and deduplicated notification batches."""
from alembic import op
import sqlalchemy as sa
revision='0037'
down_revision='0036'
branch_labels=depends_on=None

def upgrade():
    op.create_table('maintenance_notices',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('title',sa.String(160),nullable=False),
        sa.Column('reason',sa.Text(),nullable=False),
        sa.Column('services',sa.String(500),nullable=False),
        sa.Column('kind',sa.String(20),nullable=False),
        sa.Column('status',sa.String(20),nullable=False),
        sa.Column('starts',sa.Integer(),nullable=False),
        sa.Column('ends',sa.Integer(),nullable=True),
        sa.Column('timezone',sa.String(100),nullable=False),
        sa.Column('update_text',sa.Text(),nullable=False),
        sa.Column('published',sa.Boolean(),nullable=False),
        sa.Column('revision',sa.Integer(),nullable=False),
        sa.Column('updated_at',sa.Integer(),nullable=False))
    op.create_table('maintenance_mail',
        sa.Column('notice_id',sa.Integer(),sa.ForeignKey('maintenance_notices.id'),primary_key=True),
        sa.Column('revision',sa.Integer(),primary_key=True),
        sa.Column('recipient_hash',sa.String(64),primary_key=True))

def downgrade():
    op.drop_table('maintenance_mail')
    op.drop_table('maintenance_notices')
