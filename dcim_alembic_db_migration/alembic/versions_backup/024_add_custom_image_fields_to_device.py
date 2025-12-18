"""
Add custom front_image and rear_image columns to Device for Base64 storage

Revision ID: 024_add_custom_image_fields_to_device
Revises: 023_alter_model_device_rack_schema
Create Date: 2025-12-14 17:00:00.000000
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from oracle_helpers import (
    add_column_if_not_exists,
    drop_column_if_exists,
)

revision = "024_add_custom_image_fields_to_device"
down_revision = "023_alter_model_device_rack_schema"
branch_labels = None
depends_on = None

SCHEMA = "dcim"

def upgrade() -> None:
    # Add front_image and rear_image to dcim_device (CLOB for Oracle)
    add_column_if_not_exists(
        SCHEMA,
        "dcim_device",
        sa.Column("front_image", sa.Text(), nullable=True),
    )
    add_column_if_not_exists(
        SCHEMA,
        "dcim_device",
        sa.Column("rear_image", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    # Remove front_image and rear_image from dcim_device
    drop_column_if_exists(SCHEMA, "dcim_device", "front_image")
    drop_column_if_exists(SCHEMA, "dcim_device", "rear_image")
