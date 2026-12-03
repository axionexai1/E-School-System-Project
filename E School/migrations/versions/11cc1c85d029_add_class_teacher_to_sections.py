"""Add class teacher to sections

Revision ID: 11cc1c85d029
Revises: 65ecce4fd386
Create Date: 2026-11-22 23:09:26.683312

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '11cc1c85d029'
down_revision = '65ecce4fd386'

depends_on = None



def upgrade():
    with op.batch_alter_table('sections', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('class_teacher_id', sa.Integer(), nullable=True)
        )

        batch_op.create_unique_constraint(
            'uq_sections_class_teacher_id',
            ['class_teacher_id']
        )

        batch_op.create_foreign_key(
            'fk_sections_class_teacher_id_teachers',
            'teachers',
            ['class_teacher_id'],
            ['id']
        )


def downgrade():
    with op.batch_alter_table('sections', schema=None) as batch_op:
        batch_op.drop_constraint(
            'fk_sections_class_teacher_id_teachers',
            type_='foreignkey'
        )

        batch_op.drop_constraint(
            'uq_sections_class_teacher_id',
            type_='unique'
        )

        batch_op.drop_column('class_teacher_id')


    # ### end Alembic commands ###
