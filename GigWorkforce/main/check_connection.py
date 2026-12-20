from util.db_connection import DBConnection
from util.mongo_connection import MongoConnection

try:
    cursor = DBConnection.get_connection().cursor()
    total = cursor.execute("SELECT COUNT(*) FROM freelancer").fetchone()[0]
    cursor.close()
    print(f"SQL Server connected. Freelancers in database: {total}")
except Exception as error:
    print(f"SQL Server connection failed: {error}")

try:
    database = MongoConnection.get_database()
    database.command("ping")
    print(f"MongoDB connected. Database: {database.name}")
except Exception as error:
    print(f"MongoDB connection failed: {error}")
finally:
    DBConnection.close_connection()