from datetime import datetime
from bson import ObjectId
import bcrypt

class User:
    """User model for managing user accounts"""
    
    @staticmethod
    def create(db, user_id, email, name, initial_balance=1000.0, password="password123"):
        """Create a new user with initial balance"""
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user = {
            "user_id": user_id,
            "email": email,
            "name": name,
            "balance": float(initial_balance),
            "password": hashed_password,
            "created_at": datetime.utcnow()
        }
        
        result = db.users.insert_one(user)
        user['_id'] = result.inserted_id
        return user

    @staticmethod
    def get_by_user_id(db, user_id):
        """Get user by user_id"""
        return db.users.find_one({"user_id": user_id})

    @staticmethod
    def get_by_email(db, email):
        """Get user by email"""
        return db.users.find_one({"email": email})

    @staticmethod
    def verify_password(stored_password, provided_password):
        """Verify password hash"""
        return bcrypt.checkpw(provided_password.encode('utf-8'), stored_password)

    @staticmethod
    def update_balance(db, user_id, new_balance, session=None):
        """Update user balance"""
        return db.users.update_one(
            {"user_id": user_id},
            {"$set": {"balance": float(new_balance)}},
            session=session
        )

    @staticmethod
    def get_balance(db, user_id):
        """Get user balance"""
        user = db.users.find_one({"user_id": user_id}, {"balance": 1})
        return user["balance"] if user else None


class Transaction:
    """Transaction model for fund transfers"""
    
    @staticmethod
    def create(db, sender_id, receiver_id, amount, status="success", session=None):
        """Create a new transaction record"""
        transaction = {
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "amount": float(amount),
            "status": status,
            "timestamp": datetime.utcnow()
        }
        
        result = db.transactions.insert_one(transaction, session=session)
        transaction['_id'] = result.inserted_id
        return transaction

    @staticmethod
    def get_user_history(db, user_id, limit=50):
        """Get transaction history for a user"""
        transactions = db.transactions.find({
            "$or": [
                {"sender_id": user_id},
                {"receiver_id": user_id}
            ]
        }).sort("timestamp", -1).limit(limit)
        
        return list(transactions)


class AuditLog:
    """Audit log model for immutable transaction records"""
    
    @staticmethod
    def create(db, transaction_id, sender_id, receiver_id, amount, status, metadata=None):
        """Create an immutable audit log entry"""
        audit_log = {
            "transaction_id": str(transaction_id),
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "amount": float(amount),
            "status": status,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {}
        }
        
        result = db.audit_logs.insert_one(audit_log)
        return result.inserted_id

    @staticmethod
    def get_logs_for_transaction(db, transaction_id):
        """Get all audit logs for a specific transaction"""
        return list(db.audit_logs.find({"transaction_id": str(transaction_id)}))
