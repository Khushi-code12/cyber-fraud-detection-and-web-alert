'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useApi } from '@/hooks/useApi';
import Card from '@/components/Card';
import Alert from '@/components/Alert';
import Badge from '@/components/Badge';

export default function MonitoringPage() {
  const { get } = useApi();
  const [metrics, setMetrics] = useState(null);
  const [slowEndpoints, setSlowEndpoints] = useState([]);
  const [errorEndpoints, setErrorEndpoints] = useState([]);
  const [metricsOverTime, setMetricsOverTime] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedEndpoint, setSelectedEndpoint] = useState(null);
  const [hours, setHours] = useState(1);

  useEffect(() => {
    fetchMetrics();
  }, [hours]);

  const fetchMetrics = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch metrics summary
      const metricsRes = await get(`/monitoring/metrics?hours=${hours}`);
      if (metricsRes.data) {
        setMetrics(metricsRes.data);
      }

      // Fetch slow endpoints
      const slowRes = await get('/monitoring/slow-endpoints');
      if (slowRes.data) {
        setSlowEndpoints(slowRes.data);
      }

      // Fetch high error endpoints
      const errorRes = await get('/monitoring/high-error-endpoints');
      if (errorRes.data) {
        setErrorEndpoints(errorRes.data);
      }

      // Fetch metrics over time
      const timeRes = await get(`/monitoring/metrics-over-time?hours=${hours}`);
      if (timeRes.data) {
        setMetricsOverTime(timeRes.data);
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch monitoring data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
            <p className="mt-4 text-slate-300">Loading performance metrics...</p>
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
          <h1 className="text-4xl font-bold text-white mb-2">Performance Monitoring</h1>
          <p className="text-slate-400">Real-time system performance metrics and analytics</p>
          <div className="mt-4">
            <Link href="/alerts" className="text-blue-400 hover:text-blue-300 text-sm font-medium">
              View Performance Alerts →
            </Link>
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <Alert type="error" message={error} className="mb-6" />
        )}

        {/* Time Range Selector */}
        <div className="mb-6 flex gap-2">
          {[1, 6, 24].map((h) => (
            <button
              key={h}
              onClick={() => setHours(h)}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                hours === h
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              Last {h}h
            </button>
          ))}
        </div>

        {/* Metrics Summary */}
        {metrics && metrics.data && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">Total Requests</p>
                <p className="text-3xl font-bold text-white">{metrics.data.total_requests}</p>
              </div>
            </Card>

            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">Total Errors</p>
                <p className="text-3xl font-bold text-red-400">{metrics.data.total_errors}</p>
              </div>
            </Card>

            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">Error Rate</p>
                <p className="text-3xl font-bold text-orange-400">
                  {(metrics.data.overall_error_rate * 100).toFixed(2)}%
                </p>
              </div>
            </Card>

            <Card className="bg-slate-800 border-slate-700">
              <div className="p-6">
                <p className="text-slate-400 text-sm font-medium mb-2">Avg Response Time</p>
                <p className="text-3xl font-bold text-green-400">
                  {metrics.data.average_response_time_ms.toFixed(0)}ms
                </p>
              </div>
            </Card>
          </div>
        )}

        {/* Endpoints Performance */}
        {metrics && metrics.data && metrics.data.endpoints && (
          <Card className="bg-slate-800 border-slate-700 mb-8">
            <div className="p-6">
              <h2 className="text-xl font-bold text-white mb-4">Endpoint Performance</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-700">
                      <th className="text-left py-3 px-4 text-slate-400 font-medium">Endpoint</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Requests</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Avg (ms)</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Min (ms)</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Max (ms)</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Errors</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Error Rate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metrics.data.endpoints.map((endpoint, idx) => (
                      <tr
                        key={idx}
                        className="border-b border-slate-700 hover:bg-slate-700/50 cursor-pointer transition-colors"
                        onClick={() => setSelectedEndpoint(endpoint)}
                      >
                        <td className="py-3 px-4 text-white font-mono text-xs">
                          <span className="bg-slate-700 px-2 py-1 rounded">
                            {endpoint.method}
                          </span>
                          {' '}
                          {endpoint.endpoint}
                        </td>
                        <td className="text-right py-3 px-4 text-slate-300">
                          {endpoint.request_count}
                        </td>
                        <td className="text-right py-3 px-4 text-slate-300">
                          {endpoint.avg_response_time_ms.toFixed(2)}
                        </td>
                        <td className="text-right py-3 px-4 text-slate-300">
                          {endpoint.min_response_time_ms.toFixed(2)}
                        </td>
                        <td className="text-right py-3 px-4 text-slate-300">
                          {endpoint.max_response_time_ms.toFixed(2)}
                        </td>
                        <td className="text-right py-3 px-4">
                          <span className={endpoint.error_count > 0 ? 'text-red-400' : 'text-green-400'}>
                            {endpoint.error_count}
                          </span>
                        </td>
                        <td className="text-right py-3 px-4">
                          <Badge
                            type={endpoint.error_rate > 0.05 ? 'error' : 'success'}
                            label={`${(endpoint.error_rate * 100).toFixed(2)}%`}
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </Card>
        )}

        {/* Slow Endpoints */}
        {slowEndpoints.length > 0 && (
          <Card className="bg-slate-800 border-slate-700 mb-8">
            <div className="p-6">
              <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <span className="w-3 h-3 bg-yellow-500 rounded-full"></span>
                Slow Endpoints
              </h2>
              <div className="space-y-3">
                {slowEndpoints.map((endpoint, idx) => (
                  <div key={idx} className="bg-slate-700/50 p-4 rounded-lg">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <p className="text-white font-mono text-sm">
                          <span className="bg-slate-600 px-2 py-1 rounded">
                            {endpoint.method}
                          </span>
                          {' '}
                          {endpoint.endpoint}
                        </p>
                      </div>
                      <Badge type="warning" label={`${endpoint.avg_response_time_ms.toFixed(0)}ms`} />
                    </div>
                    <p className="text-slate-400 text-xs">
                      {endpoint.request_count} requests in last hour
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        )}

        {/* High Error Rate Endpoints */}
        {errorEndpoints.length > 0 && (
          <Card className="bg-slate-800 border-slate-700 mb-8">
            <div className="p-6">
              <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <span className="w-3 h-3 bg-red-500 rounded-full"></span>
                High Error Rate Endpoints
              </h2>
              <div className="space-y-3">
                {errorEndpoints.map((endpoint, idx) => (
                  <div key={idx} className="bg-slate-700/50 p-4 rounded-lg">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <p className="text-white font-mono text-sm">
                          <span className="bg-slate-600 px-2 py-1 rounded">
                            {endpoint.method}
                          </span>
                          {' '}
                          {endpoint.endpoint}
                        </p>
                      </div>
                      <Badge type="error" label={`${(endpoint.error_rate * 100).toFixed(2)}%`} />
                    </div>
                    <p className="text-slate-400 text-xs">
                      {endpoint.error_count} errors out of {endpoint.total_requests} requests
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        )}

        {/* Metrics Over Time */}
        {metricsOverTime.length > 0 && (
          <Card className="bg-slate-800 border-slate-700">
            <div className="p-6">
              <h2 className="text-xl font-bold text-white mb-4">Metrics Over Time</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-700">
                      <th className="text-left py-3 px-4 text-slate-400 font-medium">Time</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Requests</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Avg Response (ms)</th>
                      <th className="text-right py-3 px-4 text-slate-400 font-medium">Errors</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metricsOverTime.map((metric, idx) => (
                      <tr key={idx} className="border-b border-slate-700 hover:bg-slate-700/50">
                        <td className="py-3 px-4 text-slate-300 text-xs">
                          {new Date(metric.timestamp).toLocaleString()}
                        </td>
                        <td className="text-right py-3 px-4 text-slate-300">
                          {metric.request_count}
                        </td>
                        <td className="text-right py-3 px-4 text-slate-300">
                          {metric.avg_response_time_ms.toFixed(2)}
                        </td>
                        <td className="text-right py-3 px-4">
                          <span className={metric.error_count > 0 ? 'text-red-400' : 'text-green-400'}>
                            {metric.error_count}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </Card>
        )}

        {/* Empty State */}
        {!metrics && !slowEndpoints.length && !errorEndpoints.length && (
          <Card className="bg-slate-800 border-slate-700">
            <div className="p-12 text-center">
              <p className="text-slate-400">No performance data available yet</p>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
