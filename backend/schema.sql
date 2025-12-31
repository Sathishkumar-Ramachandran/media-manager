-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Companies Table
CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    type VARCHAR(50),
    industry VARCHAR(50),
    address VARCHAR(200),
    website VARCHAR(120),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Company Users Table (Many-to-Many relationship between Users and Companies)
CREATE TABLE IF NOT EXISTS company_users (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    company_id INTEGER NOT NULL REFERENCES companies(id),
    role VARCHAR(20) DEFAULT 'member', -- 'admin', 'member'
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Social Accounts Table
CREATE TABLE IF NOT EXISTS social_accounts (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    platform VARCHAR(50) NOT NULL, -- 'linkedin', 'twitter', 'facebook', 'instagram', 'youtube'
    platform_account_id VARCHAR(100),
    platform_account_name VARCHAR(100),
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    token_expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Onboarding Entries Table
CREATE TABLE IF NOT EXISTS onboarding_entries (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    goal TEXT,
    audience_language TEXT,
    demography TEXT,
    trust_factor TEXT,
    problem_solved TEXT,
    target_audience TEXT,
    content_goal TEXT,
    value_proposition TEXT,
    success_metrics TEXT,
    content_topics TEXT,
    publish_channels TEXT,
    frequency TEXT,
    summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Contents Table
CREATE TABLE IF NOT EXISTS contents (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    title VARCHAR(200) NOT NULL,
    body TEXT,
    media_url VARCHAR(500),
    status VARCHAR(20) DEFAULT 'draft', -- 'draft', 'scheduled', 'published'
    scheduled_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample Data
-- Insert a sample user (password: password)
INSERT INTO users (email, password_hash) VALUES ('demo@example.com', 'scrypt:32768:8:1$l...hash...');

-- Insert a sample company
INSERT INTO companies (name, type, industry) VALUES ('Tech Innovators', 'Startup', 'Technology');

-- Link user to company
INSERT INTO company_users (user_id, company_id, role) VALUES (1, 1, 'admin');

-- Insert sample content
INSERT INTO contents (company_id, title, body, status, scheduled_at) VALUES 
(1, 'Product Launch Announcement', 'We are excited to announce our new product launch next week! Stay tuned.', 'scheduled', '2025-01-15 10:00:00'),
(1, 'Weekly Tips', 'Here are 5 tips to improve your productivity.', 'draft', NULL),
(1, 'Customer Success Story', 'Read how Company X increased their revenue by 50% using our tool.', 'published', '2024-12-20 09:00:00');


-- Content Versions Table
CREATE TABLE IF NOT EXISTS content_versions (
    id SERIAL PRIMARY KEY,
    content_id INTEGER NOT NULL REFERENCES contents(id),
    author_id INTEGER REFERENCES users(id),
    version_label VARCHAR(64),
    script_text TEXT,
    meta_data JSONB,
    ai_generated BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Locale Variants Table
CREATE TABLE IF NOT EXISTS locale_variants (
    id SERIAL PRIMARY KEY,
    version_id INTEGER NOT NULL REFERENCES content_versions(id),
    locale VARCHAR(16) NOT NULL,
    translated_script TEXT,
    translation_source VARCHAR(16),
    status VARCHAR(20) DEFAULT 'draft'
);

-- Assets Table
CREATE TABLE IF NOT EXISTS assets (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    content_id INTEGER REFERENCES contents(id),
    version_id INTEGER REFERENCES content_versions(id),
    type VARCHAR(32),
    url VARCHAR(500),
    thumbnail_url VARCHAR(500),
    meta_data JSONB,
    uploaded_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Audio Tracks Table
CREATE TABLE IF NOT EXISTS audio_tracks (
    id SERIAL PRIMARY KEY,
    variant_id INTEGER NOT NULL REFERENCES locale_variants(id),
    provider VARCHAR(32),
    voice VARCHAR(64),
    url VARCHAR(500),
    length_seconds FLOAT,
    generate_params JSONB,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Captions Table
CREATE TABLE IF NOT EXISTS captions (
    id SERIAL PRIMARY KEY,
    variant_id INTEGER NOT NULL REFERENCES locale_variants(id),
    format VARCHAR(8),
    url VARCHAR(500),
    generated_by VARCHAR(16),
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Schedules Table
CREATE TABLE IF NOT EXISTS schedules (
    id SERIAL PRIMARY KEY,
    content_id INTEGER NOT NULL REFERENCES contents(id),
    variant_id INTEGER REFERENCES locale_variants(id),
    publish_at TIMESTAMP NOT NULL,
    channels JSONB,
    recurrence VARCHAR(32),
    status VARCHAR(20) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Agent Sessions Table
CREATE TABLE IF NOT EXISTS agent_sessions (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    user_id INTEGER REFERENCES users(id),
    session_state VARCHAR(32) DEFAULT 'questionnaire',
    questions JSONB,
    answers JSONB,
    logs JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insights Table
CREATE TABLE IF NOT EXISTS insights (
    id SERIAL PRIMARY KEY,
    content_id INTEGER NOT NULL REFERENCES contents(id),
    variant_id INTEGER REFERENCES locale_variants(id),
    metrics JSONB,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
