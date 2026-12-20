class JobSkill:
    def __init__(self, job_id=0, skill_id=0):
        self._job_id = job_id
        self._skill_id = skill_id

    @property
    def job_id(self):
        return self._job_id

    @job_id.setter
    def job_id(self, value):
        self._job_id = value

    @property
    def skill_id(self):
        return self._skill_id

    @skill_id.setter
    def skill_id(self, value):
        self._skill_id = value
