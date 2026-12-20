from pymongo import MongoClient

from util.property_util import PropertyUtil


class MongoConnection:
    client = None

    @staticmethod
    def get_database():
        uri, database = PropertyUtil.get_mongo_settings()
        if MongoConnection.client is None:
            MongoConnection.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        return MongoConnection.client[database]