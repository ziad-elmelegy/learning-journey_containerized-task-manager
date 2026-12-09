
CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT DEFAULT '',
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

INSERT INTO tasks (title, description)
VALUES
    ('Understand Docker Images', 'Learn how Docker builds images'),
    ('Understand Docker Networks', 'Practice container communication'),
    ('Understand Docker Volumes', 'Test persistent storage')
ON CONFLICT DO NOTHING;
