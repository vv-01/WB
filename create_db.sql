-- SQL Script to create new database for WB Project v2
-- PostgreSQL

-- Create database
CREATE DATABASE wb_v2;

-- Connect to the new database
\c wb_v2;

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE users (
    user_id BIGSERIAL PRIMARY KEY,
    full_name VARCHAR(255),
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20),
    role VARCHAR(50) DEFAULT 'user',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_phone ON users(phone_number);

-- Themes table
CREATE TABLE themes (
    theme_id BIGSERIAL PRIMARY KEY,
    theme_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Subject areas table
CREATE TABLE subject_areas (
    subject_id BIGSERIAL PRIMARY KEY,
    theme_id BIGINT NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (theme_id) REFERENCES themes(theme_id) ON DELETE CASCADE
);

CREATE INDEX idx_subject_areas_theme ON subject_areas(theme_id);

-- Questions table
CREATE TABLE questions (
    question_id BIGSERIAL PRIMARY KEY,
    subject_id BIGINT NOT NULL,
    text TEXT NOT NULL,
    weight NUMERIC(5, 2) DEFAULT 1.0,
    scale_min NUMERIC DEFAULT 1,
    scale_max NUMERIC DEFAULT 5,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id) REFERENCES subject_areas(subject_id) ON DELETE CASCADE
);

CREATE INDEX idx_questions_subject ON questions(subject_id);

-- Superpowers table
CREATE TABLE superpowers (
    id SERIAL PRIMARY KEY,
    sub_type VARCHAR(255) UNIQUE NOT NULL,
    type VARCHAR(100),
    in_flow TEXT,
    out_of_flow TEXT,
    likes TEXT,
    dislikes TEXT,
    challenges TEXT,
    brought_alive_by TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_superpowers_sub_type ON superpowers(sub_type);

-- Latent trait inferences table
CREATE TABLE latent_trait_inferences (
    id SERIAL PRIMARY KEY,
    question_id BIGINT NOT NULL,
    superpower_id INT NOT NULL,
    weight FLOAT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE,
    FOREIGN KEY (superpower_id) REFERENCES superpowers(id) ON DELETE CASCADE
);

CREATE INDEX idx_latent_trait_question ON latent_trait_inferences(question_id);
CREATE INDEX idx_latent_trait_superpower ON latent_trait_inferences(superpower_id);

-- Assessments table
CREATE TABLE assessments (
    assessment_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    theme_id BIGINT,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) DEFAULT 'in_progress',
    normalized_score NUMERIC(5, 2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (theme_id) REFERENCES themes(theme_id) ON DELETE SET NULL
);

CREATE INDEX idx_assessments_user ON assessments(user_id);
CREATE INDEX idx_assessments_theme ON assessments(theme_id);

-- Answers table
CREATE TABLE answers (
    answer_id BIGSERIAL PRIMARY KEY,
    assessment_id BIGINT NOT NULL,
    question_id BIGINT NOT NULL,
    response INT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE
);

CREATE INDEX idx_answers_assessment ON answers(assessment_id);
CREATE INDEX idx_answers_question ON answers(question_id);

-- Subject results table
CREATE TABLE subject_results (
    subject_result_id BIGSERIAL PRIMARY KEY,
    assessment_id BIGINT NOT NULL,
    subject_id BIGINT NOT NULL,
    raw_score NUMERIC(10, 2),
    normalized_score NUMERIC(5, 2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subject_areas(subject_id) ON DELETE CASCADE
);

CREATE INDEX idx_subject_results_assessment ON subject_results(assessment_id);
CREATE INDEX idx_subject_results_subject ON subject_results(subject_id);

-- Results table
CREATE TABLE results (
    result_id BIGSERIAL PRIMARY KEY,
    assessment_id BIGINT NOT NULL,
    theme_id BIGINT,
    raw_score NUMERIC(10, 2),
    normalized_score NUMERIC(5, 2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id) ON DELETE CASCADE,
    FOREIGN KEY (theme_id) REFERENCES themes(theme_id) ON DELETE SET NULL
);

CREATE INDEX idx_results_assessment ON results(assessment_id);
CREATE INDEX idx_results_theme ON results(theme_id);

-- AI Summaries table
CREATE TABLE ai_summaries (
    summary_id BIGSERIAL PRIMARY KEY,
    assessment_id BIGINT NOT NULL,
    summary TEXT,
    recommendations TEXT,
    other TEXT,
    model_used VARCHAR(255),
    superpower_scores JSONB,
    version INT DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id) ON DELETE CASCADE
);

CREATE INDEX idx_ai_summaries_assessment ON ai_summaries(assessment_id);

-- Resources table (optional)
CREATE TABLE resources (
    resource_id BIGSERIAL PRIMARY KEY,
    question_id BIGINT,
    title VARCHAR(255),
    content TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE
);

CREATE INDEX idx_resources_question ON resources(question_id);

-- Grant permissions if needed (adjust user as needed)
-- GRANT ALL PRIVILEGES ON DATABASE wb_v2 TO your_user;
