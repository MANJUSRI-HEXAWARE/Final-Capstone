from datetime import datetime, timezone

from pymongo.errors import PyMongoError

from util.mongo_connection import MongoConnection


class ActivityLogDAO:
    def __init__(self):
        self._collection = MongoConnection.get_database()["activity_log"]

    def log(self, operation, record_id, performed_by, details):
        try:
            self._collection.insert_one({
                "operation": operation,
                "record_id": record_id,
                "performed_by": performed_by,
                "timestamp": datetime.now(timezone.utc),
                "details": details,
            })
        except PyMongoError as error:
            # The SQL work is already committed, so only warn
            print(f"Warning: activity log not saved ({error})")

    def find_recent(self, limit=10):
        return list(self._collection.find().sort("timestamp", -1).limit(limit))

    def find_by_record_id(self, record_id):
        return list(self._collection.find({"record_id": record_id}).sort("timestamp", 1))

    def find_by_date_range(self, start, end):
        query = {"timestamp": {"$gte": start, "$lte": end}}
        return list(self._collection.find(query).sort("timestamp", 1))

    def count_by_operation(self):
        pipeline = [
            {"$group": {"_id": "$operation", "total": {"$sum": 1}}},
            {"$sort": {"_id": 1}},
        ]
        return list(self._collection.aggregate(pipeline))