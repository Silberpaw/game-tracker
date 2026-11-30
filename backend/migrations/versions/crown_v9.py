from alembic import op
from app.database.models.companion import PersonalRecord
revision='crown_v9'
down_revision='crown_v8'
branch_labels=None
depends_on=None
def upgrade(): PersonalRecord.__table__.create(op.get_bind())
def downgrade(): PersonalRecord.__table__.drop(op.get_bind())
