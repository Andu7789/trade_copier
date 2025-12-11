import React, { useState } from 'react'
import { X } from 'lucide-react'
import toast from 'react-hot-toast'

export default function AddAccountModal({ onClose, onSubmit }) {
  const [formData, setFormData] = useState({
    account_number: '',
    server: '',
    login: '',
    password: '',
    is_master: false,
    lot_multiplier: 1.0,
    max_lot_size: 100.0,
    min_lot_size: 0.01,
  })

  const handleSubmit = async (e) => {
    e.preventDefault()

    try {
      await onSubmit({
        ...formData,
        account_number: parseInt(formData.account_number),
        login: parseInt(formData.login),
      })
      toast.success('Account added successfully')
    } catch (error) {
      toast.error('Failed to add account')
    }
  }

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }))
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200 sticky top-0 bg-white">
          <h3 className="text-lg font-semibold text-gray-900">
            Add MT5 Account
          </h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label
              htmlFor="account_number"
              className="block text-sm font-medium text-gray-700 mb-2"
            >
              Account Number
            </label>
            <input
              type="number"
              id="account_number"
              name="account_number"
              value={formData.account_number}
              onChange={handleChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              required
            />
          </div>

          <div>
            <label
              htmlFor="server"
              className="block text-sm font-medium text-gray-700 mb-2"
            >
              Server
            </label>
            <input
              type="text"
              id="server"
              name="server"
              value={formData.server}
              onChange={handleChange}
              placeholder="e.g., Broker-Server"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              required
            />
          </div>

          <div>
            <label
              htmlFor="login"
              className="block text-sm font-medium text-gray-700 mb-2"
            >
              Login
            </label>
            <input
              type="number"
              id="login"
              name="login"
              value={formData.login}
              onChange={handleChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              required
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="block text-sm font-medium text-gray-700 mb-2"
            >
              Password
            </label>
            <input
              type="password"
              id="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              required
            />
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              id="is_master"
              name="is_master"
              checked={formData.is_master}
              onChange={handleChange}
              className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
            />
            <label
              htmlFor="is_master"
              className="ml-2 block text-sm text-gray-900"
            >
              Set as Master Account
            </label>
          </div>

          {!formData.is_master && (
            <>
              <div>
                <label
                  htmlFor="lot_multiplier"
                  className="block text-sm font-medium text-gray-700 mb-2"
                >
                  Lot Multiplier
                </label>
                <input
                  type="number"
                  id="lot_multiplier"
                  name="lot_multiplier"
                  value={formData.lot_multiplier}
                  onChange={handleChange}
                  step="0.01"
                  min="0.01"
                  max="10"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
                <p className="mt-1 text-xs text-gray-500">
                  Example: 0.5 = trade at 50% of master lot size
                </p>
              </div>

              <div>
                <label
                  htmlFor="max_lot_size"
                  className="block text-sm font-medium text-gray-700 mb-2"
                >
                  Maximum Lot Size
                </label>
                <input
                  type="number"
                  id="max_lot_size"
                  name="max_lot_size"
                  value={formData.max_lot_size}
                  onChange={handleChange}
                  step="0.01"
                  min="0.01"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
              </div>

              <div>
                <label
                  htmlFor="min_lot_size"
                  className="block text-sm font-medium text-gray-700 mb-2"
                >
                  Minimum Lot Size
                </label>
                <input
                  type="number"
                  id="min_lot_size"
                  name="min_lot_size"
                  value={formData.min_lot_size}
                  onChange={handleChange}
                  step="0.01"
                  min="0.01"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  required
                />
              </div>
            </>
          )}

          <div className="flex items-center justify-end space-x-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 font-medium"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium"
            >
              Add Account
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
