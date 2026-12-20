from decimal import Decimal


class Contract:
    def __init__(self, contract_id=0, proposal_id=0, agreed_amount=Decimal("0.00"), status="Offered", commission_rate=None, paid_at=None):
        self._contract_id = contract_id
        self._proposal_id = proposal_id
        self._agreed_amount = agreed_amount
        self._status = status
        self._commission_rate = commission_rate
        self._paid_at = paid_at

    @property
    def contract_id(self):
        return self._contract_id

    @contract_id.setter
    def contract_id(self, value):
        self._contract_id = value

    @property
    def proposal_id(self):
        return self._proposal_id

    @proposal_id.setter
    def proposal_id(self, value):
        self._proposal_id = value

    @property
    def agreed_amount(self):
        return self._agreed_amount

    @agreed_amount.setter
    def agreed_amount(self, value):
        self._agreed_amount = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        self._status = value

    @property
    def commission_rate(self):
        return self._commission_rate

    @commission_rate.setter
    def commission_rate(self, value):
        self._commission_rate = value

    @property
    def paid_at(self):
        return self._paid_at

    @paid_at.setter
    def paid_at(self, value):
        self._paid_at = value
