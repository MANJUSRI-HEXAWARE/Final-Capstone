from decimal import Decimal


class Proposal:
    def __init__(self, proposal_id=0, job_id=0, freelancer_id=0, bid_amount=Decimal("0.00"), status="Pending"):
        self._proposal_id = proposal_id
        self._job_id = job_id
        self._freelancer_id = freelancer_id
        self._bid_amount = bid_amount
        self._status = status

    @property
    def proposal_id(self):
        return self._proposal_id

    @proposal_id.setter
    def proposal_id(self, value):
        self._proposal_id = value

    @property
    def job_id(self):
        return self._job_id

    @job_id.setter
    def job_id(self, value):
        self._job_id = value

    @property
    def freelancer_id(self):
        return self._freelancer_id

    @freelancer_id.setter
    def freelancer_id(self, value):
        self._freelancer_id = value

    @property
    def bid_amount(self):
        return self._bid_amount

    @bid_amount.setter
    def bid_amount(self, value):
        self._bid_amount = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        self._status = value
