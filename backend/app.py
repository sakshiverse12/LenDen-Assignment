from flask import Flask, request, jsonify
from flask_cors import CORS
from database import db_instance
from models import User, Transaction
from auth import token_required, generate_token, verify_token
from audit_service import async_audit_log
from datetime import datetime
from bson import json_util
import json
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize database connection
db = db_instance.get_database()
client = db_instance.get_client()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})


@app.route('/auth/login', methods=['POST'])
def login():
    """Login endpoint to get JWT token"""
    data = request.get_json()
    
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({'error': 'Email and password required'}), 400
    
    user = User.get_by_email(db, data['email'])
    
    if not user or not User.verify_password(user['password'], data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = generate_token(user['user_id'])
    
    return jsonify({
        'token': token,
        'user': {
            'user_id': user['user_id'],
            'name': user['name'],
            'email': user['email'],
            'balance': user['balance']
        }
    }), 200


@app.route('/auth/register', methods=['POST'])
def register():
    """Register new user"""
    data = request.get_json()
    
    required_fields = ['user_id', 'email', 'name', 'password']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Check if user already exists
    if User.get_by_user_id(db, data['user_id']):
        return jsonify({'error': 'User ID already exists'}), 400
    
    if User.get_by_email(db, data['email']):
        return jsonify({'error': 'Email already exists'}), 400
    
    # Create user with initial balance
    initial_balance = data.get('initial_balance', 1000.0)
    user = User.create(
        db=db,
        user_id=data['user_id'],
        email=data['email'],
        name=data['name'],
        initial_balance=initial_balance,
        password=data['password']
    )
    
    token = generate_token(user['user_id'])
    
    return jsonify({
        'message': 'User created successfully',
        'token': token,
        'user': {
            'user_id': user['user_id'],
            'name': user['name'],
            'email': user['email'],
            'balance': user['balance']
        }
    }), 201


@app.route('/transfer', methods=['POST'])
@token_required
def transfer(user_id):
    """
    POST /transfer - Atomic fund transfer endpoint
    
    This endpoint implements MongoDB transactions to ensure atomicity:
    - Both debit and credit operations succeed, or both fail
    - Uses MongoDB session for ACID compliance
    """
    data = request.get_json()
    
    # Validate request
    if not data or 'receiver_id' not in data or 'amount' not in data:
        return jsonify({'error': 'Receiver ID and amount required'}), 400
    
    receiver_id = data['receiver_id']
    amount = float(data['amount'])
    
    # Validate amount
    if amount <= 0:
        return jsonify({'error': 'Amount must be positive'}), 400
    
    # Cannot transfer to self
    if user_id == receiver_id:
        return jsonify({'error': 'Cannot transfer to yourself'}), 400
    
    # Start MongoDB session for transaction
    session = client.start_session()
    
    try:
        with session.start_transaction():
            # Get sender and receiver
            sender = User.get_by_user_id(db, user_id)
            receiver = User.get_by_user_id(db, receiver_id)
            
            if not sender:
                raise ValueError('Sender not found')
            
            if not receiver:
                raise ValueError('Receiver not found')
            
            # Check sufficient balance
            if sender['balance'] < amount:
                raise ValueError('Insufficient balance')
            
            # Perform atomic operations within transaction
            # 1. Deduct from sender
            new_sender_balance = sender['balance'] - amount
            User.update_balance(db, user_id, new_sender_balance, session=session)
            
            # 2. Credit to receiver
            new_receiver_balance = receiver['balance'] + amount
            User.update_balance(db, receiver_id, new_receiver_balance, session=session)
            
            # 3. Create transaction record
            transaction = Transaction.create(
                db=db,
                sender_id=user_id,
                receiver_id=receiver_id,
                amount=amount,
                status='success',
                session=session
            )
            
            # Commit transaction
            session.commit_transaction()
            
            # Asynchronously log to audit trail (non-blocking)
            async_audit_log(
                transaction_id=transaction['_id'],
                sender_id=user_id,
                receiver_id=receiver_id,
                amount=amount,
                status='success',
                metadata={
                    'sender_balance_before': sender['balance'],
                    'sender_balance_after': new_sender_balance,
                    'receiver_balance_before': receiver['balance'],
                    'receiver_balance_after': new_receiver_balance
                }
            )
            
            return jsonify({
                'message': 'Transfer successful',
                'transaction': {
                    'transaction_id': str(transaction['_id']),
                    'sender_id': user_id,
                    'receiver_id': receiver_id,
                    'amount': amount,
                    'timestamp': transaction['timestamp'].isoformat(),
                    'status': 'success'
                },
                'new_balance': new_sender_balance
            }), 200
            
    except ValueError as e:
        session.abort_transaction()
        
        # Log failed transaction to audit
        async_audit_log(
            transaction_id='failed',
            sender_id=user_id,
            receiver_id=receiver_id,
            amount=amount,
            status='failed',
            metadata={'error': str(e)}
        )
        
        return jsonify({'error': str(e)}), 400
        
    except Exception as e:
        session.abort_transaction()
        
        # Log failed transaction to audit
        async_audit_log(
            transaction_id='failed',
            sender_id=user_id,
            receiver_id=receiver_id,
            amount=amount,
            status='failed',
            metadata={'error': str(e)}
        )
        
        return jsonify({'error': 'Transfer failed', 'details': str(e)}), 500
        
    finally:
        session.end_session()


@app.route('/history', methods=['GET'])
@token_required
def get_history(user_id):
    """
    GET /history - Get transaction history for authenticated user
    
    Returns all transactions where user is sender or receiver
    """
    try:
        # Get transaction history
        transactions = Transaction.get_user_history(db, user_id)
        
        # Format transactions for response
        formatted_transactions = []
        for txn in transactions:
            formatted_transactions.append({
                'transaction_id': str(txn['_id']),
                'sender_id': txn['sender_id'],
                'receiver_id': txn['receiver_id'],
                'amount': txn['amount'],
                'timestamp': txn['timestamp'].isoformat(),
                'status': txn['status'],
                'type': 'sent' if txn['sender_id'] == user_id else 'received'
            })
        
        # Get current balance
        current_balance = User.get_balance(db, user_id)
        
        return jsonify({
            'user_id': user_id,
            'balance': current_balance,
            'transactions': formatted_transactions
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to fetch history', 'details': str(e)}), 500


@app.route('/balance', methods=['GET'])
@token_required
def get_balance(user_id):
    """Get current balance for authenticated user"""
    try:
        balance = User.get_balance(db, user_id)
        
        if balance is None:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user_id': user_id,
            'balance': balance
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to fetch balance', 'details': str(e)}), 500


@app.route('/users', methods=['GET'])
def get_users():
    """Get all users (for testing/demo purposes)"""
    try:
        users = list(db.users.find({}, {'password': 0}))
        
        formatted_users = []
        for user in users:
            formatted_users.append({
                'user_id': user['user_id'],
                'name': user['name'],
                'email': user['email'],
                'balance': user['balance']
            })
        
        return jsonify({'users': formatted_users}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to fetch users', 'details': str(e)}), 500


@app.route('/seed', methods=['POST'])
def seed_database():
    """Seed database with sample users (for testing)"""
    try:
        # Clear existing data
        db.users.delete_many({})
        db.transactions.delete_many({})
        db.audit_logs.delete_many({})
        
        # Create sample users
        users = [
            {'user_id': 'user1', 'email': 'alice@example.com', 'name': 'Alice Johnson', 'balance': 5000},
            {'user_id': 'user2', 'email': 'bob@example.com', 'name': 'Bob Smith', 'balance': 3000},
            {'user_id': 'user3', 'email': 'charlie@example.com', 'name': 'Charlie Brown', 'balance': 7000},
        ]
        
        created_users = []
        for user_data in users:
            user = User.create(
                db=db,
                user_id=user_data['user_id'],
                email=user_data['email'],
                name=user_data['name'],
                initial_balance=user_data['balance'],
                password='password123'
            )
            created_users.append({
                'user_id': user['user_id'],
                'name': user['name'],
                'email': user['email'],
                'balance': user['balance']
            })
        
        return jsonify({
            'message': 'Database seeded successfully',
            'users': created_users,
            'note': 'Default password for all users: password123'
        }), 201
        
    except Exception as e:
        return jsonify({'error': 'Failed to seed database', 'details': str(e)}), 500


if __name__ == '__main__':
    print("🚀 Starting Flask server...")
    print("📊 Connecting to MongoDB Atlas...")
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', debug=True, port=port)
