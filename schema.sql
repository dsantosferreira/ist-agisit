-- Run the following line only once
-- CREATE DATABASE my_app_db;

\c my_app_db;

DROP TABLE users CASCADE;
DROP TABLE groups CASCADE;
DROP TABLE user_group CASCADE;
DROP TABLE message CASCADE;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
    --salt VARCHAR(50) NOT NULL
);

-- Groups table
CREATE TABLE IF NOT EXISTS groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50),
    create_time TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS user_group (
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    group_id INT REFERENCES groups(id) ON DELETE CASCADE,
    private_chat_user INT REFERENCES users(id) on DELETE CASCADE,
    private_chat_username VARCHAR(50),
    last_seen TIMESTAMP NOT NULL
);

-- Message table
CREATE TABLE IF NOT EXISTS message (
    id SERIAL PRIMARY KEY,
    text VARCHAR(1000) NOT NULL,
    sender INT REFERENCES users(id) ON DELETE CASCADE,
    group_id INT REFERENCES groups(id) ON DELETE CASCADE,
    time TIMESTAMP NOT NULL
);

delete from users;
delete from groups;
delete from user_group;
delete from message;

-- Seed data
INSERT INTO users (username, password) VALUES
('alice', 'password123'),
('bob', 'password123'),
('charlie', 'password123'),
('darwin', 'password123');
