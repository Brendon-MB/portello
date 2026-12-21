"""Keep newsletter delivery opt-in during its initial rollout."""
from alembic import op
import sqlalchemy as sa

revision='0043'
down_revision='0042'
branch_labels=depends_on=None


def set_defaults(value):
    with op.batch_alter_table('library_preferences') as batch:
        for name in ('newsletter_viewing','newsletter_recent'):
            batch.alter_column(name,existing_type=sa.Boolean(),existing_nullable=False,server_default=value)


def upgrade():
    # Initial rollout: the owner confirmed these preferences are not yet in use.
    op.execute(sa.text("UPDATE library_preferences SET newsletter_viewing=0, newsletter_recent=0"))
    set_defaults(sa.false())


def downgrade():
    set_defaults(sa.false())
