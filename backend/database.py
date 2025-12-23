from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from config import Config

class Database:
    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance

    def connect(self):
        """Establish connection to MongoDB Atlas"""
        try:
            self._client = MongoClient(Config.MONGODB_URI)
            # Test the connection
            self._client.admin.command('ping')
            self._db = self._client.get_database()
            print("✅ Successfully connected to MongoDB Atlas!")
            self._setup_collections()
            return self._db
        except ConnectionFailure as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            raise

    def _setup_collections(self):
        """Setup collections and indexes"""
        # Create indexes for better query performance
        self._db.users.create_index("user_id", unique=True)
        self._db.users.create_index("email", unique=True)
        self._db.transactions.create_index("sender_id")
        self._db.transactions.create_index("receiver_id")
        self._db.transactions.create_index("timestamp")
        self._db.audit_logs.create_index("transaction_id")
        self._db.audit_logs.create_index("timestamp")

    def get_database(self):
        """Get database instance"""
        if self._db is None:
            self.connect()
        return self._db

    def get_client(self):
        """Get MongoDB client for transactions"""
        if self._client is None:
            self.connect()
        return self._client

    def close(self):
        """Close database connection"""
        if self._client:
            self._client.close()
            print("MongoDB connection closed")

# Singleton instance
db_instance = Database()
