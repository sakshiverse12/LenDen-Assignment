import React from 'react';

const BalanceCard = ({ balance, userName, userId, onRefresh, loading }) => {
  return (
    <div className="bg-gradient-to-r from-blue-600 to-indigo-700 rounded-2xl shadow-xl p-6 text-white">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="bg-white/20 p-3 rounded-full">
            <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
            </svg>
          </div>
          <div>
            <h3 className="text-lg font-semibold">{userName}</h3>
            <p className="text-blue-200 text-sm">{userId}</p>
          </div>
        </div>
        <button
          onClick={onRefresh}
          disabled={loading}
          className="bg-white/20 hover:bg-white/30 p-2 rounded-lg transition-colors disabled:opacity-50"
          title="Refresh balance"
        >
          <svg
            className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
            />
          </svg>
        </button>
      </div>

      <div className="mt-6">
        <p className="text-blue-200 text-sm mb-1">Available Balance</p>
        <div className="flex items-baseline gap-2">
          <span className="text-5xl font-bold">${balance.toFixed(2)}</span>
        </div>
      </div>

      <div className="mt-6 pt-6 border-t border-white/20">
        <div className="flex items-center justify-between text-sm">
          <span className="text-blue-200">Account Status</span>
          <span className="flex items-center gap-1 font-medium">
            <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
            Active
          </span>
        </div>
      </div>
    </div>
  );
};

export default BalanceCard;
