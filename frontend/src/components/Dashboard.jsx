import React from 'react'
import { Users, Activity, TrendingUp, DollarSign } from 'lucide-react'

export default function Dashboard({ accounts, trades, systemStatus }) {
  const masterAccount = accounts.find((acc) => acc.is_master)
  const slaveAccounts = accounts.filter((acc) => !acc.is_master)
  const activeAccounts = accounts.filter((acc) => acc.status === 'active')
  const openTrades = trades.filter((trade) => trade.is_open)

  const totalEquity = accounts.reduce((sum, acc) => sum + (acc.equity || 0), 0)
  const totalProfit = openTrades.reduce((sum, trade) => sum + (trade.profit || 0), 0)

  const stats = [
    {
      name: 'Total Accounts',
      value: accounts.length,
      icon: Users,
      color: 'bg-blue-500',
      detail: `${activeAccounts.length} active`,
    },
    {
      name: 'Open Trades',
      value: openTrades.length,
      icon: Activity,
      color: 'bg-green-500',
      detail: `Across ${new Set(openTrades.map((t) => t.account_id)).size} accounts`,
    },
    {
      name: 'Total Equity',
      value: `$${totalEquity.toFixed(2)}`,
      icon: DollarSign,
      color: 'bg-purple-500',
      detail: 'Combined balance',
    },
    {
      name: 'Open P&L',
      value: `$${totalProfit.toFixed(2)}`,
      icon: TrendingUp,
      color: totalProfit >= 0 ? 'bg-green-500' : 'bg-red-500',
      detail: totalProfit >= 0 ? 'Profit' : 'Loss',
    },
  ]

  return (
    <div className="space-y-6">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <div
            key={stat.name}
            className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="mt-2 text-3xl font-bold text-gray-900">
                  {stat.value}
                </p>
                <p className="mt-1 text-sm text-gray-500">{stat.detail}</p>
              </div>
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Master Account Info */}
      {masterAccount && (
        <div className="bg-gradient-to-r from-primary-600 to-primary-800 rounded-xl shadow-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold mb-2">Master Account</h3>
              <p className="text-2xl font-bold">#{masterAccount.account_number}</p>
              <p className="text-sm opacity-90 mt-1">{masterAccount.server}</p>
            </div>
            <div className="text-right">
              <div className="space-y-2">
                <div>
                  <p className="text-sm opacity-90">Balance</p>
                  <p className="text-xl font-bold">
                    ${masterAccount.balance.toFixed(2)}
                  </p>
                </div>
                <div>
                  <p className="text-sm opacity-90">Equity</p>
                  <p className="text-xl font-bold">
                    ${masterAccount.equity.toFixed(2)}
                  </p>
                </div>
              </div>
            </div>
            <div className="flex items-center">
              <div
                className={`px-4 py-2 rounded-full text-sm font-medium ${
                  masterAccount.status === 'active'
                    ? 'bg-green-500'
                    : masterAccount.status === 'paused'
                    ? 'bg-yellow-500'
                    : 'bg-red-500'
                }`}
              >
                {masterAccount.status.toUpperCase()}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Slave Accounts Summary */}
      {slaveAccounts.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Slave Accounts Summary
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <p className="text-sm text-gray-600">Total Slave Accounts</p>
              <p className="text-2xl font-bold text-gray-900 mt-1">
                {slaveAccounts.length}
              </p>
            </div>
            <div className="bg-gray-50 rounded-lg p-4">
              <p className="text-sm text-gray-600">Active Slaves</p>
              <p className="text-2xl font-bold text-green-600 mt-1">
                {slaveAccounts.filter((acc) => acc.status === 'active').length}
              </p>
            </div>
            <div className="bg-gray-50 rounded-lg p-4">
              <p className="text-sm text-gray-600">Combined Equity</p>
              <p className="text-2xl font-bold text-gray-900 mt-1">
                $
                {slaveAccounts
                  .reduce((sum, acc) => sum + (acc.equity || 0), 0)
                  .toFixed(2)}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
