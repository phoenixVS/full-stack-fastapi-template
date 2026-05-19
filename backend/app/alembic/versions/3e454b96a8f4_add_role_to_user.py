"""Add role to user (replaces is_superuser)

Revision ID: 3e454b96a8f4
Revises: fe56fa70289e
Create Date: 2026-05-19 00:00:00.000000

"""
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "3e454b96a8f4"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None

userrole_enum = sa.Enum("admin", "manager", "member", name="userrole")


def upgrade():
    userrole_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "user",
        sa.Column(
            "role",
            sa.Enum("admin", "manager", "member", name="userrole", create_type=False),
            nullable=False,
            server_default="member",
        ),
    )

    # Migrate existing superusers to the admin role
    op.execute("UPDATE \"user\" SET role = 'admin' WHERE is_superuser = true")

    op.drop_column("user", "is_superuser")


def downgrade():
    op.add_column(
        "user",
        sa.Column(
            "is_superuser",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )

    op.execute("UPDATE \"user\" SET is_superuser = true WHERE role = 'admin'")

    op.drop_column("user", "role")
    userrole_enum.drop(op.get_bind(), checkfirst=True)
