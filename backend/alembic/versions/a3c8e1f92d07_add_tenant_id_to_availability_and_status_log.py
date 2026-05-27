"""add_tenant_id_to_availability_and_status_log

Revision ID: a3c8e1f92d07
Revises: f120ad3bbcda
Create Date: 2026-05-27 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a3c8e1f92d07'
down_revision: Union[str, None] = 'f120ad3bbcda'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add tenant_id to availability_rules
    op.add_column(
        'availability_rules',
        sa.Column('tenant_id', sa.UUID(), nullable=False)
    )
    op.create_foreign_key(
        'fk_availability_rules_tenant_id',
        'availability_rules', 'tenants',
        ['tenant_id'], ['id']
    )
    op.create_index(
        op.f('ix_availability_rules_tenant_id'),
        'availability_rules', ['tenant_id'], unique=False
    )

    # Add tenant_id to availability_exceptions
    op.add_column(
        'availability_exceptions',
        sa.Column('tenant_id', sa.UUID(), nullable=False)
    )
    op.create_foreign_key(
        'fk_availability_exceptions_tenant_id',
        'availability_exceptions', 'tenants',
        ['tenant_id'], ['id']
    )
    op.create_index(
        op.f('ix_availability_exceptions_tenant_id'),
        'availability_exceptions', ['tenant_id'], unique=False
    )

    # Add tenant_id to booking_status_logs
    op.add_column(
        'booking_status_logs',
        sa.Column('tenant_id', sa.UUID(), nullable=False)
    )
    op.create_foreign_key(
        'fk_booking_status_logs_tenant_id',
        'booking_status_logs', 'tenants',
        ['tenant_id'], ['id']
    )
    op.create_index(
        op.f('ix_booking_status_logs_tenant_id'),
        'booking_status_logs', ['tenant_id'], unique=False
    )


def downgrade() -> None:
    # Remove tenant_id from booking_status_logs
    op.drop_index(
        op.f('ix_booking_status_logs_tenant_id'),
        table_name='booking_status_logs'
    )
    op.drop_constraint(
        'fk_booking_status_logs_tenant_id',
        'booking_status_logs', type_='foreignkey'
    )
    op.drop_column('booking_status_logs', 'tenant_id')

    # Remove tenant_id from availability_exceptions
    op.drop_index(
        op.f('ix_availability_exceptions_tenant_id'),
        table_name='availability_exceptions'
    )
    op.drop_constraint(
        'fk_availability_exceptions_tenant_id',
        'availability_exceptions', type_='foreignkey'
    )
    op.drop_column('availability_exceptions', 'tenant_id')

    # Remove tenant_id from availability_rules
    op.drop_index(
        op.f('ix_availability_rules_tenant_id'),
        table_name='availability_rules'
    )
    op.drop_constraint(
        'fk_availability_rules_tenant_id',
        'availability_rules', type_='foreignkey'
    )
    op.drop_column('availability_rules', 'tenant_id')
