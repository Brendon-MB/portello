"""Published newsletter snapshots, schedules, deduplicated deliveries and 30-day preferences."""
from alembic import op
import sqlalchemy as sa
revision='0044'
down_revision='0043'
branch_labels=depends_on=None


def upgrade():
    from app.models import NewsletterPublication,NewsletterSchedule,NewsletterRun,NewsletterDelivery
    bind=op.get_bind()
    columns={c['name'] for c in sa.inspect(bind).get_columns('library_preferences')}
    for name in ('newsletter_viewing_30','newsletter_recent_30'):
        if name not in columns:op.add_column('library_preferences',sa.Column(name,sa.Boolean(),nullable=False,server_default=sa.false()))
    for model in (NewsletterPublication,NewsletterSchedule,NewsletterRun,NewsletterDelivery):model.__table__.create(bind,checkfirst=True)


def downgrade():
    for name in ('newsletter_deliveries','newsletter_runs','newsletter_schedules','newsletter_publications'):op.drop_table(name)
    with op.batch_alter_table('library_preferences') as batch:
        batch.drop_column('newsletter_viewing_30');batch.drop_column('newsletter_recent_30')
