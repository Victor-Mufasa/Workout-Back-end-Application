"""Allow nullable reps and duration_seconds

Revision ID: eafb506fe1ea
Revises: 5de13feaf385
Create Date: 2026-12-12 21:41:40.094782

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'eafb506fe1ea'
down_revision = '5de13feaf385'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('workout_exercises', schema=None) as batch_op:
        batch_op.alter_column('reps',
               existing_type=sa.INTEGER(),
               nullable=True)
        batch_op.alter_column('duration_seconds',
               existing_type=sa.INTEGER(),
               nullable=True)

def downgrade():
    with op.batch_alter_table('workout_exercises', schema=None) as batch_op:
        batch_op.alter_column('reps',
               existing_type=sa.INTEGER(),
               nullable=False)
        batch_op.alter_column('duration_seconds',
               existing_type=sa.INTEGER(),
               nullable=False)

    # ### end Alembic commands ###
