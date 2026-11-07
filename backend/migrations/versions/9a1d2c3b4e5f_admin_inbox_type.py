"""admin alerts move to the admin panel inbox (notification type 'admin')

Revision ID: 9a1d2c3b4e5f
Revises: 86e1c8dd0318
"""
from alembic import op

revision = '9a1d2c3b4e5f'
down_revision = '86e1c8dd0318'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("UPDATE notifications SET type = 'admin' WHERE link LIKE '/admin%' "
               "AND user_id IN (SELECT id FROM users WHERE role = 'admin')")


def downgrade():
    op.execute("UPDATE notifications SET type = 'info' WHERE type = 'admin'")
