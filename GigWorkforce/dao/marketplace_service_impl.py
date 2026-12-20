from contextlib import contextmanager
from datetime import date
from decimal import Decimal

import pyodbc

from dao import rules
from dao.activity_log_dao import ActivityLogDAO
from dao.marketplace_service import MarketplaceService
from entity.proposal import Proposal
from exception.marketplace_exceptions import (
    DuplicateProposalError, DuplicateRecordError, InvalidInputError,
    InvalidStatusError, ProposalAlreadyAcceptedError, RecordNotFoundError,
    ReviewNotAllowedError)
from util.db_connection import DBConnection


class MarketplaceServiceImpl(MarketplaceService):
    _connection = None

    def __init__(self):
        MarketplaceServiceImpl._connection = DBConnection.get_connection()
        self._log = ActivityLogDAO()

    # ---------- helpers ----------
    @contextmanager
    def _transaction(self):
        """Commit if everything works, otherwise roll back. Always close the cursor."""
        cursor = self._connection.cursor()
        try:
            yield cursor
            self._connection.commit()
        except pyodbc.IntegrityError as error:
            self._connection.rollback()
            raise DuplicateRecordError("Duplicate or invalid data (is the email already used?)") from error
        except Exception:
            self._connection.rollback()
            raise
        finally:
            cursor.close()

    @staticmethod
    def _require_text(*values):
        if any(not str(value).strip() for value in values):
            raise InvalidInputError("Values cannot be empty")

    @staticmethod
    def _require_positive(value):
        if value <= 0:
            raise InvalidInputError("Amount must be greater than zero")

    @staticmethod
    def _fetch_required(cursor, query, record_id, label):
        row = cursor.execute(query, record_id).fetchone()
        if row is None:
            raise RecordNotFoundError(f"{label} {record_id} not found")
        return row

    def _link_skill(self, cursor, table, owner_column, owner_id, skill_name):
        # table and owner_column are fixed names from this class, never user input
        self._require_text(skill_name)
        name = skill_name.strip()
        row = cursor.execute("SELECT skill_id FROM skill WHERE LOWER(skill_name) = LOWER(?)", name).fetchone()
        if row is None:
            row = cursor.execute(
                "INSERT INTO skill (skill_name) OUTPUT INSERTED.skill_id VALUES (?)", name).fetchone()
        cursor.execute(f"INSERT INTO {table} ({owner_column}, skill_id) VALUES (?, ?)", owner_id, row[0])

    # ---------- FR1 ----------
    def register_client(self, client):
        self._require_text(client.name, client.email, client.company)
        with self._transaction() as cursor:
            client.client_id = cursor.execute(
                "INSERT INTO client (name, email, company) OUTPUT INSERTED.client_id VALUES (?, ?, ?)",
                client.name, client.email, client.company).fetchone()[0]
        self._log.log("REGISTER_CLIENT", client.client_id, "admin", {"name": client.name})
        return client.client_id

    def register_freelancer(self, freelancer, skill_names):
        self._require_text(freelancer.name, freelancer.email)
        self._require_positive(freelancer.hourly_rate)
        if not skill_names:
            raise InvalidInputError("Enter at least one skill")
        with self._transaction() as cursor:
            freelancer.freelancer_id = cursor.execute(
                "INSERT INTO freelancer (name, email, hourly_rate) OUTPUT INSERTED.freelancer_id VALUES (?, ?, ?)",
                freelancer.name, freelancer.email, freelancer.hourly_rate).fetchone()[0]
            for skill_name in skill_names:
                self._link_skill(cursor, "freelancer_skill", "freelancer_id",
                                 freelancer.freelancer_id, skill_name)
        self._log.log("REGISTER_FREELANCER", freelancer.freelancer_id, "admin", {"skills": skill_names})
        return freelancer.freelancer_id

    def add_freelancer_skill(self, freelancer_id, skill_name):
        with self._transaction() as cursor:
            self._fetch_required(cursor, "SELECT freelancer_id FROM freelancer WHERE freelancer_id = ?",
                                 freelancer_id, "Freelancer")
            self._link_skill(cursor, "freelancer_skill", "freelancer_id", freelancer_id, skill_name)
        self._log.log("ADD_FREELANCER_SKILL", freelancer_id, f"freelancer:{freelancer_id}",
                      {"skill": skill_name})

    # ---------- FR2 ----------
    def post_job(self, job, skill_names):
        self._require_text(job.title)
        self._require_positive(job.budget)
        if not skill_names:
            raise InvalidInputError("A job needs at least one skill")
        job.posted_date = job.posted_date or date.today()
        with self._transaction() as cursor:
            self._fetch_required(cursor, "SELECT client_id FROM client WHERE client_id = ?",
                                 job.client_id, "Client")
            job.job_id = cursor.execute(
                "INSERT INTO job (client_id, title, budget, posted_date) OUTPUT INSERTED.job_id VALUES (?, ?, ?, ?)",
                job.client_id, job.title, job.budget, job.posted_date).fetchone()[0]
            for skill_name in skill_names:
                self._link_skill(cursor, "job_skill", "job_id", job.job_id, skill_name)
        self._log.log("POST_JOB", job.job_id, f"client:{job.client_id}", {"title": job.title})
        return job.job_id

    # ---------- FR3 ----------
    def submit_proposal(self, proposal):
        self._require_positive(proposal.bid_amount)
        with self._transaction() as cursor:
            self._fetch_required(cursor, "SELECT job_id FROM job WHERE job_id = ?", proposal.job_id, "Job")
            self._fetch_required(cursor, "SELECT freelancer_id FROM freelancer WHERE freelancer_id = ?",
                                 proposal.freelancer_id, "Freelancer")
            if cursor.execute("SELECT 1 FROM proposal WHERE job_id = ? AND freelancer_id = ?",
                              proposal.job_id, proposal.freelancer_id).fetchone():
                raise DuplicateProposalError("This freelancer already submitted a proposal for this job")
            if cursor.execute("SELECT 1 FROM proposal WHERE job_id = ? AND status = 'Accepted'",
                              proposal.job_id).fetchone():
                raise ProposalAlreadyAcceptedError("This job already has an accepted proposal")
            proposal.proposal_id = cursor.execute(
                "INSERT INTO proposal (job_id, freelancer_id, bid_amount) OUTPUT INSERTED.proposal_id VALUES (?, ?, ?)",
                proposal.job_id, proposal.freelancer_id, proposal.bid_amount).fetchone()[0]
        self._log.log("SUBMIT_PROPOSAL", proposal.proposal_id, f"freelancer:{proposal.freelancer_id}",
                      {"job_id": proposal.job_id, "bid": str(proposal.bid_amount)})
        return proposal.proposal_id

    def rank_freelancers(self, job_id):
        with self._transaction() as cursor:
            self._fetch_required(cursor, "SELECT job_id FROM job WHERE job_id = ?", job_id, "Job")
            required = cursor.execute("SELECT COUNT(*) FROM job_skill WHERE job_id = ?", job_id).fetchone()[0]
            rows = cursor.execute(
                """SELECT f.freelancer_id, f.name, COUNT(*)
                   FROM job_skill js
                   JOIN freelancer_skill fs ON fs.skill_id = js.skill_id
                   JOIN freelancer f ON f.freelancer_id = fs.freelancer_id
                   WHERE js.job_id = ?
                   GROUP BY f.freelancer_id, f.name""", job_id).fetchall()
        ranked = [(row[0], row[1], rules.skill_match_score(row[2], required)) for row in rows]
        return sorted(ranked, key=lambda item: (-item[2], item[1]))

    def get_proposals(self, job_id):
        with self._transaction() as cursor:
            self._fetch_required(cursor, "SELECT job_id FROM job WHERE job_id = ?", job_id, "Job")
            rows = cursor.execute(
                """SELECT proposal_id, job_id, freelancer_id, bid_amount, status
                   FROM proposal WHERE job_id = ? ORDER BY proposal_id""", job_id).fetchall()
        return [Proposal(*row) for row in rows]

    # ---------- FR4 ----------
    def accept_proposal(self, proposal_id):
        """One transaction: accept one, reject the others, create the contract."""
        with self._transaction() as cursor:
            row = self._fetch_required(
                cursor, "SELECT job_id, bid_amount FROM proposal WHERE proposal_id = ?",
                proposal_id, "Proposal")
            job_id, bid = row[0], row[1]
            if cursor.execute("SELECT 1 FROM proposal WHERE job_id = ? AND status = 'Accepted'",
                              job_id).fetchone():
                raise ProposalAlreadyAcceptedError(f"Job {job_id} already has an accepted proposal")
            cursor.execute("UPDATE proposal SET status = 'Rejected' WHERE job_id = ? AND proposal_id <> ?",
                           job_id, proposal_id)
            cursor.execute("UPDATE proposal SET status = 'Accepted' WHERE proposal_id = ?", proposal_id)
            contract_id = cursor.execute(
                "INSERT INTO contract (proposal_id, agreed_amount) OUTPUT INSERTED.contract_id VALUES (?, ?)",
                proposal_id, bid).fetchone()[0]
        self._log.log("ACCEPT_PROPOSAL", proposal_id, "client", {"contract_id": contract_id})
        return contract_id

    def _change_status(self, cursor, contract_id, allowed, new_status):
        status = self._fetch_required(cursor, "SELECT status FROM contract WHERE contract_id = ?",
                                      contract_id, "Contract")[0]
        if status not in allowed:
            raise InvalidStatusError(f"Contract {contract_id} is {status}; it cannot become {new_status}")
        cursor.execute("UPDATE contract SET status = ? WHERE contract_id = ?", new_status, contract_id)

    def activate_contract(self, contract_id):
        with self._transaction() as cursor:
            self._change_status(cursor, contract_id, ("Offered",), "Active")
        self._log.log("ACTIVATE_CONTRACT", contract_id, "freelancer", {"status": "Active"})

    def cancel_contract(self, contract_id):
        with self._transaction() as cursor:
            self._change_status(cursor, contract_id, ("Offered", "Active"), "Cancelled")
        self._log.log("CANCEL_CONTRACT", contract_id, "admin", {"status": "Cancelled"})

    def complete_contract(self, contract_id):
        """Complete the contract and record the payment with commission."""
        with self._transaction() as cursor:
            self._change_status(cursor, contract_id, ("Active",), "Completed")
            row = cursor.execute(
                """SELECT p.freelancer_id, c.agreed_amount FROM contract c
                   JOIN proposal p ON p.proposal_id = c.proposal_id
                   WHERE c.contract_id = ?""", contract_id).fetchone()
            freelancer_id, amount = row[0], Decimal(str(row[1]))
            earned = cursor.execute(
                """SELECT COALESCE(SUM(c.agreed_amount), 0) FROM contract c
                   JOIN proposal p ON p.proposal_id = c.proposal_id
                   WHERE p.freelancer_id = ? AND c.status = 'Completed' AND c.contract_id <> ?""",
                freelancer_id, contract_id).fetchone()[0]
            rate = rules.commission_rate(Decimal(str(earned)))
            cursor.execute("UPDATE contract SET commission_rate = ?, paid_at = ? WHERE contract_id = ?",
                           rate, date.today(), contract_id)
        commission = rules.commission_amount(amount, rate)
        payment = {"amount": amount, "rate": rate, "commission": commission, "net": amount - commission}
        self._log.log("COMPLETE_CONTRACT", contract_id, "admin",
                      {key: str(value) for key, value in payment.items()})
        return payment

    # ---------- FR5 ----------
    def add_review(self, review):
        self._require_text(review.comments)
        if not 1 <= review.rating <= 5:
            raise InvalidInputError("Rating must be from 1 to 5")
        with self._transaction() as cursor:
            status = self._fetch_required(cursor, "SELECT status FROM contract WHERE contract_id = ?",
                                          review.contract_id, "Contract")[0]
            if status != "Completed":
                raise ReviewNotAllowedError(f"Review refused: contract is {status}, not Completed")
            if cursor.execute("SELECT 1 FROM review WHERE contract_id = ?", review.contract_id).fetchone():
                raise ReviewNotAllowedError("Review refused: this contract already has a review")
            review.review_id = cursor.execute(
                "INSERT INTO review (contract_id, rating, comments) OUTPUT INSERTED.review_id VALUES (?, ?, ?)",
                review.contract_id, review.rating, review.comments).fetchone()[0]
        self._log.log("ADD_REVIEW", review.review_id, "client",
                      {"contract_id": review.contract_id, "rating": review.rating})
        return review.review_id

    # ---------- Reports ----------
    def _query(self, sql):
        with self._transaction() as cursor:
            return [tuple(row) for row in cursor.execute(sql).fetchall()]

    def report_top_freelancers(self):
        return self._query(
            """SELECT TOP 5 name, completed_contracts, lifetime_earnings, net_earnings, avg_rating
               FROM vw_freelancer_summary
               ORDER BY lifetime_earnings DESC, avg_rating DESC""")

    def report_job_fill_rate(self):
        total, filled = self._query(
            """SELECT COUNT(*), COUNT(x.job_id) FROM job j
               LEFT JOIN (SELECT p.job_id FROM proposal p
                          JOIN contract c ON c.proposal_id = p.proposal_id
                          WHERE c.status <> 'Cancelled') x ON x.job_id = j.job_id""")[0]
        return total, filled, rules.percentage(filled, total)

    def report_skill_demand_supply(self):
        return self._query(
            """SELECT s.skill_name, COUNT(DISTINCT js.job_id), COUNT(DISTINCT fs.freelancer_id)
               FROM skill s
               LEFT JOIN job_skill js ON js.skill_id = s.skill_id
               LEFT JOIN freelancer_skill fs ON fs.skill_id = s.skill_id
               GROUP BY s.skill_id, s.skill_name
               ORDER BY COUNT(DISTINCT js.job_id) - COUNT(DISTINCT fs.freelancer_id) DESC, s.skill_name""")

               
    # ---------- Lookups and optional extra ----------
    def suggest_best_freelancers(self, job_id):
        return self.rank_freelancers(job_id)[:5]

    def list_records(self, kind):
        queries = {
            "clients": "SELECT client_id, name, company FROM client ORDER BY client_id",
            "freelancers": """SELECT f.freelancer_id, f.name, STRING_AGG(s.skill_name, ', ')
                              FROM freelancer f
                              LEFT JOIN freelancer_skill fs ON fs.freelancer_id = f.freelancer_id
                              LEFT JOIN skill s ON s.skill_id = fs.skill_id
                              GROUP BY f.freelancer_id, f.name ORDER BY f.freelancer_id""",
            "jobs": "SELECT job_id, title, budget FROM job ORDER BY job_id",
            "contracts": "SELECT contract_id, proposal_id, agreed_amount, status FROM contract ORDER BY contract_id",
        }
        if kind not in queries:
            raise InvalidInputError("Choose clients, freelancers, jobs or contracts")
        return self._query(queries[kind])