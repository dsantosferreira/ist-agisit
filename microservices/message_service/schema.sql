-- Message table
CREATE TABLE IF NOT EXISTS message (
    id SERIAL PRIMARY KEY,
    text VARCHAR(1000) NOT NULL,
    sender INT,
    group_id INT,
    time TIMESTAMP NOT NULL
);

DELETE FROM message;