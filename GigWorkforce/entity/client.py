class Client:
    def __init__(self, client_id=0, name="", email="", company=""):
        self._client_id = client_id
        self._name = name
        self._email = email
        self._company = company

    @property
    def client_id(self):
        return self._client_id

    @client_id.setter
    def client_id(self, value):
        self._client_id = value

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
    def company(self):
        return self._company

    @company.setter
    def company(self, value):
        self._company = value
