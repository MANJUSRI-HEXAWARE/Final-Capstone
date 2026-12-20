class FreelancerSkill:
    def __init__(self, freelancer_id=0, skill_id=0):
        self._freelancer_id = freelancer_id
        self._skill_id = skill_id

    @property
    def freelancer_id(self):
        return self._freelancer_id

    @freelancer_id.setter
    def freelancer_id(self, value):
        self._freelancer_id = value

    @property
    def skill_id(self):
        return self._skill_id

    @skill_id.setter
    def skill_id(self, value):
        self._skill_id = value
