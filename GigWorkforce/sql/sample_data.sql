USE GigWorkforceDB;
GO
INSERT INTO client (name, email, company) VALUES
('Anita Rao','anita@nova.com','Nova Labs'),
('Vikram Shah','vikram@zen.com','Zen Retail'),
('Priya Nair','priya@medi.com','MediCare'),
('John Mathew','john@fin.com','FinEdge'),
('Sara Khan','sara@edu.com','EduSpark');

INSERT INTO freelancer (name, email, hourly_rate) VALUES
('Arjun Kumar','arjun@mail.com',900),
('Divya Menon','divya@mail.com',800),
('Karthik Iyer','karthik@mail.com',750),
('Meera Das','meera@mail.com',700),
('Rahul Verma','rahul@mail.com',650),
('Sneha Pillai','sneha@mail.com',600);

INSERT INTO skill (skill_name) VALUES
('Python'),('SQL'),('Java'),('React'),('UI Design'),('Data Analysis'),('Machine Learning');

INSERT INTO freelancer_skill (freelancer_id, skill_id) VALUES
(1,1),(1,2),(1,7),(2,1),(2,6),(2,2),(3,3),(3,2),
(4,4),(4,5),(5,1),(5,4),(6,5),(6,6);

INSERT INTO job (client_id, title, budget, posted_date) VALUES
(1,'Sales dashboard',65000,'2026-01-05'),
(2,'Online store UI',45000,'2026-01-20'),
(3,'Patient database',50000,'2026-02-02'),
(4,'Fraud detection model',95000,'2026-02-18'),
(5,'Course website',40000,'2026-03-03'),
(1,'Churn analysis',35000,'2026-03-15'),
(2,'Inventory API',55000,'2026-04-01'),
(3,'Report automation',30000,'2026-04-20'),
(4,'Risk scoring engine',85000,'2026-05-06'),
(5,'Quiz portal',38000,'2026-05-22'),
(1,'Data pipeline',45000,'2026-06-08'),
(2,'Mobile mockups',25000,'2026-06-25'),
(3,'Billing module',60000,'2026-07-10'),
(4,'KPI analytics',32000,'2026-08-01'),
(5,'Recommendation model',75000,'2026-08-19'),
(1,'Chatbot prototype',50000,'2026-09-05'),
(2,'Landing page',20000,'2026-10-01'),
(3,'Appointment app',70000,'2026-11-12');

INSERT INTO job_skill (job_id, skill_id) VALUES
(1,1),(1,2),(2,4),(2,5),(3,2),(3,3),(4,1),(4,7),(5,4),(6,6),(6,1),(7,1),(7,2),
(8,1),(9,7),(9,2),(10,4),(11,1),(11,2),(12,5),(13,3),(13,2),(14,6),(14,2),
(15,7),(15,1),(16,1),(16,7),(17,4),(17,5),(18,3),(18,4);

INSERT INTO proposal (job_id, freelancer_id, bid_amount, status) VALUES
(1,1,60000,'Accepted'),(2,4,42000,'Accepted'),(3,3,48000,'Accepted'),
(4,1,90000,'Accepted'),(5,5,36000,'Accepted'),(6,2,33000,'Accepted'),
(7,5,52000,'Accepted'),(8,2,28000,'Accepted'),(9,1,80000,'Accepted'),
(10,4,35000,'Accepted'),(11,1,40000,'Accepted'),(12,6,22000,'Accepted'),
(13,3,58000,'Accepted'),(14,2,30000,'Accepted'),(15,1,70000,'Accepted'),
(1,2,64000,'Rejected'),(2,6,44000,'Rejected'),(4,2,94000,'Rejected'),
(16,1,48000,'Pending'),(16,2,46000,'Pending'),(17,4,19000,'Pending'),
(17,6,18000,'Pending'),(18,3,68000,'Pending');

INSERT INTO contract (proposal_id, agreed_amount, status, paid_at) VALUES
(1,60000,'Completed','2026-01-30'),(2,42000,'Completed','2026-02-15'),
(3,48000,'Completed','2026-03-01'),(4,90000,'Completed','2026-03-28'),
(5,36000,'Completed','2026-04-05'),(6,33000,'Completed','2026-04-18'),
(7,52000,'Completed','2026-05-10'),(8,28000,'Completed','2026-05-25'),
(9,80000,'Completed','2026-06-20'),(10,35000,'Completed','2026-06-30'),
(11,40000,'Completed','2026-07-28'),(12,22000,'Cancelled',NULL),
(13,58000,'Active',NULL),(14,30000,'Active',NULL),(15,70000,'Offered',NULL);

-- Commission rate depends on earnings BEFORE each contract (BR4)
WITH history AS (
  SELECT c.contract_id,
         COALESCE(SUM(c.agreed_amount) OVER (PARTITION BY p.freelancer_id
           ORDER BY c.paid_at, c.contract_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING), 0) AS earned_before
  FROM contract c JOIN proposal p ON p.proposal_id = c.proposal_id
  WHERE c.status = 'Completed'
)
UPDATE c
SET commission_rate = CASE WHEN h.earned_before >= 200000 THEN 10
                           WHEN h.earned_before >= 50000 THEN 15
                           ELSE 20 END
FROM contract c JOIN history h ON c.contract_id = h.contract_id;

INSERT INTO review (contract_id, rating, comments) VALUES
(1,5,'Excellent work'),(2,4,'Good design'),(3,4,'Solid database'),(4,5,'Very accurate model'),
(5,3,'Slight delay'),(6,5,'Clear insights'),(7,4,'Well built'),(8,4,'On time'),
(9,5,'Outstanding'),(10,5,'Loved it');
GO