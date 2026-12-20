from datetime import datetime, time, timezone

import pyodbc
from pymongo.errors import PyMongoError

from dao.activity_log_dao import ActivityLogDAO
from dao.marketplace_service_impl import MarketplaceServiceImpl
from entity.client import Client
from entity.freelancer import Freelancer
from entity.job import Job
from entity.proposal import Proposal
from entity.review import Review
from exception.marketplace_exceptions import InvalidInputError, MarketplaceError
from main.input_helper import (read_amount, read_date, read_email, read_int,
                               read_skills, read_text)
from util.db_connection import DBConnection

MENU = """
===== GIG WORKFORCE MARKETPLACE =====
 1. Register client          11. Complete contract and pay
 2. Register freelancer      12. Cancel contract
 3. Add freelancer skill     13. Add review
 4. Post job                 14. R1: Top freelancers
 5. Submit proposal          15. R2: Job fill rate
 6. Rank freelancers         16. R3: Skill demand vs supply
 7. Suggest best five        17. Activity log and counts
 8. View job proposals       18. Log by record ID
 9. Accept proposal          19. Log by date range
10. Activate contract        20. List records
 0. Exit"""


class MainModule:
    def __init__(self):
        self.service = MarketplaceServiceImpl()
        self.log = ActivityLogDAO()
        self.actions = {
            "1": self.register_client, "2": self.register_freelancer, "3": self.add_skill,
            "4": self.post_job, "5": self.submit_proposal, "6": self.rank,
            "7": self.suggest, "8": self.view_proposals, "9": self.accept,
            "10": self.activate, "11": self.complete, "12": self.cancel,
            "13": self.add_review, "14": self.top_freelancers, "15": self.fill_rate,
            "16": self.skill_report, "17": self.activity_summary,
            "18": self.log_by_id, "19": self.log_by_date, "20": self.list_records,
        }

    # FR1
    def register_client(self):
        client = Client(name=read_text("Name: "), email=read_email("Email: "),
                        company=read_text("Company: "))
        print("Client registered with ID", self.service.register_client(client))

    def register_freelancer(self):
        freelancer = Freelancer(name=read_text("Name: "), email=read_email("Email: "),
                                hourly_rate=read_amount("Hourly rate: "))
        skills = read_skills("Skills (comma separated): ")
        print("Freelancer registered with ID", self.service.register_freelancer(freelancer, skills))

    def add_skill(self):
        self.service.add_freelancer_skill(read_int("Freelancer ID: "), read_text("Skill: ", 50))
        print("Skill added")

    # FR2
    def post_job(self):
        job = Job(client_id=read_int("Client ID: "), title=read_text("Job title: ", 150),
                  budget=read_amount("Budget: "))
        skills = read_skills("Required skills (comma separated): ")
        print("Job posted with ID", self.service.post_job(job, skills))

    # FR3
    def submit_proposal(self):
        proposal = Proposal(job_id=read_int("Job ID: "), freelancer_id=read_int("Freelancer ID: "),
                            bid_amount=read_amount("Bid amount: "))
        print("Proposal submitted with ID", self.service.submit_proposal(proposal))

    @staticmethod
    def _show_ranking(rows):
        if not rows:
            print("No freelancer has any of the required skills")
        for position, (freelancer_id, name, score) in enumerate(rows, 1):
            print(f"{position}. {name} (ID {freelancer_id}) - match {score}%")

    def rank(self):
        self._show_ranking(self.service.rank_freelancers(read_int("Job ID: ")))

    def suggest(self):
        self._show_ranking(self.service.suggest_best_freelancers(read_int("Job ID: ")))

    def view_proposals(self):
        proposals = self.service.get_proposals(read_int("Job ID: "))
        if not proposals:
            print("No proposals yet")
        for p in proposals:
            print(f"Proposal {p.proposal_id}: freelancer {p.freelancer_id}, "
                  f"bid {p.bid_amount:.2f}, {p.status}")

    # FR4
    def accept(self):
        contract_id = self.service.accept_proposal(read_int("Proposal ID: "))
        print(f"Accepted. Contract {contract_id} is Offered; other proposals are Rejected")

    def activate(self):
        self.service.activate_contract(read_int("Contract ID: "))
        print("Contract is now Active")

    def complete(self):
        pay = self.service.complete_contract(read_int("Contract ID: "))
        print(f"Contract Completed. Amount {pay['amount']:.2f} | Rate {pay['rate']}% | "
              f"Commission {pay['commission']:.2f} | Freelancer gets {pay['net']:.2f}")

    def cancel(self):
        self.service.cancel_contract(read_int("Contract ID: "))
        print("Contract is now Cancelled")

    # FR5
    def add_review(self):
        review = Review(contract_id=read_int("Contract ID: "), rating=read_int("Rating (1-5): "),
                        comments=read_text("Comments: ", 500))
        print("Review saved with ID", self.service.add_review(review))

    # Reports
    def top_freelancers(self):
        print(f"{'Name':<20}{'Done':>5}{'Earned':>14}{'Net':>14}{'Rating':>8}")
        for name, done, earned, net, rating in self.service.report_top_freelancers():
            stars = "-" if rating is None else f"{rating:.2f}"
            print(f"{name:<20}{done:>5}{earned:>14.2f}{net:>14.2f}{stars:>8}")

    def fill_rate(self):
        total, filled, rate = self.service.report_job_fill_rate()
        print(f"Total jobs: {total} | Filled: {filled} | Fill rate: {rate}%")

    def skill_report(self):
        print(f"{'Skill':<22}{'Demand':>8}{'Supply':>8}")
        for skill, demand, supply in self.service.report_skill_demand_supply():
            print(f"{skill:<22}{demand:>8}{supply:>8}")

    # MongoDB activity log
    @staticmethod
    def _show_logs(documents):
        if not documents:
            print("No log entries found")
        for doc in documents:
            when = doc["timestamp"].replace(tzinfo=timezone.utc).astimezone()
            print(f"{when:%Y-%m-%d %H:%M:%S} | {doc['operation']} | ID {doc['record_id']} | "
                  f"{doc['performed_by']} | {doc['details']}")

    def activity_summary(self):
        print("Latest 10 entries:")
        self._show_logs(self.log.find_recent())
        print("\nCount per operation:")
        for item in self.log.count_by_operation():
            print(f"  {item['_id']:<22}{item['total']:>4}")

    def log_by_id(self):
        self._show_logs(self.log.find_by_record_id(read_int("Record ID: ")))

    def log_by_date(self):
        start = read_date("From date (YYYY-MM-DD): ")
        end = read_date("To date (YYYY-MM-DD): ")
        if end < start:
            raise InvalidInputError("The end date is before the start date")
        first = datetime.combine(start, time.min).astimezone(timezone.utc)
        last = datetime.combine(end, time.max).astimezone(timezone.utc)
        self._show_logs(self.log.find_by_date_range(first, last))

    def list_records(self):
        kind = read_text("clients / freelancers / jobs / contracts: ").lower()
        for row in self.service.list_records(kind):
            print(" | ".join(str(value) for value in row))

    def run(self):
        while True:
            try:
                print(MENU)
                choice = input("Enter choice: ").strip()
                if choice == "0":
                    break
                if choice not in self.actions:
                    print("Invalid choice. Enter a number from 0 to 20")
                    continue
                self.actions[choice]()
            except MarketplaceError as error:
                print(f"Error: {error}")
            except pyodbc.Error as error:
                print(f"Database error: {error}")
            except PyMongoError:
                print("MongoDB is not reachable. Start the MongoDB service")
            except (KeyboardInterrupt, EOFError):
                print()
                break
            except Exception as error:
                print(f"Unexpected error: {error}")

    @staticmethod
    def main():
        try:
            MainModule().run()
        except Exception as error:
            print(f"Could not start the application: {error}")
        finally:
            DBConnection.close_connection()
            print("Goodbye")


if __name__ == "__main__":
    MainModule.main()