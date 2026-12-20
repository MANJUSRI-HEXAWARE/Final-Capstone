import pyodbc

from util.property_util import PropertyUtil


class DBConnection:
    connection = None

    @staticmethod
    def get_connection():
        if DBConnection.connection is None:
            DBConnection.connection = pyodbc.connect(PropertyUtil.get_connection_string())
        return DBConnection.connection

    @staticmethod
    def close_connection():
        if DBConnection.connection is not None:
            DBConnection.connection.close()
            DBConnection.connection = None