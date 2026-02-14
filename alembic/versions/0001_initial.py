"""initial

Revision ID: 0001_initial
Revises:
Create Date: 2026-02-14
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=100), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "leagues",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
    )
    op.create_index("ix_leagues_name", "leagues", ["name"], unique=True)

    league_role_enum = sa.Enum("owner", "admin", "mod", "participant", name="leaguerole")
    league_role_enum.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "league_members",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("league_id", sa.Integer(), sa.ForeignKey("leagues.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", league_role_enum, nullable=False),
        sa.UniqueConstraint("league_id", "user_id", name="uq_league_user"),
    )

    reg_type_enum = sa.Enum("participant", "team", name="registrationtype")
    reg_type_enum.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "tournaments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("league_id", sa.Integer(), sa.ForeignKey("leagues.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("auto_approve", sa.Boolean(), nullable=False),
        sa.Column("registration_type", reg_type_enum, nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
    )

    reg_status_enum = sa.Enum("pending", "approved", "rejected", name="registrationstatus")
    reg_status_enum.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "registrations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tournament_id", sa.Integer(), sa.ForeignKey("tournaments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("team_name", sa.String(length=120), nullable=True),
        sa.Column("status", reg_status_enum, nullable=False),
        sa.UniqueConstraint("tournament_id", "user_id", name="uq_tournament_user"),
    )

    match_status_enum = sa.Enum("pending", "submitted", "confirmed", name="matchstatus")
    match_status_enum.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "matches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tournament_id", sa.Integer(), sa.ForeignKey("tournaments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column("slot_number", sa.Integer(), nullable=False),
        sa.Column("participant_a_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("participant_b_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("score_a", sa.Integer(), nullable=True),
        sa.Column("score_b", sa.Integer(), nullable=True),
        sa.Column("winner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("status", match_status_enum, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("matches")
    op.drop_table("registrations")
    op.drop_table("tournaments")
    op.drop_table("league_members")
    op.drop_index("ix_leagues_name", table_name="leagues")
    op.drop_table("leagues")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
