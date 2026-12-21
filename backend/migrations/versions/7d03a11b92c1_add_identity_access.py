"""Add identity ownership and explicit assessment access grants."""

import sqlalchemy as sa
from alembic import op

revision = "7d03a11b92c1"
down_revision = "4c2e2b399396"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("workers", sa.Column("identity_subject", sa.String(100), nullable=True))
    op.create_unique_constraint("uq_workers_identity_subject", "workers", ["identity_subject"])
    op.create_table(
        "assessment_access",
        sa.Column(
            "session_id", sa.Uuid(),
            sa.ForeignKey("assessment_sessions.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("subject", sa.String(100), primary_key=True),
        sa.Column("role", sa.String(30), primary_key=True),
        sa.CheckConstraint(
            "role IN ('assessor', 'senior_assessor', 'auditor')",
            name="ck_assessment_access_role",
        ),
    )


def downgrade():
    op.drop_table("assessment_access")
    op.drop_constraint("uq_workers_identity_subject", "workers", type_="unique")
    op.drop_column("workers", "identity_subject")
