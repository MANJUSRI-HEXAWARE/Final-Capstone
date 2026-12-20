from datetime import datetime, timedelta, timezone
from decimal import Decimal

from dao.activity_log_dao import ActivityLogDAO
from dao.marketplace_service_impl import MarketplaceServiceImpl
from entity.client import Client
from entity.freelancer import Freelancer
from entity.job import Job
from entity.proposal import Proposal
from entity.review import Review
from exception.marketplace_exceptions import MarketplaceError
from util.db_connection import DBConnection


def refused(label, action, *args):
    try:
        action(*args)
        print(f"{label}: NOT refused (check the code)")
    except MarketplaceError as error:
        print(f"{label}: {type(error).__name__} - {error}")


def show_payment(contract_id, pay):
    print(f"Contract {contract_id} completed: amount {pay['amount']:.2f}, rate {pay['rate']}%, "
          f"commission {pay['commission']:.2f}, net {pay['net']:.2f}")


service = MarketplaceServiceImpl()
try:
    print("--- FR1: Register ---")
    client_id = service.register_client(Client(name="Ravi Teja", email="ravi@demo.com", company="DemoSoft"))
    print("Client registered with ID", client_id)
    freelancer_id = service.register_freelancer(
        Freelancer(name="Nisha Roy", email="nisha@demo.com", hourly_rate=Decimal("850")),
        ["Python", "SQL", "React"])
    print("Freelancer registered with ID", freelancer_id)
    service.add_freelancer_skill(freelancer_id, "Data Analysis")
    print("Skill added: Data Analysis")

    print("\n--- FR2: Post job ---")
    job_id = service.post_job(
        Job(client_id=client_id, title="Analytics dashboard", budget=Decimal("80000")), ["Python", "SQL"])
    print("Job posted with ID", job_id)

    print("\n--- FR3: Proposals and ranking ---")
    first = service.submit_proposal(
        Proposal(job_id=job_id, freelancer_id=freelancer_id, bid_amount=Decimal("70000")))
    second = service.submit_proposal(
        Proposal(job_id=job_id, freelancer_id=1, bid_amount=Decimal("78000")))
    print("Proposals submitted:", first, "and", second)
    for fid, name, score in service.rank_freelancers(job_id):
        print(f"  {fid}  {name:<14} {score}%")
    refused("BR2", service.submit_proposal,
            Proposal(job_id=job_id, freelancer_id=freelancer_id, bid_amount=Decimal("60000")))

    print("\n--- FR4: Accept, complete, pay ---")
    contract_id = service.accept_proposal(first)
    print("Contract created with ID", contract_id)
    for p in service.get_proposals(job_id):
        print(f"  Proposal {p.proposal_id}: {p.status}")
    refused("BR1", service.accept_proposal, second)
    refused("BR3", service.add_review, Review(contract_id=contract_id, rating=5, comments="Too early"))
    service.activate_contract(contract_id)
    show_payment(contract_id, service.complete_contract(contract_id))
    service.activate_contract(15)
    show_payment(15, service.complete_contract(15))

    print("\n--- FR5: Review ---")
    print("Review saved with ID",
          service.add_review(Review(contract_id=contract_id, rating=5, comments="Great work")))
    refused("BR3", service.add_review, Review(contract_id=contract_id, rating=4, comments="Again"))

    print("\n--- Errors and validation ---")
    refused("Not found", service.rank_freelancers, 999)
    refused("Validation", service.register_client, Client(name="", email="x@x.com", company="X"))

    print("\n--- R1: Top freelancers ---")
    for name, count, gross, net, rating in service.report_top_freelancers():
        print(f"  {name:<14} contracts={count} earned={gross:.2f} net={net:.2f} rating={rating:.2f}")
    total, filled, rate = service.report_job_fill_rate()
    print(f"\n--- R2: Job fill rate ---\n  total={total} filled={filled} rate={rate}%")
    print("\n--- R3: Skill demand vs supply ---")
    for skill, demand, supply in service.report_skill_demand_supply():
        print(f"  {skill:<18} demand={demand} supply={supply}")

    log = ActivityLogDAO()
    print("\n--- MongoDB: count per operation ---")
    for item in log.count_by_operation():
        print(f"  {item['_id']:<22} {item['total']}")
    print(f"\n--- MongoDB: record ID {contract_id} ---")
    for doc in log.find_by_record_id(contract_id):
        print(f"  {doc['operation']} by {doc['performed_by']} {doc['details']}")
    now = datetime.now(timezone.utc)
    print("\nEntries in the last 24 hours:", len(log.find_by_date_range(now - timedelta(days=1), now)))
finally:
    DBConnection.close_connection()