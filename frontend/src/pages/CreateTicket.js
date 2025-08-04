import React, { useState } from 'react';
import { useMutation, useQueryClient } from 'react-query';
import { useNavigate } from 'react-router-dom';
import { ticketsAPI, laptopsAPI } from '../services/api';
import { useQuery } from 'react-query';
import {
  TicketIcon,
  ComputerDesktopIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

function CreateTicket() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'other',
    priority: 'medium',
    laptop_id: '',
  });

  // Fetch available laptops for the user
  const { data: availableLaptops } = useQuery(
    'availableLaptops',
    laptopsAPI.getAvailableLaptops,
    {
      onError: () => toast.error('Failed to load laptop information'),
    }
  );

  const createTicketMutation = useMutation(
    ticketsAPI.createTicket,
    {
      onSuccess: (data) => {
        toast.success('Ticket created successfully!');
        queryClient.invalidateQueries('tickets');
        queryClient.invalidateQueries('ticketStats');
        navigate(`/tickets/${data.id}`);
      },
      onError: (error) => {
        toast.error(error.response?.data?.detail || 'Failed to create ticket');
      },
    }
  );

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.title.trim() || !formData.description.trim()) {
      toast.error('Please fill in all required fields');
      return;
    }

    createTicketMutation.mutate(formData);
  };

  const getPriorityIcon = (priority) => {
    switch (priority) {
      case 'urgent':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />;
      case 'high':
        return <ExclamationTriangleIcon className="h-5 w-5 text-orange-500" />;
      case 'medium':
        return <ExclamationTriangleIcon className="h-5 w-5 text-yellow-500" />;
      case 'low':
        return <ExclamationTriangleIcon className="h-5 w-5 text-gray-500" />;
      default:
        return <ExclamationTriangleIcon className="h-5 w-5 text-yellow-500" />;
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Create New Ticket</h1>
        <p className="mt-1 text-sm text-gray-500">
          Report an issue with your rented laptop or request support
        </p>
      </div>

      {/* Form */}
      <div className="card">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Title */}
          <div>
            <label htmlFor="title" className="block text-sm font-medium text-gray-700">
              Issue Title *
            </label>
            <input
              type="text"
              id="title"
              name="title"
              required
              className="input-field mt-1"
              placeholder="Brief description of the issue"
              value={formData.title}
              onChange={handleChange}
              maxLength={100}
            />
            <p className="mt-1 text-xs text-gray-500">
              {formData.title.length}/100 characters
            </p>
          </div>

          {/* Description */}
          <div>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700">
              Detailed Description *
            </label>
            <textarea
              id="description"
              name="description"
              rows="6"
              required
              className="input-field mt-1"
              placeholder="Please provide detailed information about the issue, including steps to reproduce, error messages, and any relevant context."
              value={formData.description}
              onChange={handleChange}
              maxLength={1000}
            />
            <p className="mt-1 text-xs text-gray-500">
              {formData.description.length}/1000 characters
            </p>
          </div>

          {/* Category */}
          <div>
            <label htmlFor="category" className="block text-sm font-medium text-gray-700">
              Issue Category
            </label>
            <select
              id="category"
              name="category"
              className="input-field mt-1"
              value={formData.category}
              onChange={handleChange}
            >
              <option value="hardware_issue">Hardware Issue</option>
              <option value="software_issue">Software Issue</option>
              <option value="network_issue">Network Issue</option>
              <option value="performance_issue">Performance Issue</option>
              <option value="other">Other</option>
            </select>
          </div>

          {/* Priority */}
          <div>
            <label htmlFor="priority" className="block text-sm font-medium text-gray-700">
              Priority Level
            </label>
            <div className="mt-1 space-y-2">
              {['low', 'medium', 'high', 'urgent'].map((priority) => (
                <label key={priority} className="flex items-center">
                  <input
                    type="radio"
                    name="priority"
                    value={priority}
                    checked={formData.priority === priority}
                    onChange={handleChange}
                    className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300"
                  />
                  <div className="ml-3 flex items-center">
                    {getPriorityIcon(priority)}
                    <span className="ml-2 text-sm font-medium text-gray-700 capitalize">
                      {priority}
                    </span>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* Laptop Selection */}
          {availableLaptops && availableLaptops.length > 0 && (
            <div>
              <label htmlFor="laptop_id" className="block text-sm font-medium text-gray-700">
                Related Laptop (Optional)
              </label>
              <select
                id="laptop_id"
                name="laptop_id"
                className="input-field mt-1"
                value={formData.laptop_id}
                onChange={handleChange}
              >
                <option value="">Select a laptop (optional)</option>
                {availableLaptops.map((laptop) => (
                  <option key={laptop.id} value={laptop.id}>
                    {laptop.brand} {laptop.model} - {laptop.serial_number}
                  </option>
                ))}
              </select>
              <p className="mt-1 text-xs text-gray-500">
                Select the laptop if this issue is related to a specific device
              </p>
            </div>
          )}

          {/* Help Text */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex">
              <div className="flex-shrink-0">
                <ComputerDesktopIcon className="h-5 w-5 text-blue-400" />
              </div>
              <div className="ml-3">
                <h3 className="text-sm font-medium text-blue-800">
                  Tips for better support
                </h3>
                <div className="mt-2 text-sm text-blue-700">
                  <ul className="list-disc list-inside space-y-1">
                    <li>Provide specific error messages and screenshots if possible</li>
                    <li>Include steps to reproduce the issue</li>
                    <li>Mention when the problem started occurring</li>
                    <li>Describe any recent changes that might be related</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>

          {/* Submit Button */}
          <div className="flex justify-end space-x-3">
            <button
              type="button"
              onClick={() => navigate('/tickets')}
              className="btn-secondary"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={createTicketMutation.isLoading}
              className="btn-primary inline-flex items-center"
            >
              {createTicketMutation.isLoading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Creating...
                </>
              ) : (
                <>
                  <TicketIcon className="h-4 w-4 mr-2" />
                  Create Ticket
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default CreateTicket;