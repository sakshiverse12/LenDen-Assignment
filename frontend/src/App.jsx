import React, { useState, useEffect } from 'react';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import BalanceCard from './components/BalanceCard';
import TransferForm from './components/TransferForm';
import TransactionHistory from './components/TransactionHistory';
import apiService from './services/api';

const App = () => {
  const [user, setUser] = useState(null);
  const [balance, setBalance] = useState(0);
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Check if user is logged in
    const token = localStorage.getItem('token');
    if (token && !user) {
      loadUserData();
    }
  }, []);

  const loadUserData = async () => {
    setLoading(true);
    try {
      const historyData = await apiService.getHistory();
      setUser({ 
        user_id: historyData.user_id, 
        balance: historyData.balance 
      });
      setBalance(historyData.balance);
      setTransactions(historyData.transactions);
    } catch (error) {
      console.error('Failed to load user data:', error);
      handleLogout();
    } finally {
      setLoading(false);
    }
  };

  const handleLoginSuccess = (userData) => {
    setUser(userData);
    setBalance(userData.balance);
    loadUserData();
  };

  const handleLogout = () => {
    apiService.clearToken();
    setUser(null);
    setBalance(0);
    setTransactions([]);
  };

  const handleTransferSuccess = async (transferData) => {
    // Real-time update: Update balance immediately
    setBalance(transferData.new_balance);
    
    // Reload full history to get the latest transaction
    try {
      const historyData = await apiService.getHistory();
      setTransactions(historyData.transactions);
      setBalance(historyData.balance);
    } catch (error) {
      console.error('Failed to refresh history:', error);
    }
  };

  const handleRefresh = async () => {
    setLoading(true);
    try {
      const historyData = await apiService.getHistory();
      setBalance(historyData.balance);
      setTransactions(historyData.transactions);
    } catch (error) {
      console.error('Failed to refresh data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!user) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <Dashboard 
      user={user} 
      balance={balance} 
      transactions={transactions}
      onLogout={handleLogout}
      onRefresh={handleRefresh}
    >
      <div className="space-y-6">
        {/* Balance Card */}
        <BalanceCard
          balance={balance}
          userName={user.name || user.user_id}
          userId={user.user_id}
          onRefresh={handleRefresh}
          loading={loading}
        />

        {/* Transfer Form and History */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1">
            <TransferForm
              currentUser={user}
              onTransferSuccess={handleTransferSuccess}
            />
          </div>
          
          <div className="lg:col-span-2">
            <TransactionHistory
              transactions={transactions}
              currentUserId={user.user_id}
            />
          </div>
        </div>
      </div>
    </Dashboard>
  );
};

export default App;