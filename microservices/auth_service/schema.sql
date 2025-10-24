-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    salt VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS _sessions (
    session_id VARCHAR(64) PRIMARY KEY,
    user_id INT UNIQUE NOT NULL REFERENCES users(id),
    created_at TIMESTAMP NOT NULL,
    expires_at TIMESTAMP NOT NULL
);

DELETE FROM users;
DELETE FROM _sessions;

-- Seed data
INSERT INTO users(username, password_hash,salt) VALUES
('alice', 'password123', 'password123'),
('bob', 'password123','password123'),
('charlie', 'password123','password123'),
('darwin', 'password123','password123');
