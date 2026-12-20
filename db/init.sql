-- This runs only once, when the database volume is still empty.

CREATE TABLE books (
    id      SERIAL PRIMARY KEY,
    isbn    TEXT NOT NULL UNIQUE,
    title   TEXT NOT NULL,
    author  TEXT NOT NULL,
    copies  INTEGER NOT NULL CHECK (copies > 0)
);

CREATE TABLE members (
    id          SERIAL PRIMARY KEY,
    student_no  TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    course      TEXT NOT NULL
);

CREATE TABLE loans (
    id           SERIAL PRIMARY KEY,
    book_id      INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    member_id    INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    borrow_date  DATE NOT NULL,
    due_date     DATE NOT NULL,
    return_date  DATE,
    fine         INTEGER NOT NULL DEFAULT 0
);

-- Sample records
INSERT INTO books (isbn, title, author, copies) VALUES
    ('9780132350884', 'Clean Code', 'Robert C. Martin', 3),
    ('9780201633610', 'Design Patterns', 'Erich Gamma et al.', 2),
    ('9781593279288', 'Python Crash Course', 'Eric Matthes', 4),
    ('9780143039693', 'Noli Me Tangere', 'Jose Rizal', 5),
    ('9780143106395', 'El Filibusterismo', 'Jose Rizal', 1);

INSERT INTO members (student_no, name, course) VALUES
    ('SAMPLE-001', 'Juan Dela Cruz', 'BSIT'),
    ('SAMPLE-002', 'Maria Santos', 'BSCS'),
    ('SAMPLE-003', 'Pedro Reyes', 'BSIS');

-- One normal loan and one overdue loan
INSERT INTO loans (book_id, member_id, borrow_date, due_date) VALUES
    (1, 1, CURRENT_DATE - 2, CURRENT_DATE + 5),
    (2, 2, CURRENT_DATE - 12, CURRENT_DATE - 5);
