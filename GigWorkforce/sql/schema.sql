IF DB_ID('GigWorkforceDB') IS NULL CREATE DATABASE GigWorkforceDB;
GO
USE GigWorkforceDB;
GO
DROP VIEW IF EXISTS vw_freelancer_summary;
DROP TABLE IF EXISTS review, contract, proposal, job_skill, job,
                     freelancer_skill, skill, freelancer, client;
GO
CREATE TABLE client (
    client_id INT IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    company VARCHAR(100) NOT NULL
);
CREATE TABLE freelancer (
    freelancer_id INT IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    hourly_rate DECIMAL(10,2) NOT NULL CHECK (hourly_rate > 0)
);
CREATE TABLE skill (
    skill_id INT IDENTITY PRIMARY KEY,
    skill_name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE freelancer_skill (
    freelancer_id INT NOT NULL REFERENCES freelancer(freelancer_id),
    skill_id INT NOT NULL REFERENCES skill(skill_id),
    PRIMARY KEY (freelancer_id, skill_id)
);
CREATE TABLE job (
    job_id INT IDENTITY PRIMARY KEY,
    client_id INT NOT NULL REFERENCES client(client_id),
    title VARCHAR(150) NOT NULL,
    budget DECIMAL(12,2) NOT NULL CHECK (budget > 0),
    posted_date DATE NOT NULL
);
CREATE TABLE job_skill (
    job_id INT NOT NULL REFERENCES job(job_id),
    skill_id INT NOT NULL REFERENCES skill(skill_id),
    PRIMARY KEY (job_id, skill_id)
);
CREATE TABLE proposal (
    proposal_id INT IDENTITY PRIMARY KEY,
    job_id INT NOT NULL REFERENCES job(job_id),
    freelancer_id INT NOT NULL REFERENCES freelancer(freelancer_id),
    bid_amount DECIMAL(12,2) NOT NULL CHECK (bid_amount > 0),
    status VARCHAR(10) NOT NULL DEFAULT 'Pending'
        CHECK (status IN ('Pending','Accepted','Rejected')),
    UNIQUE (job_id, freelancer_id)
);
CREATE UNIQUE INDEX ux_one_accepted ON proposal(job_id)
    WHERE status = 'Accepted';
CREATE TABLE contract (
    contract_id INT IDENTITY PRIMARY KEY,
    proposal_id INT NOT NULL UNIQUE REFERENCES proposal(proposal_id),
    agreed_amount DECIMAL(12,2) NOT NULL CHECK (agreed_amount > 0),
    status VARCHAR(10) NOT NULL DEFAULT 'Offered'
        CHECK (status IN ('Offered','Active','Completed','Cancelled')),
    commission_rate DECIMAL(5,2) NULL
    CHECK (commission_rate IN (10, 15, 20)),
    paid_at DATE NULL,
    commission_amount AS CAST(ROUND(agreed_amount * commission_rate / 100, 2)
                              AS DECIMAL(12,2)) PERSISTED
);
CREATE TABLE review (
    review_id INT IDENTITY PRIMARY KEY,
    contract_id INT NOT NULL UNIQUE REFERENCES contract(contract_id),
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comments VARCHAR(500) NOT NULL
);
GO
CREATE VIEW vw_freelancer_summary AS
SELECT f.freelancer_id, f.name,
       COUNT(c.contract_id) AS completed_contracts,
       COALESCE(SUM(c.agreed_amount), 0) AS lifetime_earnings,
       COALESCE(SUM(c.agreed_amount - c.commission_amount), 0) AS net_earnings,
       CAST(AVG(r.rating * 1.0) AS DECIMAL(3,2)) AS avg_rating
FROM freelancer f
LEFT JOIN proposal p ON p.freelancer_id = f.freelancer_id
LEFT JOIN contract c ON c.proposal_id = p.proposal_id AND c.status = 'Completed'
LEFT JOIN review r ON r.contract_id = c.contract_id
GROUP BY f.freelancer_id, f.name;
GO