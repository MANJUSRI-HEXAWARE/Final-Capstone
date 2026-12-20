class Review:
    def __init__(self, review_id=0, contract_id=0, rating=0, comments=""):
        self._review_id = review_id
        self._contract_id = contract_id
        self._rating = rating
        self._comments = comments

    @property
    def review_id(self):
        return self._review_id

    @review_id.setter
    def review_id(self, value):
        self._review_id = value

    @property
    def contract_id(self):
        return self._contract_id

    @contract_id.setter
    def contract_id(self, value):
        self._contract_id = value

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, value):
        self._rating = value

    @property
    def comments(self):
        return self._comments

    @comments.setter
    def comments(self, value):
        self._comments = value
