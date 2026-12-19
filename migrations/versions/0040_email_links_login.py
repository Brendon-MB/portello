"""Remember portal use and each issued link's lifetime; preserve verification flags."""
from alembic import op
import sqlalchemy as sa
revision='0040'
down_revision='0039'
branch_labels=depends_on=None

def upgrade():
    op.add_column('users',sa.Column('first_login_at',sa.Integer(),nullable=True))
    op.add_column('tokens',sa.Column('minutes',sa.Integer(),nullable=False,server_default='30'))
    # A cached credential or a session is evidence of previous portal use, not
    # mailbox ownership. Never infer verification from revoked/used tokens.
    op.execute(sa.text("UPDATE users SET first_login_at = CAST(strftime('%s','now') AS INTEGER) WHERE password_hash IS NOT NULL OR id IN (SELECT user_id FROM sessions WHERE user_id IS NOT NULL)"))

def downgrade():
    op.drop_column('tokens','minutes')
    op.drop_column('users','first_login_at')
