from alembic import op
import sqlalchemy as sa
from app.database.models.companion import Feedback, GameAccount
revision='crown_v8'
down_revision='crown_v7_accounts'
branch_labels=None
depends_on=None
def upgrade():
    if 'event_name' not in {c['name'] for c in sa.inspect(op.get_bind()).get_columns('companion_events')}:
        op.add_column('companion_events',sa.Column('event_name',sa.String(120),nullable=False,server_default=''))
    for model in (Feedback,GameAccount): model.__table__.create(op.get_bind())
    op.execute('INSERT INTO companion_game_accounts (user_id,name) SELECT DISTINCT user_id,game_account FROM companion_events')
def downgrade():
    for model in (GameAccount,Feedback): model.__table__.drop(op.get_bind())
    op.drop_column('companion_events','event_name')
