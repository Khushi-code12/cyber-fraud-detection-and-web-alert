'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Card from '@/components/Card';
import Button from '@/components/Button';
import FormField from '@/components/FormField';
import Alert from '@/components/Alert';
import Badge from '@/components/Badge';

export default function AuditLogsPage() {
  const router = useRouter();
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [perPage, setPerPage] = useState(20);
  
  // Filter states
  const [filterUserId, setFilterUserId] = useState('');
  const [filterAction, setFilterAction] = useState('');
  const [filterStartDate, setFilterStartDate] = useState('');
  const [filterEndDate, setFilterEndDate] = useState('');
  const [showFilters, setShowFilters] = useState(false);

  // Fetch audit logs
  const fetchAuditLogs = async (pageNum = 1) => {
    try {
      setLoading(true);
      setError(null);

      const token = localStorage.getItem('access_token');
      if (!token) {
        router.push('/');
        return;
      }

      // Build query parameters
      const params = new URLSearchParams();
      params.append('page', pageNum);
      params.append('per_page', perPage);
      
      if (filterUserId) params.append('user_id', filterUserId);
      if (filterAction) params.append('action', filterAction);
      if (filterStartDate) params.append('start_date', filterStartDate);
      if (filterEndDate) params.append('end_date', filterEndDate);

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/audit/logs?${params}`,
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        }
      );

      if (response.status === 401) {
        router.push('/');
        return;
      }

      if (!response.ok) {
        throw new Error('Failed to fetch audit logs');
      }

      const data = await response.json();
      setLogs(data.logs || []);
      setTotalCount(data.total_count);
      setTotalPages(data.total_pages);
      setPage(pageNum);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching audit logs:', err);
    } finally {
      setLoading(false);
    }
  };

  // Initial load
  useEffect(() => {
    fetchAuditLogs(1);
  }, []);

  // Handle filter submission
  const handleFilterSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchAuditLogs(1);
  };

  // Handle clear filters
  const handleClearFilters = () => {
    setFilterUserId('');
    setFilterAction('');
    setFilterStartDate('');
    setFilterEndDate('');
    setPage(1);
    fetchAuditLogs(1);
  };

  // Format timestamp
  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  // Get status badge color
  const getStatusColor = (status) => {
    return status === 'success' ? 'green' : 'red';
  };

  // Get action badge color
  const getActionColor = (action) => {
    const colors = {
      'disable_user': 'red',
      'reset_password': 'orange',
      'view_dashboard': 'blue',
      'analyze_message': 'green',
      'export_analyses': 'purple',
      'view_notification_preferences': 'blue',
      'update_notification_preferences': 'blue',
      'logout': 'gray',
    };
    return colors[action] || 'gray';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">Audit Logs</h1>
          <p className="text-slate-400">Track all system activities and administrative actions</p>
        </div>

        {/* Error Alert */}
        {error && (
          <Alert type="error" message={error} className="mb-6" />
        )}

        {/* Filter Section */}
        <Card className="mb-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold text-white">Filters</h2>
            <button
              onClick={() => setShowFilters(!showFilters)}
              className="text-slate-400 hover:text-white transition-colors"
            >
              {showFilters ? '▼' : '▶'} {showFilters ? 'Hide' : 'Show'}
            </button>
          </div>

          {showFilters && (
            <form onSubmit={handleFilterSubmit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <FormField
                  label="Admin User ID"
                  type="text"
                  value={filterUserId}
                  onChange={(e) => setFilterUserId(e.target.value)}
                  placeholder="Filter by admin user ID"
                />
                <FormField
                  label="Action"
                  type="text"
                  value={filterAction}
                  onChange={(e) => setFilterAction(e.target.value)}
                  placeholder="e.g., disable_user, reset_password"
                />
                <FormField
                  label="Start Date"
                  type="date"
                  value={filterStartDate}
                  onChange={(e) => setFilterStartDate(e.target.value)}
                />
                <FormField
                  label="End Date"
                  type="date"
                  value={filterEndDate}
                  onChange={(e) => setFilterEndDate(e.target.value)}
                />
              </div>

              <div className="flex gap-2">
                <Button
                  onClick={handleFilterSubmit}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  Apply Filters
                </Button>
                <Button
                  onClick={handleClearFilters}
                  className="bg-slate-600 hover:bg-slate-700"
                >
                  Clear Filters
                </Button>
              </div>
            </form>
          )}
        </Card>

        {/* Results Summary */}
        <div className="mb-4 text-slate-400">
          Showing {logs.length} of {totalCount} audit logs
        </div>

        {/* Loading State */}
        {loading && (
          <Card className="text-center py-8">
            <p className="text-slate-400">Loading audit logs...</p>
          </Card>
        )}

        {/* Logs Table */}
        {!loading && logs.length > 0 && (
          <Card className="overflow-x-auto mb-6">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-300 font-semibold">Timestamp</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-semibold">Admin</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-semibold">Action</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-semibold">Resource</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-semibold">Status</th>
                  <th className="text-left py-3 px-4 text-slate-300 font-semibold">IP Address</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} className="border-b border-slate-700 hover:bg-slate-700/30 transition-colors">
                    <td className="py-3 px-4 text-slate-300 text-sm">
                      {formatTimestamp(log.timestamp)}
                    </td>
                    <td className="py-3 px-4 text-slate-300 text-sm font-mono">
                      {log.admin_id.substring(0, 8)}...
                    </td>
                    <td className="py-3 px-4">
                      <Badge color={getActionColor(log.action)}>
                        {log.action.replace(/_/g, ' ')}
                      </Badge>
                    </td>
                    <td className="py-3 px-4 text-slate-300 text-sm">
                      <div>{log.resource_type}</div>
                      <div className="text-slate-500 text-xs font-mono">
                        {log.resource_id.substring(0, 12)}...
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      <Badge color={getStatusColor(log.status)}>
                        {log.status}
                      </Badge>
                    </td>
                    <td className="py-3 px-4 text-slate-300 text-sm font-mono">
                      {log.ip_address || 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        )}

        {/* Empty State */}
        {!loading && logs.length === 0 && (
          <Card className="text-center py-8">
            <p className="text-slate-400">No audit logs found</p>
          </Card>
        )}

        {/* Pagination */}
        {!loading && totalPages > 1 && (
          <Card className="flex justify-between items-center">
            <div className="text-slate-400">
              Page {page} of {totalPages}
            </div>
            <div className="flex gap-2">
              <Button
                onClick={() => fetchAuditLogs(page - 1)}
                disabled={page === 1}
                className={page === 1 ? 'opacity-50 cursor-not-allowed' : ''}
              >
                Previous
              </Button>
              <Button
                onClick={() => fetchAuditLogs(page + 1)}
                disabled={page === totalPages}
                className={page === totalPages ? 'opacity-50 cursor-not-allowed' : ''}
              >
                Next
              </Button>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
