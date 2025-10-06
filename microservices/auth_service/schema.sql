-- Run the following line only once
-- CREATE DATABASE auth_db;

\c auth_db;

DROP TABLE users CASCADE;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
    --salt VARCHAR(50) NOT NULL
);

DELETE FROM users;

-- Seed data
INSERT INTO users(username, password) VALUES
('alice', 'password123'),
('bob', 'password123'),
('charlie', 'password123'),
('darwin', 'password123');