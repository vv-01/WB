"""Add superpowers and latent trait tables

Revision ID: 002_add_superpowers
Revises: 001_initial
Create Date: 2026-01-20 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002_add_superpowers'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create superpowers table
    op.create_table(
        'superpowers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('sub_type', sa.String(length=255), nullable=False),
        sa.Column('type', sa.String(length=100), nullable=True),
        sa.Column('in_flow', sa.Text(), nullable=True),
        sa.Column('out_of_flow', sa.Text(), nullable=True),
        sa.Column('likes', sa.Text(), nullable=True),
        sa.Column('dislikes', sa.Text(), nullable=True),
        sa.Column('challenges', sa.Text(), nullable=True),
        sa.Column('brought_alive_by', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_superpowers_id'), 'superpowers', ['id'], unique=False)
    op.create_index(op.f('ix_superpowers_sub_type'), 'superpowers', ['sub_type'], unique=True)

    # Create latent_trait_inferences table
    op.create_table(
        'latent_trait_inferences',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('superpower_id', sa.Integer(), nullable=False),
        sa.Column('weight', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['question_id'], ['questions.question_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['superpower_id'], ['superpowers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_latent_trait_inferences_id'), 'latent_trait_inferences', ['id'], unique=False)
    op.create_index(op.f('ix_latent_trait_inferences_question_id'), 'latent_trait_inferences', ['question_id'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index(op.f('ix_latent_trait_inferences_question_id'), table_name='latent_trait_inferences')
    op.drop_index(op.f('ix_latent_trait_inferences_id'), table_name='latent_trait_inferences')
    op.drop_table('latent_trait_inferences')
    
    op.drop_index(op.f('ix_superpowers_sub_type'), table_name='superpowers')
    op.drop_index(op.f('ix_superpowers_id'), table_name='superpowers')
    op.drop_table('superpowers')
