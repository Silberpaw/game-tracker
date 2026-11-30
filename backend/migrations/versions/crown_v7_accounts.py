from alembic import op
from app.database.models.companion import Account, LoginSession, EventRecord
revision = 'crown_v7_accounts'
down_revision = '60f6862939bf'
branch_labels = None
depends_on = None

def upgrade():
    for model in (Account, LoginSession, EventRecord):
        model.__table__.create(op.get_bind())

def downgrade():
    for model in (EventRecord, LoginSession, Account):
        model.__table__.drop(op.get_bind())
