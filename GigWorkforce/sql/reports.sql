USE GigWorkforceDB;
GO
-- R1: top freelancers by earnings and rating
SELECT TOP 5 name, completed_contracts, lifetime_earnings, net_earnings, avg_rating
FROM vw_freelancer_summary
ORDER BY lifetime_earnings DESC, avg_rating DESC;

-- R2: job fill rate
SELECT COUNT(*) AS total_jobs,
       COUNT(x.job_id) AS filled_jobs,
       CAST(COUNT(x.job_id) * 100.0 / NULLIF(COUNT(*), 0) AS DECIMAL(5,2)) AS fill_rate_percent
FROM job j
LEFT JOIN (SELECT p.job_id FROM proposal p
           JOIN contract c ON c.proposal_id = p.proposal_id
           WHERE c.status <> 'Cancelled') x ON x.job_id = j.job_id;

-- R3: skill demand vs supply
SELECT s.skill_name,
       COUNT(DISTINCT js.job_id) AS demand,
       COUNT(DISTINCT fs.freelancer_id) AS supply,
       COUNT(DISTINCT js.job_id) - COUNT(DISTINCT fs.freelancer_id) AS gap
FROM skill s
LEFT JOIN job_skill js ON js.skill_id = s.skill_id
LEFT JOIN freelancer_skill fs ON fs.skill_id = s.skill_id
GROUP BY s.skill_id, s.skill_name
ORDER BY gap DESC, s.skill_name;