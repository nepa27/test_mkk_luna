from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table('buildings',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('address', sa.String(), nullable=True),
                    sa.Column('latitude', sa.Float(), nullable=True),
                    sa.Column('longitude', sa.Float(), nullable=True),
                    sa.PrimaryKeyConstraint('id')
                    )
    op.create_index(op.f('ix_buildings_id'), 'buildings', ['id'], unique=False)

    op.create_table('activities',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('name', sa.String(), nullable=True),
                    sa.Column('parent_id', sa.Integer(), nullable=True),
                    sa.Column('level', sa.Integer(), nullable=True),
                    sa.ForeignKeyConstraint(['parent_id'], ['activities.id'], ),
                    sa.PrimaryKeyConstraint('id'),
                    sa.CheckConstraint('level <= 3', name='level_check')
                    )
    op.create_index(op.f('ix_activities_id'), 'activities', ['id'], unique=False)
    op.create_index(op.f('ix_activities_name'), 'activities', ['name'], unique=False)

    op.create_table('organizations',
                    sa.Column('id', sa.Integer(), nullable=False),
                    sa.Column('name', sa.String(), nullable=True),
                    sa.Column('building_id', sa.Integer(), nullable=True),
                    sa.ForeignKeyConstraint(['building_id'], ['buildings.id'], ),
                    sa.PrimaryKeyConstraint('id')
                    )
    op.create_index(op.f('ix_organizations_id'), 'organizations', ['id'], unique=False)
    op.create_index(op.f('ix_organizations_name'), 'organizations', ['name'], unique=False)

    op.create_table('organization_phone',
                    sa.Column('organization_id', sa.Integer(), nullable=True),
                    sa.Column('phone', sa.String(), nullable=True),
                    sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], )
                    )

    op.create_table('organization_activity',
                    sa.Column('organization_id', sa.Integer(), nullable=True),
                    sa.Column('activity_id', sa.Integer(), nullable=True),
                    sa.ForeignKeyConstraint(['activity_id'], ['activities.id'], ),
                    sa.ForeignKeyConstraint(['organization_id'], ['organizations.id'], )
                    )

def downgrade() -> None:
    op.drop_table('organization_activity')
    op.drop_table('organization_phone')
    op.drop_index(op.f('ix_organizations_name'), table_name='organizations')
    op.drop_index(op.f('ix_organizations_id'), table_name='organizations')
    op.drop_table('organizations')
    op.drop_index(op.f('ix_activities_name'), table_name='activities')
    op.drop_index(op.f('ix_activities_id'), table_name='activities')
    op.drop_table('activities')
    op.drop_index(op.f('ix_buildings_id'), table_name='buildings')
    op.drop_table('buildings')