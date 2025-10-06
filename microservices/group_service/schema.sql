-- Run the following line only once
-- CREATE DATABASE group_db;

\c group_db;

DROP TABLE groups CASCADE;
DROP TABLE user_group CASCADE;

-- Groups table
CREATE TABLE IF NOT EXISTS groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50),
    create_time TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS user_group (
    user_id INT,
    group_id INT REFERENCES groups(id) ON DELETE CASCADE,
    private_chat_user INT,
    private_chat_username VARCHAR(50),
    last_seen TIMESTAMP NOT NULL
);

DELETE FROM groups;
DELETE FROM user_group;