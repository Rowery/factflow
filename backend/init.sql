-- 创建数据库表结构
-- 这个文件会在PostgreSQL容器启动时自动执行

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- 案件表
CREATE TABLE IF NOT EXISTS cases (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'analyzing',
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- 上传文件表
CREATE TABLE IF NOT EXISTS uploaded_files (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    case_id INTEGER NOT NULL REFERENCES cases(id),
    upload_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 证据表
CREATE TABLE IF NOT EXISTS evidences (
    id SERIAL PRIMARY KEY,
    evidence_name VARCHAR(255) NOT NULL,
    proof_purpose TEXT NOT NULL,
    evidence_type VARCHAR(100) NOT NULL,
    confidence_score FLOAT NOT NULL,
    file_id INTEGER NOT NULL REFERENCES uploaded_files(id),
    case_id INTEGER NOT NULL REFERENCES cases(id),
    page_number INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_cases_user_id ON cases(user_id);
CREATE INDEX IF NOT EXISTS idx_cases_status ON cases(status);
CREATE INDEX IF NOT EXISTS idx_uploaded_files_case_id ON uploaded_files(case_id);
CREATE INDEX IF NOT EXISTS idx_evidences_case_id ON evidences(case_id);
CREATE INDEX IF NOT EXISTS idx_evidences_file_id ON evidences(file_id);

-- 插入默认管理员用户 (密码: admin)
INSERT INTO users (username, hashed_password, is_active)
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6ukx.LFvO6', TRUE)
ON CONFLICT (username) DO NOTHING;
