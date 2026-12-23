/**
 * Analytics Dashboard component with charts and metrics.
 */
import React, { useState, useEffect } from 'react';
import { useAnalytics } from '../hooks/useAnalytics';
import { useWorkspaces } from '../hooks/useWorkspaces';
import {
  TrendingUp, TrendingDown, MessageSquare, CheckCircle, AlertTriangle,
  Users, Clock, DollarSign, Database, Loader2, Calendar
} from 'lucide-react';
import { clsx } from 'clsx';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, AreaChart, Area
} from 'recharts';

interface AnalyticsDashboardProps {
  orgId?: number;
  chatbotId?: number;
}

export const AnalyticsDashboard: React.FC<AnalyticsDashboardProps> = ({ orgId: propOrgId, chatbotId: propChatbotId }) => {
  const { currentWorkspace } = useWorkspaces();
  const orgId = propOrgId ?? 1; // Default to org 1 for now
  const chatbotId = propChatbotId ?? currentWorkspace?.id ?? null;

  const { summary, timeseries, metrics, isLoading, fetchSummary, fetchTimeseries, fetchChatbotAnalytics } = useAnalytics(orgId, chatbotId);

  const [timeRange, setTimeRange] = useState(30);
  const [interval, setInterval] = useState<'hour' | 'day' | 'week'>('day');

  useEffect(() => {
    if (chatbotId) {
      fetchChatbotAnalytics(timeRange);
    } else if (orgId) {
      fetchSummary({ days: timeRange });
      fetchTimeseries({ days: timeRange, interval });
    }
  }, [chatbotId, orgId, timeRange, interval, fetchSummary, fetchTimeseries, fetchChatbotAnalytics]);

  // Mock top unanswered questions for demo
  const topUnanswered = [
    { question: 'How do I reset my password?', count: 45, lastAsked: '2 hours ago' },
    { question: 'What are your pricing plans?', count: 38, lastAsked: '5 hours ago' },
    { question: 'How to integrate with Slack?', count: 32, lastAsked: '1 day ago' },
    { question: 'API rate limits?', count: 28, lastAsked: '3 hours ago' },
    { question: 'Data export options?', count: 24, lastAsked: '6 hours ago' },
  ];

  const formatNumber = (num: number) => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const formatCurrency = (num: number) => {
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 4 }).format(num);
  };

  const metricCards = metrics ? [
    { label: 'Total Queries', value: formatNumber(metrics.totalQueries), icon: MessageSquare, color: 'text-blue-600 bg-blue-100', trend: '+12%', trendIcon: TrendingUp },
    { label: 'Resolution Rate', value: `${metrics.resolutionRate.toFixed(1)}%`, icon: CheckCircle, color: 'text-green-600 bg-green-100', trend: '+2.1%', trendIcon: TrendingUp },
    { label: 'Fallback Rate', value: `${metrics.fallbackRate.toFixed(1)}%`, icon: AlertTriangle, color: 'text-yellow-600 bg-yellow-100', trend: '-0.5%', trendIcon: TrendingDown },
    { label: 'Handoff Rate', value: `${metrics.handoffRate.toFixed(1)}%`, icon: Users, color: 'text-purple-600 bg-purple-100', trend: '+0.3%', trendIcon: TrendingUp },
    { label: 'Avg Latency', value: `${Math.round(metrics.avgLatencyMs)}ms`, icon: Clock, color: 'text-orange-600 bg-orange-100', trend: '-15ms', trendIcon: TrendingDown },
    { label: 'Total Cost', value: formatCurrency(metrics.totalCostUsd), icon: DollarSign, color: 'text-gray-600 bg-gray-100', trend: '+$0.023', trendIcon: TrendingUp },
  ] : [];

  if (!chatbotId && !orgId) {
    return (
      <div className="text-center p-8 text-gray-500">
        <Database className="w-12 h-12 mx-auto mb-4 text-gray-300" />
        <p>Select a workspace to view analytics</p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Analytics</h2>
          <p className="text-gray-500 mt-1">{chatbotId ? currentWorkspace?.name : 'Organization Overview'}</p>
        </div>
        <div className="flex items-center gap-4">
          <div className="relative">
            <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <select value={timeRange} onChange={(e) => setTimeRange(parseInt(e.target.value))} className="input pl-10 pr-8 appearance-none">
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
            </select>
          </div>
          <select value={interval} onChange={(e) => setInterval(e.target.value as 'hour' | 'day' | 'week')} className="input">
            <option value="hour">Hourly</option>
            <option value="day">Daily</option>
            <option value="week">Weekly</option>
          </select>
        </div>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 mb-6">
        {metricCards.map((metric, index) => (
          <div key={index} className="card p-6 hover:shadow-md transition-shadow">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{metric.label}</p>
                <p className="text-3xl font-bold text-gray-900 mt-1">{metric.value}</p>
                <div className="flex items-center gap-1 mt-2 text-sm">
                  <metric.trendIcon className={clsx('w-4 h-4', metric.trend.startsWith('+') || metric.trend.startsWith('-') && metric.label.includes('Fallback') || metric.label.includes('Latency') ? 'text-green-600' : 'text-red-600')} />
                  <span className={clsx('font-medium', metric.trend.startsWith('+') || metric.trend.startsWith('-') && metric.label.includes('Fallback') || metric.label.includes('Latency') ? 'text-green-600' : 'text-red-600')}>
                    {metric.trend}
                  </span>
                  <span className="text-gray-500">vs last period</span>
                </div>
              </div>
              <div className={clsx('p-3 rounded-xl', metric.color)}>
                <metric.icon className="w-6 h-6" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Query Volume Over Time */}
        <div className="card p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Query Volume Over Time</h3>
          <div className="h-72">
            {isLoading ? (
              <div className="flex items-center justify-center h-full">
                <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
              </div>
            ) : timeseries.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeseries}>
                  <defs>
                    <linearGradient id="colorVolume" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis
                    dataKey="timestamp"
                    tickFormatter={(value) => new Date(value).toLocaleDateString()}
                    stroke="#9ca3af"
                    fontSize={12}
                  />
                  <YAxis stroke="#9ca3af" fontSize={12} />
                  <Tooltip
                    formatter={(...args: any[]) => [formatNumber((args[0] as number) ?? 0), 'Queries']}
                    contentStyle={{ backgroundColor: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px' }}
                  />
                  <Area
                    type="monotone"
                    dataKey="count"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#colorVolume)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-500">
                <p>No data available for this period</p>
              </div>
            )}
          </div>
        </div>

        {/* Event Types Distribution */}
        <div className="card p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Event Distribution</h3>
          <div className="h-72">
            {summary ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={Object.entries(summary.events_by_type).map(([name, value]) => ({ name: name.replace(/_/g, ' '), value }))}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={2}
                    dataKey="value"
                    nameKey="name"
                    label={({ name, percent }) => `${name} ${((percent ?? 0) * 100).toFixed(0)}%`}
                    labelLine={false}
                  >
                    {Object.entries(summary.events_by_type).map((_, index) => (
                      <Cell key={`cell-${index}`} fill={['#3b82f6', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#f97316', '#ec4899'][index % 8]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(...args: any[]) => [formatNumber((args[0] as number) ?? 0), 'Events']} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-500">
                <p>No data available</p>
              </div>
            )}
          </div>
        </div>

        {/* Resolution Rate Trend */}
        <div className="card p-6 lg:col-span-2">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Resolution & Handoff Rates</h3>
          <div className="h-72">
            {isLoading ? (
              <div className="flex items-center justify-center h-full">
                <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={[
                  { name: 'Resolution', value: metrics?.resolutionRate || 0 },
                  { name: 'Fallback', value: metrics?.fallbackRate || 0 },
                  { name: 'Handoff', value: metrics?.handoffRate || 0 },
                ]}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                  <XAxis dataKey="name" stroke="#9ca3af" fontSize={12} />
                  <YAxis stroke="#9ca3af" fontSize={12} domain={[0, 100]} />
                  <Tooltip
                    formatter={(...args: any[]) => [`${((args[0] as number) ?? 0).toFixed(1)}%`, 'Rate']}
                    contentStyle={{ backgroundColor: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px' }}
                  />
                  <Line
                    type="monotone"
                    dataKey="value"
                    stroke="#22c55e"
                    strokeWidth={3}
                    dot={{ r: 6, strokeWidth: 2 }}
                    activeDot={{ r: 8, strokeWidth: 3 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      {/* Top Unanswered Questions */}
      <div className="card">
        <div className="p-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-yellow-600" />
            Top Unanswered Questions
          </h3>
        </div>
        <div className="divide-y divide-gray-200">
          {topUnanswered.map((item, index) => (
            <div key={index} className="p-4 hover:bg-gray-50 flex items-center justify-between">
              <div className="flex-1">
                <p className="font-medium text-gray-900">{item.question}</p>
                <p className="text-sm text-gray-500">Asked {item.count} times • Last asked: {item.lastAsked}</p>
              </div>
              <span className="badge-primary">{item.count} occurrences</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};