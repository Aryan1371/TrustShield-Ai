import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Settings, BarChart3, Users, FileText, Shield,
  TrendingUp, AlertTriangle, CheckCircle2, XCircle,
  Clock, RefreshCw, ChevronDown, Activity
} from 'lucide-react';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import { adminService } from '../services/api';

const statusColors = {
  Submitted: 'bg-blue-500/15 text-blue-400 border-blue-500/30',
  'Under Review': 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  Verified: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  Dismissed: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
};

export default function AdminDashboard({ user, t, lang }) {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [reports, setReports] = useState([]);
  const [activeTab, setActiveTab] = useState('overview'); // overview, users, reports
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState({});

  useEffect(() => {
    if (user?.is_admin) {
      fetchAll();
    }
  }, [user]);

  const fetchAll = async () => {
    setLoading(true);
    try {
      const [statsRes, usersRes, reportsRes] = await Promise.all([
        adminService.getStats(),
        adminService.getUsers({}),
        adminService.getReports({ limit: 50 }),
      ]);
      setStats(statsRes.data);
      setUsers(usersRes.data || []);
      setReports(reportsRes.data || []);
    } catch (err) {
      console.error('Admin data fetch error', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRoleToggle = async (userId, currentAdmin) => {
    setUpdating(prev => ({ ...prev, [userId]: true }));
    try {
      await adminService.updateUserRole(userId, !currentAdmin);
      setUsers(prev => prev.map(u =>
        u.id === userId ? { ...u, is_admin: !currentAdmin } : u
      ));
    } catch (err) {
      console.error('Role update failed', err);
      alert(err.response?.data?.detail || 'Failed to update user role.');
    } finally {
      setUpdating(prev => ({ ...prev, [userId]: false }));
    }
  };

  const handleStatusUpdate = async (reportId, newStatus) => {
    setUpdating(prev => ({ ...prev, [`r${reportId}`]: true }));
    try {
      await adminService.updateReportStatus(reportId, { status: newStatus });
      setReports(prev => prev.map(r =>
        r.id === reportId ? { ...r, status: newStatus } : r
      ));
    } catch (err) {
      console.error('Status update failed', err);
    } finally {
      setUpdating(prev => ({ ...prev, [`r${reportId}`]: false }));
    }
  };

  if (!user || !user.is_admin) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center space-y-4">
        <Shield className="w-12 h-12 text-slate-600 mx-auto" />
        <h2 className="text-xl font-bold text-white">Administrator Access Required</h2>
        <p className="text-xs text-slate-400">This section is restricted to authorized system administrators only.</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20 text-center">
        <RefreshCw className="w-8 h-8 animate-spin text-blue-400 mx-auto" />
        <p className="text-xs text-slate-400 mt-3">Loading Command Center intelligence...</p>
      </div>
    );
  }

  const CHART_COLORS = ['#3b82f6', '#06b6d4', '#10b981', '#f59e0b', '#f43f5e', '#8b5cf6'];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white flex items-center gap-2.5">
            <Settings className="w-7 h-7 text-cyan-400" />
            Admin Command Center
          </h1>
          <p className="text-xs text-slate-400 mt-1">System-wide threat intelligence, user management, and moderation queue.</p>
        </div>
        <button
          onClick={fetchAll}
          className="p-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors self-start"
        >
          <RefreshCw className="w-5 h-5" />
        </button>
      </div>

      {/* Tab Navigation */}
      <div className="flex items-center gap-1 mb-8 bg-[#0d1635] border border-slate-800 rounded-xl p-1 w-fit">
        {[
          { key: 'overview', icon: BarChart3, label: 'Analytics' },
          { key: 'users', icon: Users, label: 'Users & Roles' },
          { key: 'reports', icon: FileText, label: 'Moderation Queue' },
        ].map(tab => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
              activeTab === tab.key
                ? 'bg-blue-600/20 text-blue-300 border border-blue-500/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {/* TAB: ANALYTICS OVERVIEW */}
      {activeTab === 'overview' && stats && (
        <div className="space-y-8">
          {/* KPI Stats Cards */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {[
              { label: 'Total Scans', value: stats.total_scans, icon: Activity, color: 'text-blue-400' },
              { label: 'High Risk', value: stats.high_risk_scans, icon: AlertTriangle, color: 'text-rose-400' },
              { label: 'Total Reports', value: stats.total_reports, icon: FileText, color: 'text-cyan-400' },
              { label: 'Pending Review', value: stats.pending_reports, icon: Clock, color: 'text-amber-400' },
              { label: 'Verified', value: stats.verified_reports, icon: CheckCircle2, color: 'text-emerald-400' },
              { label: 'Total Users', value: stats.total_users, icon: Users, color: 'text-purple-400' },
            ].map((kpi, idx) => (
              <div key={idx} className="bg-[#0d1635] border border-slate-800 rounded-2xl p-4 text-center">
                <kpi.icon className={`w-5 h-5 mx-auto mb-2 ${kpi.color}`} />
                <div className="text-2xl font-black text-white">{kpi.value}</div>
                <div className="text-[10px] text-slate-400 font-semibold uppercase tracking-wider mt-0.5">{kpi.label}</div>
              </div>
            ))}
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* 7-Day Activity */}
            <div className="bg-[#0d1635] border border-slate-800 rounded-2xl p-5">
              <h3 className="text-sm font-bold text-white mb-4 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-blue-400" />
                7-Day Scan & Report Velocity
              </h3>
              <ResponsiveContainer width="100%" height={240}>
                <LineChart data={stats.activity_7_days}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="date" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} />
                  <Tooltip
                    contentStyle={{ background: '#0d1635', border: '1px solid #1e293b', borderRadius: 12, fontSize: 11 }}
                    labelStyle={{ color: '#94a3b8' }}
                  />
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                  <Line type="monotone" dataKey="scans" stroke="#3b82f6" strokeWidth={2} dot={{ fill: '#3b82f6', r: 3 }} name="Scans" />
                  <Line type="monotone" dataKey="reports" stroke="#f59e0b" strokeWidth={2} dot={{ fill: '#f59e0b', r: 3 }} name="Reports" />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Scan Type Distribution */}
            <div className="bg-[#0d1635] border border-slate-800 rounded-2xl p-5">
              <h3 className="text-sm font-bold text-white mb-4 flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-cyan-400" />
                Scan Type Distribution
              </h3>
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={stats.scan_types_distribution}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} />
                  <Tooltip
                    contentStyle={{ background: '#0d1635', border: '1px solid #1e293b', borderRadius: 12, fontSize: 11 }}
                  />
                  <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                    {(stats.scan_types_distribution || []).map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Risk Level Pie */}
          <div className="bg-[#0d1635] border border-slate-800 rounded-2xl p-5 max-w-md mx-auto">
            <h3 className="text-sm font-bold text-white mb-4 text-center">Risk Level Distribution</h3>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={stats.risk_levels_distribution}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={80}
                  paddingAngle={3}
                  dataKey="count"
                >
                  {(stats.risk_levels_distribution || []).map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color || CHART_COLORS[index]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: '#0d1635', border: '1px solid #1e293b', borderRadius: 12, fontSize: 11 }}
                />
                <Legend wrapperStyle={{ fontSize: 11 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* TAB: USERS & ROLES */}
      {activeTab === 'users' && (
        <div className="bg-[#0d1635] border border-slate-800 rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-900/80 text-slate-400 uppercase tracking-wider">
                <tr>
                  <th className="px-5 py-3">User</th>
                  <th className="px-5 py-3">Email</th>
                  <th className="px-5 py-3 text-center">Scans</th>
                  <th className="px-5 py-3 text-center">Role</th>
                  <th className="px-5 py-3">Joined</th>
                  <th className="px-5 py-3 text-center">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {users.map(u => (
                  <tr key={u.id} className="hover:bg-slate-800/30 transition-colors">
                    <td className="px-5 py-3 font-semibold text-white whitespace-nowrap">
                      {u.full_name}
                    </td>
                    <td className="px-5 py-3 text-slate-300 font-mono whitespace-nowrap">
                      {u.email}
                    </td>
                    <td className="px-5 py-3 text-center text-slate-300">
                      {u.scan_count}
                    </td>
                    <td className="px-5 py-3 text-center">
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                        u.is_admin
                          ? 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30'
                          : 'bg-slate-800 text-slate-400 border-slate-700'
                      }`}>
                        {u.is_admin ? 'ADMIN' : 'USER'}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-slate-500 whitespace-nowrap">
                      {new Date(u.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-5 py-3 text-center">
                      <button
                        onClick={() => handleRoleToggle(u.id, u.is_admin)}
                        disabled={updating[u.id] || u.id === user.id}
                        className={`px-3 py-1 rounded-lg text-[10px] font-semibold transition-all ${
                          u.id === user.id
                            ? 'bg-slate-800 text-slate-600 cursor-not-allowed'
                            : u.is_admin
                            ? 'bg-rose-500/10 text-rose-400 hover:bg-rose-500/20 border border-rose-500/30'
                            : 'bg-cyan-500/10 text-cyan-400 hover:bg-cyan-500/20 border border-cyan-500/30'
                        }`}
                      >
                        {u.id === user.id ? 'Self' : (u.is_admin ? 'Revoke Admin' : 'Make Admin')}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB: MODERATION QUEUE */}
      {activeTab === 'reports' && (
        <div className="space-y-4">
          {reports.length === 0 ? (
            <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-12 text-center space-y-3">
              <FileText className="w-10 h-10 text-slate-600 mx-auto" />
              <h3 className="text-base font-bold text-white">No reports in queue</h3>
            </div>
          ) : (
            reports.map(report => (
              <div key={report.id} className="bg-[#0d1635] border border-slate-800 rounded-2xl p-5">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3">
                  <div className="flex items-center gap-3 flex-wrap">
                    <span className="font-mono text-xs text-cyan-400 font-bold bg-cyan-500/10 px-2.5 py-1 rounded-lg border border-cyan-500/30">
                      {report.reference_id}
                    </span>
                    <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold border ${statusColors[report.status]}`}>
                      {report.status}
                    </span>
                    <span className="text-[11px] text-slate-500">{report.category}</span>
                  </div>
                  <span className="text-[11px] text-slate-500">
                    {new Date(report.created_at).toLocaleString()}
                  </span>
                </div>

                <p className="text-xs text-slate-300 leading-relaxed line-clamp-3 mb-4">
                  {report.description}
                </p>

                {/* Quick Moderation Actions */}
                <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-slate-800/80">
                  <span className="text-[10px] text-slate-500 mr-2">Set Status:</span>
                  {['Under Review', 'Verified', 'Dismissed'].map(st => (
                    <button
                      key={st}
                      onClick={() => handleStatusUpdate(report.id, st)}
                      disabled={updating[`r${report.id}`] || report.status === st}
                      className={`px-3 py-1 rounded-lg text-[10px] font-semibold transition-all border ${
                        report.status === st
                          ? 'bg-slate-700 text-slate-500 cursor-default border-slate-600'
                          : st === 'Verified'
                          ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30 hover:bg-emerald-500/20'
                          : st === 'Dismissed'
                          ? 'bg-slate-800 text-slate-400 border-slate-700 hover:bg-slate-700'
                          : 'bg-amber-500/10 text-amber-400 border-amber-500/30 hover:bg-amber-500/20'
                      }`}
                    >
                      {st}
                    </button>
                  ))}
                </div>
              </div>
            ))
          )}
        </div>
      )}

    </div>
  );
}

