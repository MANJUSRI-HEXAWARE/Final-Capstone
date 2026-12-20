from configparser import ConfigParser
from pathlib import Path

CONFIG_FILE = Path(__file__).resolve().parent.parent / "db.properties"


class PropertyUtil:
    @staticmethod
    def _read():
        config = ConfigParser(interpolation=None)
        if not config.read(CONFIG_FILE, encoding="utf-8"):
            raise FileNotFoundError(f"Settings file not found: {CONFIG_FILE}")
        return config

    @staticmethod
    def get_connection_string():
        sql = PropertyUtil._read()["sqlserver"]
        server = sql["host"]
        if sql.get("port"):
            server += f",{sql['port']}"
        text = (f"DRIVER={{{sql['driver']}}};SERVER={server};"
                f"DATABASE={sql['database']};TrustServerCertificate=yes;")
        if sql.get("username"):
            return text + f"UID={sql['username']};PWD={sql['password']};"
        return text + "Trusted_Connection=yes;"   # Windows authentication

    @staticmethod
    def get_mongo_settings():
        mongo = PropertyUtil._read()["mongodb"]
        return mongo["uri"], mongo["database"]