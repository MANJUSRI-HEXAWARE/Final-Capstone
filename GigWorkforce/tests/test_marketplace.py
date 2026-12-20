import re
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pyodbc

from dao import rules
from dao.activity_log_dao import ActivityLogDAO
from dao.marketplace_service_impl import MarketplaceServiceImpl
from entity.client import Client
from entity.proposal import Proposal
from entity.review import Review
from exception.marketplace_exceptions import (
    CommissionRuleError, DuplicateProposalError, InvalidInputError, InvalidStatusError,
    ProposalAlreadyAcceptedError, RecordNotFoundError, ReviewNotAllowedError)
from util.db_connection import DBConnection
from util.mongo_connection import MongoConnection
from util.property_util import PropertyUtil

ROOT = Path(__file__).resolve().parent.parent
TEST_DB = "GigWorkforceTestDB"
TEST_MONGO = "gig_workforce_test"
REAL_SETTINGS = PropertyUtil._read()


def test_settings():
    REAL_SETTINGS["sqlserver"]["database"] = TEST_DB
    REAL_SETTINGS["mongodb"]["database"] = TEST_MONGO
    return REAL_SETTINGS


def reset_database():
    """Rebuild the TEST database from the project's own SQL scripts."""
    text = PropertyUtil.get_connection_string().replace(f"DATABASE={TEST_DB};", "DATABASE=master;")
    connection = pyodbc.connect(text, autocommit=True)
    cursor = connection.cursor()
    cursor.execute("SET NOCOUNT ON")
    for file_name in ("schema.sql", "sample_data.sql"):
        script = (ROOT / "sql" / file_name).read_text(encoding="utf-8-sig")
        script = script.replace("GigWorkforceDB", TEST_DB)
        for batch in re.split(r"(?im)^\s*GO\s*$", script):
            if batch.strip():
                cursor.execute(batch)
                while cursor.nextset():   # surfaces errors from later statements
                    pass
    cursor.close()
    connection.close()


class MarketplaceTest(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(PropertyUtil, "_read", staticmethod(test_settings))
        patcher.start()
        self.addCleanup(patcher.stop)
        DBConnection.close_connection()
        if MongoConnection.client is not None:
            MongoConnection.client.close()
            MongoConnection.client = None
            reset_database()
        MongoConnection.get_database().client.drop_database(TEST_MONGO)
        self.service = MarketplaceServiceImpl()
        self.addCleanup(DBConnection.close_connection)

    def statuses(self, job_id):
        return {p.proposal_id: p.status for p in self.service.get_proposals(job_id)}

    # TC01 - BR1
    def test_tc01_accept_rejects_others(self):
        self.service.accept_proposal(19)
        self.assertEqual(self.statuses(16), {19: "Accepted", 20: "Rejected"})

    def test_tc01_second_accept_refused(self):
        self.service.accept_proposal(19)
        with self.assertRaises(ProposalAlreadyAcceptedError):
            self.service.accept_proposal(20)

    # TC02 - BR2
    def test_tc02_first_proposal_allowed(self):
        new_id = self.service.submit_proposal(Proposal(job_id=16, freelancer_id=3, bid_amount=Decimal("45000")))
        self.assertEqual(self.statuses(16)[new_id], "Pending")

    def test_tc02_second_proposal_refused(self):
        with self.assertRaises(DuplicateProposalError):
            self.service.submit_proposal(Proposal(job_id=16, freelancer_id=1, bid_amount=Decimal("45000")))

    # TC03 - BR3
    def test_tc03_review_after_completion(self):
        self.assertGreater(self.service.add_review(Review(contract_id=11, rating=5, comments="Good")), 0)

    def test_tc03_review_before_completion_refused(self):
        with self.assertRaises(ReviewNotAllowedError):
            self.service.add_review(Review(contract_id=13, rating=5, comments="Early"))

    def test_tc03_second_review_refused(self):
        with self.assertRaises(ReviewNotAllowedError):
            self.service.add_review(Review(contract_id=1, rating=5, comments="Again"))

    # TC04 - BR4
    def test_tc04_commission_tiers(self):
        for earned, rate in (("0", 20), ("49999.99", 20), ("50000", 15), ("200000", 10)):
            self.assertEqual(rules.commission_rate(Decimal(earned)), rate)

    def test_tc04_negative_earnings_refused(self):
        with self.assertRaises(CommissionRuleError):
            rules.commission_rate(Decimal("-1"))

    # TC05 - lifecycle and calculation
    def test_tc05_offered_to_completed_top_tier(self):
        self.service.activate_contract(15)
        pay = self.service.complete_contract(15)
        self.assertEqual((pay["rate"], pay["commission"], pay["net"]), (10, 7000, 63000))

    def test_tc05_first_tier_payment(self):
        pay = self.service.complete_contract(13)
        self.assertEqual((pay["rate"], pay["commission"], pay["net"]), (20, 11600, 46400))

    def test_tc05_cancelled_cannot_be_activated(self):
        self.service.cancel_contract(14)
        with self.assertRaises(InvalidStatusError):
            self.service.activate_contract(14)

    def test_tc05_skill_match_score(self):
        self.assertEqual(rules.skill_match_score(1, 2), Decimal("50.00"))
        self.assertEqual(rules.skill_match_score(2, 3), Decimal("66.67"))

    # TC06 - reports
    def test_tc06_r1_top_freelancers(self):
        rows = self.service.report_top_freelancers()
        self.assertEqual([row[0] for row in rows],
                         ["Arjun Kumar", "Rahul Verma", "Meera Das", "Divya Menon", "Karthik Iyer"])
        self.assertEqual(rows[0][2], 270000)

    def test_tc06_r2_fill_rate(self):
        self.assertEqual(self.service.report_job_fill_rate(), (18, 14, Decimal("77.78")))

    def test_tc06_r3_skill_demand(self):
        rows = self.service.report_skill_demand_supply()
        self.assertEqual(rows[0], ("Python", 8, 3))
        self.assertEqual(rows[-1], ("Data Analysis", 2, 2))

    # TC07 - not found
    def test_tc07_unknown_job(self):
        with self.assertRaises(RecordNotFoundError):
            self.service.rank_freelancers(999)

    def test_tc07_unknown_contract(self):
        with self.assertRaises(RecordNotFoundError):
            self.service.activate_contract(999)

    # TC08 - validation
    def test_tc08_empty_name(self):
        with self.assertRaises(InvalidInputError):
            self.service.register_client(Client(name=" ", email="a@b.com", company="X"))

    def test_tc08_negative_bid(self):
        with self.assertRaises(InvalidInputError):
            self.service.submit_proposal(Proposal(job_id=16, freelancer_id=3, bid_amount=Decimal("-5")))

    def test_tc08_rating_out_of_range(self):
        with self.assertRaises(InvalidInputError):
            self.service.add_review(Review(contract_id=11, rating=6, comments="Bad input"))

    # MongoDB activity log
    def test_activity_log_is_written_and_counted(self):
        self.service.activate_contract(15)
        log = ActivityLogDAO()
        self.assertEqual(log.find_by_record_id(15)[0]["operation"], "ACTIVATE_CONTRACT")
        self.assertEqual(log.count_by_operation(), [{"_id": "ACTIVATE_CONTRACT", "total": 1}])


if __name__ == "__main__":
    unittest.main()