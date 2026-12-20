from decimal import Decimal


class Freelancer:
    def __init__(self, freelancer_id=0, name="", email="", hourly_rate=Decimal("0.00")):
        self._freelancer_id = freelancer_id
        self._name = name
        self._email = email
        self._hourly_rate = hourly_rate

    @property
    def freelancer_id(self):
        return self._freelancer_id

    @freelancer_id.setter
    def freelancer_id(self, value):
        self._freelancer_id = value

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = value

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        self._email = value

    @property
    def hourly_rate(self):
        return self._hourly_rate

    @hourly_rate.setter
    def hourly_rate(self, value):
        self._hourly_rate = value
