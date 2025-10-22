-- Run the following line only once

\c auth_db;

DROP TABLE users CASCADE;
DROP TABLE sessions_table CASCADE;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    salt VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions_table (
    id VARCHAR(128) PRIMARY KEY,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL,
    expired BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

DELETE FROM users;
DELETE FROM sessions_table;

-- Seed data
INSERT INTO users(username, password_hash,salt) VALUES
('alice', 'password123', 'password123'),
('bob', 'password123','password123'),
('charlie', 'password123','password123'),
('darwin', 'password123','password123');
