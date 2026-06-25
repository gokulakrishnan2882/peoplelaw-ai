-- PeopleLaw AI — MySQL Database Schema
-- Run this in your MySQL client: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS peoplelaw CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE peoplelaw;

-- ============================================================
-- TABLE: users
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(100)  NOT NULL,
    email       VARCHAR(100)  NOT NULL UNIQUE,
    password    VARCHAR(255)  NOT NULL,
    role        ENUM('citizen','admin') NOT NULL DEFAULT 'citizen',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: categories
-- ============================================================
CREATE TABLE IF NOT EXISTS categories (
    category_id     INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    icon            VARCHAR(10),
    description     TEXT,
    example_problems JSON,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: laws
-- ============================================================
CREATE TABLE IF NOT EXISTS laws (
    law_id              INT AUTO_INCREMENT PRIMARY KEY,
    act_name            VARCHAR(200) NOT NULL,
    year                INT,
    category            VARCHAR(100),
    section_number      VARCHAR(50),
    section_title       VARCHAR(200),
    description         TEXT,
    plain_english       TEXT,
    keywords            TEXT,
    complaint_authority VARCHAR(200),
    helpline            VARCHAR(50),
    time_limit          VARCHAR(100),
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: constitutional_articles
-- ============================================================
CREATE TABLE IF NOT EXISTS constitutional_articles (
    article_id      INT AUTO_INCREMENT PRIMARY KEY,
    article_number  VARCHAR(20),
    part            VARCHAR(10),
    title           VARCHAR(200),
    description     TEXT,
    plain_english   TEXT,
    related_law_id  INT,
    FOREIGN KEY (related_law_id) REFERENCES laws(law_id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: legal_queries
-- ============================================================
CREATE TABLE IF NOT EXISTS legal_queries (
    query_id    INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NULL,
    problem     TEXT NOT NULL,
    category    VARCHAR(100),
    ai_response JSON,
    language    VARCHAR(20) DEFAULT 'English',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: feedback
-- ============================================================
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    query_id    INT NOT NULL,
    helpful     BOOLEAN,
    rating      INT CHECK (rating BETWEEN 1 AND 5),
    comments    TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (query_id) REFERENCES legal_queries(query_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- SEED: categories
-- ============================================================
INSERT INTO categories (name, icon, description, example_problems) VALUES
('Labour & Employment', '⚙️', 'Salary disputes, termination, PF, ESI, overtime issues',
 '["My employer hasn\'t paid salary for 2 months", "I was terminated without notice", "My PF is not being deposited"]'),
('Property & Housing', '🏠', 'Eviction, RERA, land disputes, rent agreements',
 '["My landlord locked my house without notice", "Builder not delivering flat on time", "Illegal eviction by landlord"]'),
('Women\'s Rights', '👩', 'Domestic violence, POSH, dowry, harassment at workplace',
 '["My husband is physically abusing me", "My boss is harassing me at workplace", "In-laws demanding dowry"]'),
('Consumer Rights', '🛒', 'Defective products, online fraud, refunds, service issues',
 '["I was sold a defective product online", "E-commerce not refunding my money", "Insurance claim rejected"]'),
('Police & Criminal', '👮', 'FIR registration, illegal arrest, bail, criminal cases',
 '["Police is not registering my FIR", "I was arrested without reason", "Cheque bounce case filed against me"]'),
('RTI', '📋', 'Right to Information requests, government transparency',
 '["Government office not providing information", "How to file RTI application", "RTI reply not received"]'),
('Banking & Finance', '🏦', 'Unauthorized transactions, loan harassment, cheque issues',
 '["Bank made unauthorized debit from my account", "Loan recovery agents harassing me", "Credit card fraud"]'),
('Education', '🎓', 'RTE, fee refund, discrimination, admission issues',
 '["School refusing admission to my child", "College not refunding fee after withdrawal", "Discrimination in exam"]'),
('Cyber Crime', '💻', 'Online fraud, identity theft, stalking, hacking',
 '["Someone hacked my social media account", "I lost money in online fraud", "Receiving threatening messages online"]'),
('Medical', '💊', 'Medical negligence, insurance, disability rights',
 '["Doctor operated on wrong organ", "Hospital overcharging", "Insurance not covering my treatment"]');

-- ============================================================
-- SEED: laws (sample — AI supplements with full knowledge)
-- ============================================================
INSERT INTO laws (act_name, year, category, section_number, section_title, description, plain_english, keywords, complaint_authority, helpline, time_limit) VALUES
('Payment of Wages Act', 1936, 'Labour & Employment', 'Section 5', 'Time of Payment of Wages',
 'All wages shall be paid before the expiry of the seventh day or tenth day of the following wage period.',
 'Your employer must pay your salary by the 7th or 10th of every month. Delay is illegal.',
 'salary, wages, payment, delay, employer, month',
 'Labour Commissioner Office', '14567', 'Within 1 year'),

('Bharatiya Nyaya Sanhita', 2023, 'Police & Criminal', 'Section 173', 'Cognizable offences',
 'Every information relating to the commission of a cognizable offence shall be recorded by the officer in charge.',
 'Police must register your FIR for any serious crime. Refusing to register FIR is illegal.',
 'FIR, police, cognizable, complaint, register',
 'Superintendent of Police / High Court', '100', 'Immediately'),

('Consumer Protection Act', 2019, 'Consumer Rights', 'Section 35', 'Complaints by consumers',
 'A complaint may be filed with the District Consumer Disputes Redressal Commission.',
 'You can file a complaint against any seller, e-commerce site, or service provider for defective goods or poor service.',
 'consumer, defective, refund, complaint, e-commerce, product',
 'District Consumer Forum', '1915', 'Within 2 years'),

('Protection of Women from Domestic Violence Act', 2005, 'Women''s Rights', 'Section 12', 'Application to Magistrate',
 'An aggrieved person may present an application to the Magistrate seeking one or more reliefs.',
 'If you are facing domestic violence, you can file an application in court to get protection, residence rights, and compensation.',
 'domestic violence, husband, abuse, protection, shelter',
 'Protection Officer / Magistrate Court', '181', 'No time limit'),

('RTI Act', 2005, 'RTI', 'Section 6', 'Request for obtaining information',
 'A person who desires to obtain any information under this Act shall make a request in writing or through electronic means.',
 'You have the right to ask any government office for information. They must reply within 30 days.',
 'RTI, information, government, public authority, transparency',
 'Public Information Officer of the concerned department', NULL, 'Appeal within 30 days if no response'),

('Information Technology Act', 2000, 'Cyber Crime', 'Section 66', 'Computer related offences',
 'If any person, dishonestly or fraudulently, does any act referred to in section 43, he shall be punishable.',
 'Hacking, identity theft, and cyber fraud are punishable crimes. You can file a complaint with the Cyber Crime Cell.',
 'cyber, hacking, fraud, identity theft, online, internet',
 'Cyber Crime Cell / Police', '1930', 'Within 3 years');

-- Default admin user (password: Admin@123)
-- Password hash generated by bcrypt — change before production!
INSERT INTO users (full_name, email, password, role) VALUES
('Admin User', 'admin@peoplelaw.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMqJqhQJGy/JkBQrGz5MYqH3Fy', 'admin');
