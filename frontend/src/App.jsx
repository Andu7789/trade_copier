import React, { useState, useEffect } from 'react'
import { Toaster } from 'react-hot-toast'
import Header from './components/Header'
import Dashboard from './components/Dashboard'
import AccountList from './components/AccountList'
import TradeList from './components/TradeList'
import ActivityLog from './components/ActivityLog'
import AddAccountModal from './components/AddAccountModal'
import { api } from './services/api'

function App() {
  const [accounts, setAccounts] = useState([])
  const [trades, setTrades] = useState([])
  const [logs, setLogs] = useState([])
  const [systemStatus, setSystemStatus] = useState(null)
  const [showAddAccount, setShowAddAccount] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()

    // Set up polling for real-time updates
    const interval = setInterval(loadData, 3000)

    return () => clearInterval(interval)
  }, [])

  const loadData = async () => {
    try {
      const [accountsData, tradesData, logsData, statusData] = await Promise.all([
        api.getAccounts(),
        api.getTrades(),
        api.getLogs(),
        api.getSystemStatus(),
      ])

      setAccounts(accountsData)
      setTrades(tradesData)
      setLogs(logsData)
      setSystemStatus(statusData)
      setLoading(false)
    } catch (error) {
      console.error('Error loading data:', error)
      setLoading(false)
    }
  }

  const handleAddAccount = async (accountData) => {
    try {
      await api.createAccount(accountData)
      await loadData()
      setShowAddAccount(false)
    } catch (error) {
      console.error('Error adding account:', error)
      throw error
    }
  }

  const handleConnectAccount = async (accountId) => {
    try {
      await api.connectAccount(accountId)
      await loadData()
    } catch (error) {
      console.error('Error connecting account:', error)
    }
  }

  const handleDisconnectAccount = async (accountId) => {
    try {
      await api.disconnectAccount(accountId)
      await loadData()
    } catch (error) {
      console.error('Error disconnecting account:', error)
    }
  }

  const handlePauseAccount = async (accountId) => {
    try {
      await api.pauseAccount(accountId)
      await loadData()
    } catch (error) {
      console.error('Error pausing account:', error)
    }
  }

  const handleResumeAccount = async (accountId) => {
    try {
      await api.resumeAccount(accountId)
      await loadData()
    } catch (error) {
      console.error('Error resuming account:', error)
    }
  }

  const handleUpdateAccount = async (accountId, updateData) => {
    try {
      await api.updateAccount(accountId, updateData)
      await loadData()
    } catch (error) {
      console.error('Error updating account:', error)
    }
  }

  const handleDeleteAccount = async (accountId) => {
    if (!window.confirm('Are you sure you want to delete this account?')) {
      return
    }

    try {
      await api.deleteAccount(accountId)
      await loadData()
    } catch (error) {
      console.error('Error deleting account:', error)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Toaster position="top-right" />

      <Header
        systemStatus={systemStatus}
        onAddAccount={() => setShowAddAccount(true)}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-8">
          <Dashboard
            accounts={accounts}
            trades={trades}
            systemStatus={systemStatus}
          />

          <AccountList
            accounts={accounts}
            onConnect={handleConnectAccount}
            onDisconnect={handleDisconnectAccount}
            onPause={handlePauseAccount}
            onResume={handleResumeAccount}
            onUpdate={handleUpdateAccount}
            onDelete={handleDeleteAccount}
          />

          <TradeList trades={trades} accounts={accounts} />

          <ActivityLog logs={logs} accounts={accounts} />
        </div>
      </main>

      {showAddAccount && (
        <AddAccountModal
          onClose={() => setShowAddAccount(false)}
          onSubmit={handleAddAccount}
        />
      )}
    </div>
  )
}

export default App
