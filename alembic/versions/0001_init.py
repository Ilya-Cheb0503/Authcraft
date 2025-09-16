
from alembic import op
import sqlalchemy as sa

revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table('users',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('first_name', sa.String(100), nullable=True),
        sa.Column('last_name', sa.String(100), nullable=True),
        sa.Column('middle_name', sa.String(100), nullable=True),
        sa.Column('email', sa.String(255), unique=True, index=True, nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean, nullable=False, server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'))
    )
    op.create_table('roles',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(50), unique=True, nullable=False),
        sa.Column('description', sa.String(255), nullable=True)
    )
    op.create_table('user_roles',
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('role_id', sa.Integer, sa.ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True)
    )
    op.create_table('business_elements',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('code', sa.String(50), unique=True, nullable=False),
        sa.Column('description', sa.String(255), nullable=True)
    )
    op.create_table('access_roles_rules',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('role_id', sa.Integer, sa.ForeignKey('roles.id', ondelete='CASCADE'), nullable=False),
        sa.Column('element_id', sa.Integer, sa.ForeignKey('business_elements.id', ondelete='CASCADE'), nullable=False),
        sa.Column('read_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.Column('read_all_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.Column('create_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.Column('update_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.Column('update_all_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.Column('delete_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.Column('delete_all_permission', sa.Boolean, nullable=False, server_default=sa.text('false')),
        sa.UniqueConstraint('role_id', 'element_id', name='uq_role_element')
    )
    op.create_table('sessions',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('jti', sa.String(64), nullable=False, index=True),
        sa.Column('refresh_jti', sa.String(64), nullable=False, index=True),
        sa.Column('user_agent', sa.String(255), nullable=True),
        sa.Column('ip', sa.String(64), nullable=True),
        sa.Column('expires_at', sa.DateTime, nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'))
    )
def downgrade() -> None:
    op.drop_table('sessions')
    op.drop_table('access_roles_rules')
    op.drop_table('business_elements')
    op.drop_table('user_roles')
    op.drop_table('roles')
    op.drop_table('users')
