from decimal import Decimal


class Job:
    def __init__(self, job_id=0, client_id=0, title="", budget=Decimal("0.00"), posted_date=None):
        self._job_id = job_id
        self._client_id = client_id
        self._title = title
        self._budget = budget
        self._posted_date = posted_date

    @property
    def job_id(self):
        return self._job_id

    @job_id.setter
    def job_id(self, value):
        self._job_id = value

    @property
    def client_id(self):
        return self._client_id

    @client_id.setter
    def client_id(self, value):
        self._client_id = value

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = value

    @property
    def budget(self):
        return self._budget

    @budget.setter
    def budget(self, value):
        self._budget = value

    @property
    def posted_date(self):
        return self._posted_date

    @posted_date.setter
    def posted_date(self, value):
        self._posted_date = value
