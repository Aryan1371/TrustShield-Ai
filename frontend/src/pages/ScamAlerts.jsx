import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  ShieldAlert, Search, Filter, ChevronRight, 
  AlertTriangle, ExternalLink, RefreshCw 
} from 'lucide-react';
import { alertService } from '../services/api';

export default function ScamAlerts({ t, lang }) {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [categories, setCategories] = useState([]);

  const fetchAlerts = async () => {
    setLoading(true);
    try {
      const params = {};
      if (search.trim()) params.search = search.trim();
      if (categoryFilter !== 'all') params.category = categoryFilter;

      const res = await alertService.getAlerts(params);
      const data = res.data.alerts || [];
      setAlerts(data);

      // Extract unique categories
      const cats = [...new Set(data.map(a => a.category))];
      setCategories(cats);
    } catch (err) {
      console.error('Failed to fetch alerts', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, [categoryFilter]);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchAlerts();
  };

  const riskColors = {
    high: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    medium: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    low: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

      {/* Header */}
      <div className="text-center space-y-3 mb-10">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs font-semibold">
          <ShieldAlert className="w-3.5 h-3.5" />
          <span>Official Intelligence Registry</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-white">
          {t.alerts.title}
        </h1>
        <p className="text-sm text-slate-400 max-w-xl mx-auto">
          {t.alerts.subtitle}
        </p>
      </div>

      {/* Search & Filter Bar */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 mb-8">
        <form onSubmit={handleSearch} className="flex-1 relative">
          <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
            <Search className="w-4 h-4 text-slate-500" />
          </div>
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t.alerts.searchPlaceholder}
            className="w-full bg-[#0d1635] border border-slate-800 rounded-xl pl-11 pr-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
          />
        </form>
        <div className="flex items-center gap-1.5 bg-[#0d1635] border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-300">
          <Filter className="w-3.5 h-3.5 text-blue-400" />
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="bg-transparent text-white focus:outline-none"
          >
            <option value="all" className="bg-[#0d1635]">{t.alerts.filterAll}</option>
            {categories.map(cat => (
              <option key={cat} value={cat} className="bg-[#0d1635]">{cat}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Alert Cards */}
      {loading ? (
        <div className="py-20 text-center">
          <RefreshCw className="w-8 h-8 animate-spin text-blue-400 mx-auto" />
        </div>
      ) : alerts.length === 0 ? (
        <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-12 text-center space-y-3">
          <ShieldAlert className="w-10 h-10 text-slate-600 mx-auto" />
          <h3 className="text-base font-bold text-white">No advisories found</h3>
          <p className="text-xs text-slate-400">Try adjusting your search query or filters.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {alerts.map(alert => (
            <Link
              key={alert.id}
              to={`/alerts/${alert.id}`}
              className="group bg-[#0d1635] border border-slate-800 rounded-2xl p-5 hover:border-slate-700 hover:shadow-lg hover:shadow-blue-950/20 transition-all"
            >
              <div className="flex items-center justify-between mb-3">
                <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold uppercase border ${riskColors[alert.risk_level] || riskColors.high}`}>
                  {alert.risk_level} risk
                </span>
                <span className="text-[10px] text-slate-500">
                  {new Date(alert.created_at).toLocaleDateString()}
                </span>
              </div>

              <h3 className="text-base font-bold text-white group-hover:text-blue-300 transition-colors mb-2 leading-snug">
                {alert.title}
              </h3>

              <div className="mb-3">
                <span className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-medium">
                  {alert.category}
                </span>
              </div>

              <p className="text-xs text-slate-400 leading-relaxed line-clamp-3 mb-4">
                {alert.description}
              </p>

              <div className="flex items-center justify-between pt-3 border-t border-slate-800/80">
                <span className="text-[10px] text-slate-500">Source: {alert.source_name}</span>
                <span className="text-xs text-blue-400 font-semibold flex items-center gap-1 group-hover:gap-2 transition-all">
                  {t.alerts.readMore}
                  <ChevronRight className="w-3.5 h-3.5" />
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}

    </div>
  );
}

