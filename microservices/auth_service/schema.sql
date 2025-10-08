-- Run the following line only once

\c auth_db;

DROP TABLE users CASCADE;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    salt VARCHAR(32) NOT NULL
);

DELETE FROM users;

-- Seed data
INSERT INTO users(username, password_hash,salt) VALUES
('alice', 'password123', 'password123'),
('bob', 'password123','password123'),
('charlie', 'password123','password123'),
('darwin', 'password123','password123');