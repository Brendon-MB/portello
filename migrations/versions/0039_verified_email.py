"""Track confirmed mailbox ownership independently from the address."""
from alembic import op
import sqlalchemy as sa
revision='0039'
down_revision='0038'
branch_labels=depends_on=None


def upgrade():
    op.add_column('users',sa.Column('email_verified',sa.Boolean(),nullable=False,server_default=sa.false()))
    # Existing email fields can have been set directly by an administrator.
    # Used verification tokens also include revoked tokens, so neither is proof.


def downgrade():
    op.drop_column('users','email_verified')
