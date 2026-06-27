"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-27
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('username', sa.String(50), unique=True, nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        'interview_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('category', sa.String(30), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='in_progress'),
        sa.Column('total_questions', sa.Integer(), server_default='0'),
        sa.Column('correct_count', sa.Integer(), server_default='0'),
        sa.Column('score', sa.Float(), server_default='0'),
        sa.Column('started_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'interview_answers',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('interview_sessions.id'), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('question_type', sa.String(20), nullable=False),
        sa.Column('user_answer', sa.Text(), nullable=False),
        sa.Column('correct_answer', sa.Text(), nullable=False),
        sa.Column('score', sa.Float(), nullable=False),
        sa.Column('similarity_score', sa.Float(), nullable=True),
        sa.Column('keyword_score', sa.Float(), nullable=True),
        sa.Column('semantic_score', sa.Float(), nullable=True),
        sa.Column('feedback', postgresql.JSONB(), nullable=True),
    )

    op.create_table(
        'wrong_questions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('category', sa.String(30), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('question_type', sa.String(20), nullable=False),
        sa.Column('correct_answer', sa.Text(), nullable=False),
        sa.Column('last_user_answer', sa.Text(), nullable=True),
        sa.Column('consecutive_correct', sa.Integer(), server_default='0'),
        sa.Column('review_count', sa.Integer(), server_default='0'),
        sa.Column('mastered', sa.Boolean(), server_default='false'),
        sa.Column('source_answer_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('interview_answers.id'), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('last_reviewed_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'learning_progress',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('category', sa.String(30), nullable=False),
        sa.Column('total_answered', sa.Integer(), server_default='0'),
        sa.Column('total_correct', sa.Integer(), server_default='0'),
        sa.Column('wrong_count', sa.Integer(), server_default='0'),
        sa.Column('mastered_count', sa.Integer(), server_default='0'),
        sa.Column('accuracy_rate', sa.Float(), server_default='0'),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.UniqueConstraint('user_id', 'category'),
    )


def downgrade() -> None:
    op.drop_table('learning_progress')
    op.drop_table('wrong_questions')
    op.drop_table('interview_answers')
    op.drop_table('interview_sessions')
    op.drop_table('users')
