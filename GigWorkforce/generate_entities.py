from pathlib import Path

# file name: (class name, {attribute: default value})
ENTITIES = {
    "client": ("Client", {"client_id": 0, "name": '""', "email": '""', "company": '""'}),
    "freelancer": ("Freelancer", {"freelancer_id": 0, "name": '""', "email": '""', "hourly_rate": 'Decimal("0.00")'}),
    "skill": ("Skill", {"skill_id": 0, "skill_name": '""'}),
    "freelancer_skill": ("FreelancerSkill", {"freelancer_id": 0, "skill_id": 0}),
    "job": ("Job", {"job_id": 0, "client_id": 0, "title": '""', "budget": 'Decimal("0.00")', "posted_date": None}),
    "job_skill": ("JobSkill", {"job_id": 0, "skill_id": 0}),
    "proposal": ("Proposal", {"proposal_id": 0, "job_id": 0, "freelancer_id": 0, "bid_amount": 'Decimal("0.00")', "status": '"Pending"'}),
    "contract": ("Contract", {"contract_id": 0, "proposal_id": 0, "agreed_amount": 'Decimal("0.00")', "status": '"Offered"', "commission_rate": None, "paid_at": None}),
    "review": ("Review", {"review_id": 0, "contract_id": 0, "rating": 0, "comments": '""'}),
}

for file_name, (class_name, fields) in ENTITIES.items():
    code = []
    if any("Decimal" in str(v) for v in fields.values()):
        code += ["from decimal import Decimal", "", ""]
    args = ", ".join(f"{n}={d}" for n, d in fields.items())
    code += [f"class {class_name}:", f"    def __init__(self, {args}):"]
    code += [f"        self._{n} = {n}" for n in fields]
    for n in fields:
        code += ["", "    @property", f"    def {n}(self):", f"        return self._{n}",
                 "", f"    @{n}.setter", f"    def {n}(self, value):", f"        self._{n} = value"]
    Path("entity", f"{file_name}.py").write_text("\n".join(code) + "\n", encoding="utf-8")

print("Entity classes created:", len(ENTITIES))