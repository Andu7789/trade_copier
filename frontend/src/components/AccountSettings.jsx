import React, { useState } from 'react'
import { X } from 'lucide-react'
import toast from 'react-hot-toast'

export default function AccountSettings({ account, onClose, onUpdate }) {
  const [formData, setFormData] = useState({
    lot_multiplier: account.lot_multiplier,
    max_lot_size: account.max_lot_size,
    min_lot_size: account.min_lot_size,
  })

  const handleSubmit = async (e) => {
    e.preventDefault()

    try {
      await onUpdate(account.id, formData)
      toast.success('Account settings updated successfully')
      onClose()
    } catch (error) {
      toast.error('Failed to update account settings')
    }
  }

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: parseFloat(value),
    }))
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">
            Account Settings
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
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Account #{account.account_number}
            </label>
            <p className="text-sm text-gray-500">{account.server}</p>
          </div>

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
              Multiply master lot size by this factor (0.01 - 10)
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
            <p className="mt-1 text-xs text-gray-500">
              Maximum allowed lot size for any single trade
            </p>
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
            <p className="mt-1 text-xs text-gray-500">
              Minimum allowed lot size for any single trade
            </p>
          </div>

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
              Save Changes
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
