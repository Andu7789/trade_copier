import React, { useState } from 'react'
import {
  Play,
  Pause,
  Square,
  Trash2,
  Settings,
  RefreshCw,
  Crown,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'
import AccountSettings from './AccountSettings'

export default function AccountList({
  accounts,
  onConnect,
  onDisconnect,
  onPause,
  onResume,
  onUpdate,
  onDelete,
}) {
  const [expandedAccount, setExpandedAccount] = useState(null)
  const [editingAccount, setEditingAccount] = useState(null)

  const getStatusColor = (status) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800 border-green-200'
      case 'paused':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'stopped':
        return 'bg-gray-100 text-gray-800 border-gray-200'
      case 'error':
        return 'bg-red-100 text-red-800 border-red-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const handleAction = async (action, accountId) => {
    try {
      await action(accountId)
    } catch (error) {
      console.error('Action failed:', error)
    }
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200">
      <div className="px-6 py-4 border-b border-gray-200">
        <h2 className="text-xl font-semibold text-gray-900">Accounts</h2>
        <p className="text-sm text-gray-600 mt-1">
          Manage your master and slave accounts
        </p>
      </div>

      <div className="divide-y divide-gray-200">
        {accounts.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <p className="text-gray-500">
              No accounts yet. Add your first account to get started.
            </p>
          </div>
        ) : (
          accounts.map((account) => (
            <div key={account.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3">
                    {account.is_master && (
                      <Crown className="h-5 w-5 text-yellow-500" />
                    )}
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        Account #{account.account_number}
                        {account.is_master && (
                          <span className="ml-2 text-sm font-medium text-yellow-600">
                            (Master)
                          </span>
                        )}
                      </h3>
                      <p className="text-sm text-gray-600">{account.server}</p>
                    </div>
                  </div>

                  <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div>
                      <p className="text-xs text-gray-500">Balance</p>
                      <p className="text-sm font-semibold text-gray-900">
                        ${account.balance.toFixed(2)}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Equity</p>
                      <p className="text-sm font-semibold text-gray-900">
                        ${account.equity.toFixed(2)}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Lot Multiplier</p>
                      <p className="text-sm font-semibold text-gray-900">
                        {account.lot_multiplier}x
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">Max Lot Size</p>
                      <p className="text-sm font-semibold text-gray-900">
                        {account.max_lot_size}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center space-x-2 ml-4">
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-medium border ${getStatusColor(
                      account.status
                    )}`}
                  >
                    {account.status.toUpperCase()}
                  </span>

                  <button
                    onClick={() =>
                      setExpandedAccount(
                        expandedAccount === account.id ? null : account.id
                      )
                    }
                    className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
                  >
                    {expandedAccount === account.id ? (
                      <ChevronUp className="h-5 w-5" />
                    ) : (
                      <ChevronDown className="h-5 w-5" />
                    )}
                  </button>
                </div>
              </div>

              {expandedAccount === account.id && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      {account.status === 'stopped' || account.status === 'error' ? (
                        <button
                          onClick={() => handleAction(onConnect, account.id)}
                          className="inline-flex items-center px-3 py-2 border border-transparent text-sm font-medium rounded-lg text-white bg-green-600 hover:bg-green-700"
                        >
                          <Play className="h-4 w-4 mr-1" />
                          Start
                        </button>
                      ) : account.status === 'active' ? (
                        <button
                          onClick={() => handleAction(onPause, account.id)}
                          className="inline-flex items-center px-3 py-2 border border-transparent text-sm font-medium rounded-lg text-white bg-yellow-600 hover:bg-yellow-700"
                        >
                          <Pause className="h-4 w-4 mr-1" />
                          Pause
                        </button>
                      ) : (
                        <button
                          onClick={() => handleAction(onResume, account.id)}
                          className="inline-flex items-center px-3 py-2 border border-transparent text-sm font-medium rounded-lg text-white bg-green-600 hover:bg-green-700"
                        >
                          <Play className="h-4 w-4 mr-1" />
                          Resume
                        </button>
                      )}

                      {account.status !== 'stopped' && (
                        <button
                          onClick={() => handleAction(onDisconnect, account.id)}
                          className="inline-flex items-center px-3 py-2 border border-gray-300 text-sm font-medium rounded-lg text-gray-700 bg-white hover:bg-gray-50"
                        >
                          <Square className="h-4 w-4 mr-1" />
                          Stop
                        </button>
                      )}

                      <button
                        onClick={() => setEditingAccount(account)}
                        className="inline-flex items-center px-3 py-2 border border-gray-300 text-sm font-medium rounded-lg text-gray-700 bg-white hover:bg-gray-50"
                      >
                        <Settings className="h-4 w-4 mr-1" />
                        Settings
                      </button>
                    </div>

                    <button
                      onClick={() => handleAction(onDelete, account.id)}
                      className="inline-flex items-center px-3 py-2 border border-red-300 text-sm font-medium rounded-lg text-red-700 bg-white hover:bg-red-50"
                    >
                      <Trash2 className="h-4 w-4 mr-1" />
                      Delete
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {editingAccount && (
        <AccountSettings
          account={editingAccount}
          onClose={() => setEditingAccount(null)}
          onUpdate={onUpdate}
        />
      )}
    </div>
  )
}
