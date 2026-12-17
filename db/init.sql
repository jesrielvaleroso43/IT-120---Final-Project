-- ShelfWise Library: database schema and sample data.
-- PostgreSQL runs this file automatically the FIRST time the database
-- volume is created (it is mounted into /docker-entrypoint-initdb.d/).

CREATE TABLE IF NOT EXISTS books (
    id                SERIAL PRIMARY KEY,
    title             VARCHAR(200) NOT NULL,
    author            VARCHAR(150) NOT NULL,
    isbn              VARCHAR(20)  NOT NULL UNIQUE,
    category          VARCHAR(60)  NOT NULL DEFAULT 'General',
    published_year    INTEGER,
    total_copies      INTEGER      NOT NULL DEFAULT 1 CHECK (total_copies >= 1),
    available_copies  INTEGER      NOT NULL DEFAULT 1 CHECK (available_copies >= 0),
    created_at        TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS members (
    id           SERIAL PRIMARY KEY,
    full_name    VARCHAR(150) NOT NULL,
    email        VARCHAR(150) NOT NULL UNIQUE,
    phone        VARCHAR(30)  NOT NULL DEFAULT '',
    member_type  VARCHAR(20)  NOT NULL DEFAULT 'Student',
    created_at   TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS loans (
    id           SERIAL PRIMARY KEY,
    book_id      INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    member_id    INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    borrow_date  DATE    NOT NULL DEFAULT CURRENT_DATE,
    due_date     DATE    NOT NULL,
    return_date  DATE
);

-- Sample data so the demo has something to show
INSERT INTO books (title, author, isbn, category, published_year, total_copies, available_copies) VALUES
 ('Noli Me Tangere',                 'Jose Rizal',              '9789710810736', 'Filipino Literature', 1887, 3, 2),
 ('El Filibusterismo',               'Jose Rizal',              '9789710810743', 'Filipino Literature', 1891, 2, 2),
 ('Clean Code',                      'Robert C. Martin',        '9780132350884', 'Programming',         2008, 2, 1),
 ('Design Patterns',                 'Erich Gamma et al.',      '9780201633610', 'Programming',         1994, 1, 1),
 ('Docker Deep Dive',                'Nigel Poulton',           '9781916585256', 'DevOps',              2023, 2, 2),
 ('Introduction to Algorithms',      'Thomas H. Cormen et al.', '9780262046305', 'Computer Science',    2022, 1, 1),
 ('Dekada ''70',                     'Lualhati Bautista',       '9789712727506', 'Filipino Literature', 1983, 1, 1);

INSERT INTO members (full_name, email, phone, member_type) VALUES
 ('Maria Santos',    'maria.santos@student.edu.ph', '0917 123 4567', 'Student'),
 ('Juan Dela Cruz',  'juan.delacruz@student.edu.ph', '0918 234 5678', 'Student'),
 ('Prof. Ana Reyes', 'ana.reyes@faculty.edu.ph',    '0919 345 6789', 'Faculty');

-- Two active loans (one overdue) to match the available_copies above
INSERT INTO loans (book_id, member_id, borrow_date, due_date) VALUES
 (1, 1, CURRENT_DATE - 5,  CURRENT_DATE + 9),
 (3, 2, CURRENT_DATE - 20, CURRENT_DATE - 6);
