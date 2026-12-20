class Skill:
    def __init__(self, skill_id=0, skill_name=""):
        self._skill_id = skill_id
        self._skill_name = skill_name

    @property
    def skill_id(self):
        return self._skill_id

    @skill_id.setter
    def skill_id(self, value):
        self._skill_id = value

    @property
    def skill_name(self):
        return self._skill_name

    @skill_name.setter
    def skill_name(self, value):
        self._skill_name = value
