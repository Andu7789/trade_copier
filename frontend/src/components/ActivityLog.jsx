import React, { useState } from 'react'
import { Info, AlertTriangle, AlertCircle, Clock } from 'lucide-react'

export default function ActivityLog({ logs, accounts }) {
  const [filter, setFilter] = useState('all') // all, info, warning, error

  const getAccountNumber = (accountId) => {
    if (!accountId) return 'System'
    const account = accounts.find((acc) => acc.id === accountId)
    return account ? `#${account.account_number}` : `#${accountId}`
  }

  const getLevelIcon = (level) => {
    switch (level.toUpperCase()) {
      case 'INFO':
        return <Info className="h-4 w-4 text-blue-500" />
      case 'WARNING':
        return <AlertTriangle className="h-4 w-4 text-yellow-500" />
      case 'ERROR':
        return <AlertCircle className="h-4 w-4 text-red-500" />
      default:
        return <Info className="h-4 w-4 text-gray-500" />
    }
  }

  const getLevelColor = (level) => {
    switch (level.toUpperCase()) {
      case 'INFO':
        return 'bg-blue-50 border-blue-200'
      case 'WARNING':
        return 'bg-yellow-50 border-yellow-200'
      case 'ERROR':
        return 'bg-red-50 border-red-200'
      default:
        return 'bg-gray-50 border-gray-200'
    }
  }

  const filteredLogs = logs.filter((log) => {
    if (filter === 'all') return true
    return log.level.toLowerCase() === filter
  })

  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleString()
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200">
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-gray-900">Activity Log</h2>
            <p className="text-sm text-gray-600 mt-1">
              System events and trade activities
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => setFilter('all')}
              className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                filter === 'all'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              All
            </button>
            <button
              onClick={() => setFilter('info')}
              className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                filter === 'info'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Info
            </button>
            <button
              onClick={() => setFilter('warning')}
              className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                filter === 'warning'
                  ? 'bg-yellow-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Warning
            </button>
            <button
              onClick={() => setFilter('error')}
              className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                filter === 'error'
                  ? 'bg-red-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Error
            </button>
          </div>
        </div>
      </div>

      <div className="max-h-96 overflow-y-auto">
        {filteredLogs.length === 0 ? (
          <div className="px-6 py-12 text-center text-gray-500">
            No activity logs found
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {filteredLogs.map((log) => (
              <div
                key={log.id}
                className={`px-6 py-4 border-l-4 ${getLevelColor(log.level)}`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3 flex-1">
                    <div className="mt-0.5">{getLevelIcon(log.level)}</div>
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <span className="text-sm font-medium text-gray-900">
                          {getAccountNumber(log.account_id)}
                        </span>
                        <span className="text-xs text-gray-500">•</span>
                        <span className="text-xs font-medium text-gray-500 uppercase">
                          {log.level}
                        </span>
                      </div>
                      <p className="mt-1 text-sm text-gray-700">{log.message}</p>
                      {log.details && (
                        <p className="mt-1 text-xs text-gray-500 font-mono">
                          {log.details}
                        </p>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center text-xs text-gray-500 ml-4">
                    <Clock className="h-3 w-3 mr-1" />
                    {formatTime(log.timestamp)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
