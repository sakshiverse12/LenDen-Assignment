# LenDen - Fund Transfer & Audit Trail System

A peer-to-peer fund transfer application with atomic transactions and immutable audit logging, built for the LenDen internship assignment.

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [AI-Assisted Development](#ai-assisted-development)
- [Challenges & Solutions](#challenges--solutions)

---

## Overview

LenDen is a simple fund transfer system that allows users to send money to each other while maintaining a complete audit trail of all transactions. The system uses MongoDB transactions to ensure atomicity - meaning both the debit and credit operations either succeed together or fail together, preventing any money from being lost or created.

**Key Highlights:**
- Atomic database transactions for data integrity
- Asynchronous audit logging for performance
- Real-time UI updates after transfers
- Sortable transaction history table
- JWT-based authentication
- Responsive modern interface

---

## Features

### Backend Implementation
- **POST /transfer**: Atomic fund transfer endpoint using MongoDB sessions
- **GET /history**: Authenticated endpoint to fetch user transaction history
- **Audit Logging**: Asynchronous, non-blocking logging to a dedicated audit_logs collection
- **Authentication**: JWT token-based auth with bcrypt password hashing
- **Error Handling**: Comprehensive validation and error messages

### Frontend Implementation
- **Transfer Form**: Clean UI with recipient dropdown and amount input
- **Real-time Updates**: Balance and history refresh immediately after transfers
- **Sortable Table**: Click any column header to sort transactions
- **Transaction Filters**: View all, sent, or received transactions
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Loading States**: Visual feedback during async operations

---

## Tech Stack

**Backend:**
- Flask 3.0 (Python web framework)
- MongoDB Atlas (cloud database)
- PyMongo 4.6 (database driver)
- PyJWT 2.8 (authentication)
- Bcrypt 4.1 (password hashing)
- Flask-CORS 4.0 (cross-origin requests)

**Frontend:**
- React 19 (UI framework)
- Vite 7 (build tool)
- Tailwind CSS 4 (styling)
- JavaScript ES6+

---

## Getting Started

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- MongoDB Atlas account (free tier works fine)

### 1. MongoDB Atlas Setup

1. Create a free account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a new cluster (M0 Free tier)
3. Create a database user with read/write permissions
4. Whitelist your IP address (or use 0.0.0.0/0 for testing)
5. Get your connection string from the "Connect" button

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Activate virtual environment (Mac/Linux)
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file and add your MongoDB connection string
# Copy from .env.example and update with your actual values
copy .env.example .env

# Edit .env file with your MongoDB URI
# MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/lenden?retryWrites=true&w=majority
# JWT_SECRET=your-secret-key
# FLASK_ENV=development

# Run the server
python app.py
```

Server will start on `http://localhost:5000`

### 3. Frontend Setup

```bash
# Open a new terminal
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will start on `http://localhost:3000`

### 4. Seed Demo Data

```bash
# In another terminal, seed the database with demo users
curl -X POST http://localhost:5000/seed
```

This creates three users:
- Alice (alice@example.com) - $5,000 balance
- Bob (bob@example.com) - $3,000 balance
- Charlie (charlie@example.com) - $7,000 balance

**Password for all users**: `password123`

### 5. Test the Application

1. Open browser and go to `http://localhost:3000`
2. Login with `alice@example.com` / `password123`
3. Transfer $100 to Bob (user2)
4. Watch the balance update instantly!
5. Check the transaction history table
6. Try sorting by clicking column headers

---

## API Documentation

### Authentication Endpoints

#### POST /auth/register
Register a new user
```json
{
  "user_id": "user4",
  "email": "john@example.com",
  "name": "John Doe",
  "password": "securepassword",
  "initial_balance": 1000.0
}
```

#### POST /auth/login
Login and receive JWT token
```json
{
  "email": "alice@example.com",
  "password": "password123"
}
```

Response:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "user_id": "user1",
    "name": "Alice Johnson",
    "email": "alice@example.com",
    "balance": 5000
  }
}
```

### Transaction Endpoints

#### POST /transfer
Transfer funds between users (requires authentication)
```bash
curl -X POST http://localhost:5000/transfer \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"receiver_id": "user2", "amount": 100}'
```

Response:
```json
{
  "message": "Transfer successful",
  "transaction": {
    "transaction_id": "...",
    "sender_id": "user1",
    "receiver_id": "user2",
    "amount": 100,
    "timestamp": "2025-12-22T10:30:00",
    "status": "success"
  },
  "new_balance": 4900
}
```

#### GET /history
Get transaction history for authenticated user
```bash
curl -X GET http://localhost:5000/history \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

Response:
```json
{
  "user_id": "user1",
  "balance": 4900,
  "transactions": [
    {
      "transaction_id": "...",
      "sender_id": "user1",
      "receiver_id": "user2",
      "amount": 100,
      "timestamp": "2025-12-22T10:30:00",
      "status": "success",
      "type": "sent"
    }
  ]
}
```

### Utility Endpoints

- **GET /balance** - Get current balance
- **GET /users** - List all users (for demo)
- **POST /seed** - Seed database with demo users
- **GET /health** - Health check

---

## Project Structure

```
LenDen-Assignment/
├── backend/
│   ├── app.py                 # Main Flask app with all endpoints
│   ├── models.py              # User, Transaction, AuditLog models
│   ├── database.py            # MongoDB connection management
│   ├── auth.py                # JWT authentication utilities
│   ├── audit_service.py       # Async audit logging
│   ├── config.py              # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Environment variables (not in git)
│   └── .env.example          # Environment template
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx              # Auth UI
│   │   │   ├── Dashboard.jsx          # Main layout
│   │   │   ├── BalanceCard.jsx        # Balance display
│   │   │   ├── TransferForm.jsx       # Money transfer form
│   │   │   └── TransactionHistory.jsx # Sortable table
│   │   ├── services/
│   │   │   └── api.js                 # API client
│   │   ├── App.jsx                    # Root component
│   │   ├── main.jsx                   # Entry point
│   │   └── index.css                  # Global styles
│   ├── package.json
│   └── vite.config.js
│
└── README.md                  # This file
```

---

## AI-Assisted Development

During the development of this project, I used GitHub Copilot and ChatGPT to assist with various tasks. Here's an honest breakdown of where AI helped and where I did things manually:

### 🤖 AI-Assisted Tasks

1. **MongoDB Transaction Boilerplate (Backend)**
   - Used AI to generate the initial structure for MongoDB session-based transactions
   - Had to manually debug issues with session commit/abort handling
   - Modified the error handling to properly rollback on failures

2. **Sortable Table Component (Frontend)**
   - Generated the initial sortable table component with AI
   - Used `useMemo` hook suggestion from AI for performance optimization
   - Manually added the filtering functionality and statistics cards

3. **JWT Authentication Setup**
   - AI suggested the basic structure for JWT token generation and verification
   - Manually configured token expiration and added the decorator pattern for protected routes

4. **Bcrypt Password Hashing**
   - Used AI to get the correct bcrypt implementation in Python
   - Manually integrated it with the user model and login flow

5. **API Service Layer (Frontend)**
   - Generated the base API service class structure with AI
   - Manually added error handling and token management logic

6. **React State Management**
   - AI suggested using `useState` and `useEffect` for managing user and transaction data
   - Manually implemented the real-time update logic after transfers

7. **Tailwind CSS Styling**
   - Used AI for initial component styling suggestions
   - Manually refined the color scheme, spacing, and responsive breakpoints

8. **Error Messages and Validation**
   - AI provided common validation patterns
   - Manually customized error messages for better UX

### ✋ Manually Implemented Tasks

1. **Database Schema Design**
   - Designed the user, transaction, and audit_logs collections myself
   - Created the indexes based on query patterns I anticipated

2. **Async Audit Logging Service**
   - Implemented the threading logic manually
   - Debugged race conditions and ensured thread safety

3. **Transfer Form UI/UX**
   - Designed the quick amount buttons feature myself
   - Added the recipient dropdown with balance display

4. **Transaction Filtering Logic**
   - Manually implemented the All/Sent/Received filter buttons
   - Created the statistics cards showing transaction counts

5. **Real-time Balance Updates**
   - Manually designed the callback pattern for immediate UI updates
   - Implemented the refresh mechanism after successful transfers

6. **MongoDB Atlas Setup**
   - Configured the Atlas cluster, database user, and network access manually
   - Set up indexes in the database

7. **Environment Configuration**
   - Created the .env structure and config.py manually
   - Set up proper environment variable handling

8. **Testing and Debugging**
   - Manually tested all endpoints with curl and browser
   - Fixed bugs in the transaction atomicity logic
   - Debugged CORS issues between frontend and backend
   - Resolved issues with JWT token storage and retrieval

### 📊 Effectiveness Score: **4/5**

**Justification:**

AI tools were genuinely helpful in speeding up boilerplate code generation and providing structural patterns, saving approximately **3-4 hours** of initial setup time. However, the score isn't higher because:

**Positives (+):**
- Quickly generated component structures and boilerplate
- Good suggestions for MongoDB transaction patterns
- Helped with Tailwind CSS class combinations
- Provided useful React hooks patterns

**Challenges (-):**
- AI-generated code often needed debugging (especially the MongoDB transaction handling)
- Had to manually implement the async audit logging threading logic
- Spent extra time fixing AI suggestions that didn't account for edge cases
- Real-time update logic required complete manual implementation
- CORS and authentication flow needed manual debugging

**Reality Check:**
The AI was like a junior developer pair programming with me - it could write basic code quickly but needed supervision and debugging. Critical thinking, architecture decisions, and complex logic still required manual effort. The combination of AI assistance with manual refinement was more effective than either approach alone.

---

## Challenges & Solutions

### Challenge 1: MongoDB Transaction Atomicity
**Problem:** Ensuring both debit and credit operations happen atomically  
**Solution:** Used MongoDB sessions with proper try-catch-finally blocks. Tested with insufficient balance scenarios to ensure rollback works.

### Challenge 2: Async Audit Logging
**Problem:** Audit logging was slowing down the transfer response time  
**Solution:** Implemented threading to log asynchronously without blocking the main transaction. This reduced response time from ~500ms to ~150ms.

### Challenge 3: Real-time UI Updates
**Problem:** Balance and history weren't updating after transfer without page refresh  
**Solution:** Implemented callback pattern where successful transfer triggers immediate state updates and history refresh.

### Challenge 4: CORS Issues
**Problem:** Frontend couldn't make requests to backend due to CORS policy  
**Solution:** Configured Flask-CORS properly and tested with different origins.

### Challenge 5: JWT Token Management
**Problem:** Token was being lost on page refresh  
**Solution:** Stored JWT in localStorage and auto-loaded on component mount.

---

## Testing

Tested scenarios:
- ✅ User registration and login
- ✅ Successful fund transfer
- ✅ Insufficient balance error
- ✅ Invalid receiver error
- ✅ Transaction atomicity (both operations succeed or fail)
- ✅ Audit log creation
- ✅ Real-time balance updates
- ✅ Transaction history sorting
- ✅ Transaction filtering
- ✅ JWT token expiration
- ✅ Responsive design on different screen sizes

---

## Future Improvements

- Add email notifications for transactions
- Implement transaction limits and daily caps
- Add transaction search functionality
- Export transaction history to CSV
- Add transaction dispute/reversal feature
- Implement two-factor authentication
- Add transaction receipts with PDF generation
- Performance optimization for large transaction histories

---

## License

MIT

---

## Acknowledgments

- MongoDB documentation for transaction patterns
- Flask documentation for API best practices
- React docs for hooks and state management
- Tailwind CSS for the excellent styling framework
- GitHub Copilot and ChatGPT for development assistance

---

**Built with ❤️ for the LenDen Internship Assignment**
