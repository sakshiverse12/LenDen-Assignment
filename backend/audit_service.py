import threading
from database import db_instance
from models import AuditLog

def async_audit_log(transaction_id, sender_id, receiver_id, amount, status, metadata=None):
    """
    Asynchronously log transaction to audit trail.
    This ensures audit logging doesn't block the main transaction flow.
    """
    def log_to_audit():
        try:
            db = db_instance.get_database()
            AuditLog.create(
                db=db,
                transaction_id=transaction_id,
                sender_id=sender_id,
                receiver_id=receiver_id,
                amount=amount,
                status=status,
                metadata=metadata
            )
            print(f"✅ Audit log created for transaction: {transaction_id}")
        except Exception as e:
            print(f"❌ Failed to create audit log: {e}")
    
    # Start audit logging in separate thread
    audit_thread = threading.Thread(target=log_to_audit)
    audit_thread.daemon = True
    audit_thread.start()
