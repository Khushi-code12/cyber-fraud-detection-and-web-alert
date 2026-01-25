'use client';

import { useState, useEffect } from 'react';
import { useApi } from '@/hooks/useApi';
import Card from '@/components/Card';
import Alert from '@/components/Alert';
import Badge from '@/components/Badge';
import Button from '@/components/Button';

export default function AlertsPage() {
  const { get, post } = useApi();
  const [activeAlerts, setActiveAlerts] = useState([]);
  const [alertHistory, setAlertHistory] = useState([]);
  const [alertSummary, setAlertSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [tab, setTab] = useState('active');
  const [acknowledging, setAcknowledging] = useState(null);

  useEffect(() => {
    fetchAlerts();
  }, [tab]);

  const fetchAlerts = async () => {
    try {
      setLoading(true);
      setError(null);

      if (tab === 'active') {
        // Fetch active alerts
        const res = await get('/monitoring/alerts/active');
        if (res.data) {
          setActiveAlerts(res.data.alerts || []);
        }
      } else if (tab === 'history') {
        // Fetch alert history
        const res = await get('/monitoring/alerts/history?hours=24&limit=100');
        if (res.data) {
          setAlertHistory(res.data.alerts || []);
        }
      }

      // Fetch alert summary
      const summaryRes = await get('/monitoring/alerts/summary');
      if (summaryRes.data) {
        setAlertSummary(summaryRes.data);
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch alerts');
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async (alertId) => {
    try {
      setAcknowledging(alertId);
      await post(`/monitoring/alerts/${alertId}/acknowledge`, {});
      
      // Remove from active alerts
      setActiveAlerts(activeAlerts.filter(a => a.id !== alertId));
      
      // Refresh summary
      const summaryRes = await get('/monitoring/alerts/summary');
      if (summaryRes.data) {
        setAlertSummary(summaryRes.data);
      }
    } catch (err) {
      setError(err.message || 'Failed to acknowledge alert');
    } finally {
      setAcknowledging(null);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical':
        return 'error';
      case 'warning':
        return 'warning';
      default:
        return 'info';
    }
  };

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'critical':
        return '🔴';
      case 'warning':
        return '🟡';
      default:
        return '🔵';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
            <p className="mt-4 text-slate-300">Loading alerts...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">Performance Alerts</h1>
          <p className="text-slate-400">Monitor and manage system performance alerts</p>
        </div>

        {/* Error Alert */}
        {error && (
          <Alert type="error" message={error} className="mb-6" />
        )}

        {/* Alert Summary */}
        {alertSummary && alertSummary.data && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">Total Unacknowledged</p>
                <p className="text-3xl font-bold text-red-400">
                  {alertSummary.data.total_unacknowledged}
                </p>
              </div>
            </Card>

            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">By Severity</p>
                <div className="space-y-1">
                  {Object.entries(alertSummary.data.by_severity || {}).map(([severity, count]) => (
                    <div key={severity} className="flex justify-between text-sm">
                      <span className="text-slate-300 capitalize">{severity}:</span>
                      <span className="text-white font-medium">{count}</span>
                    </div>
                  ))}
                </div>
              </div>
            </Card>

            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">By Type</p>
                <div className="space-y-1">
                  {Object.entries(alertSummary.data.by_type || {}).map(([type, count]) => (
                    <div key={type} className="flex justify-between text-sm">
                      <span className="text-slate-300">{type}:</span>
                      <span className="text-white font-medium">{count}</span>
                    </div>
                  ))}
                </div>
              </div>
            </Card>
          </div>
        )}

        {/* Tabs */}
        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setTab('active')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              tab === 'active'
                ? 'bg-blue-600 text-white'
                : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
            }`}
          >
            Active Alerts ({activeAlerts.length})
          </button>
          <button
            onClick={() => setTab('history')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              tab === 'history'
                ? 'bg-blue-600 text-white'
                : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
            }`}
          >
            History
          </button>
        </div>

        {/* Active Alerts */}
        {tab === 'active' && (
          <div>
            {activeAlerts.length > 0 ? (
              <div className="space-y-4">
                {activeAlerts.map((alert) => (
                  <Card key={alert.id} className="bg-slate-800 border-slate-700">
                    <div className="p-6">
                      <div className="flex justify-between items-start mb-4">
                        <div className="flex items-start gap-3 flex-1">
                          <span className="text-2xl">{getSeverityIcon(alert.severity)}</span>
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <h3 className="text-lg font-bold text-white">
                                {alert.message}
                              </h3>
                              <Badge
                                type={getSeverityColor(alert.severity)}
                                label={alert.severity.toUpperCase()}
                              />
                            </div>
                            <p className="text-slate-400 text-sm mb-2">
                              Type: <span className="text-slate-300">{alert.alert_type}</span>
                            </p>
                            {alert.endpoint && (
                              <p className="text-slate-400 text-sm mb-2">
                                Endpoint: <span className="text-slate-300 font-mono">{alert.endpoint}</span>
                              </p>
                            )}
                            <div className="flex gap-4 text-sm">
                              <div>
                                <span className="text-slate-400">Threshold:</span>
                                <span className="text-slate-300 ml-2">{alert.threshold}</span>
                              </div>
                              <div>
                                <span className="text-slate-400">Actual:</span>
                                <span className="text-slate-300 ml-2">{alert.actual_value}</span>
                              </div>
                            </div>
                          </div>
                        </div>
                        <Button
                          variant="secondary"
                          onClick={() => handleAcknowledge(alert.id)}
                          disabled={acknowledging === alert.id}
                        >
                          {acknowledging === alert.id ? 'Acknowledging...' : 'Acknowledge'}
                        </Button>
                      </div>
                      <p className="text-slate-500 text-xs">
                        {new Date(alert.timestamp).toLocaleString()}
                      </p>
                    </div>
                  </Card>
                ))}
              </div>
            ) : (
              <Card className="bg-slate-800 border-slate-700">
                <div className="p-12 text-center">
                  <p className="text-slate-400">No active alerts</p>
                  <p className="text-slate-500 text-sm mt-2">System is performing normally</p>
                </div>
              </Card>
            )}
          </div>
        )}

        {/* Alert History */}
        {tab === 'history' && (
          <div>
            {alertHistory.length > 0 ? (
              <Card className="bg-slate-800 border-slate-700">
                <div className="p-6">
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-b border-slate-700">
                          <th className="text-left py-3 px-4 text-slate-400 font-medium">Type</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-medium">Severity</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-medium">Message</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-medium">Endpoint</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-medium">Timestamp</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-medium">Status</th>
                        </tr>
                      </thead>
                      <tbody>
                        {alertHistory.map((alert) => (
                          <tr key={alert.id} className="border-b border-slate-700 hover:bg-slate-700/50">
                            <td className="py-3 px-4 text-slate-300 text-xs">
                              {alert.alert_type}
                            </td>
                            <td className="py-3 px-4">
                              <Badge
                                type={getSeverityColor(alert.severity)}
                                label={alert.severity}
                              />
                            </td>
                            <td className="py-3 px-4 text-slate-300 text-xs max-w-xs truncate">
                              {alert.message}
                            </td>
                            <td className="py-3 px-4 text-slate-300 text-xs font-mono">
                              {alert.endpoint || '-'}
                            </td>
                            <td className="py-3 px-4 text-slate-400 text-xs">
                              {new Date(alert.timestamp).toLocaleString()}
                            </td>
                            <td className="py-3 px-4">
                              <Badge
                                type={alert.acknowledged ? 'success' : 'warning'}
                                label={alert.acknowledged ? 'Acknowledged' : 'Unacknowledged'}
                              />
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </Card>
            ) : (
              <Card className="bg-slate-800 border-slate-700">
                <div className="p-12 text-center">
                  <p className="text-slate-400">No alert history</p>
                </div>
              </Card>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
