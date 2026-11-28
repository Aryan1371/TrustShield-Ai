import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  History, ShieldCheck, AlertTriangle, ShieldAlert, 
  Trash2, Download, Eye, Filter, RefreshCw, X 
} from 'lucide-react';
import { historyService, scannerService } from '../services/api';
import RiskReport from '../components/RiskReport';

export default function ScanHistory({ user, t, lang }) {
  const [scans, setScans] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [filterType, setFilterType] = useState('all');
  const [filterRisk, setFilterRisk] = useState('all');
  const [selectedScan, setSelectedScan] = useState(null);

  const fetchScans = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filterType !== 'all') params.scan_type = filterType;
      if (filterRisk !== 'all') params.risk_level = filterRisk;

      const response = await historyService.getScans(params);
      setScans(response.data.items || []);
      setTotal(response.data.total || 0);
    } catch (err) {
      console.error('Error fetching scan history', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) {
      fetchScans();
    }
  }, [user, filterType, filterRisk]);

  const handleDelete = async (id, e) => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this scan record from your history?')) return;
    try {
      await historyService.deleteScan(id);
      setScans(prev => prev.filter(s => s.id !== id));
      setTotal(prev => prev - 1);
      if (selectedScan && selectedScan.id === id) {
        setSelectedScan(null);
      }
    } catch (err) {
      console.error('Failed to delete scan', err);
    }
  };

  const handleDownloadPdf = async (scan, e) => {
    e.stopPropagation();
    try {
      const response = await scannerService.downloadPdf({
        scan_id: `TSA-${scan.id}`,
        scan_type: scan.scan_type,
        submitted_content: scan.submitted_content,
        analysis_result: scan.analysis_result
      });

      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `TrustShield_Report_${scan.id}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Download failed', err);
    }
  };

  if (!user) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center space-y-4">
        <History className="w-12 h-12 text-slate-600 mx-auto" />
        <h2 className="text-xl font-bold text-white">Sign In Required</h2>
        <p className="text-xs text-slate-400">
          Please log in to your TrustShield AI account to view and manage your personal scan history.
        </p>
        <Link
          to="/login"
          className="inline-block px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs"
        >
          Sign In Now
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white flex items-center gap-2.5">
            <History className="w-7 h-7 text-blue-400" />
            <span>Personal Scan History</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Review past inspections, re-download formal audit reports, and audit threat evaluations.
          </p>
        </div>

        {/* Filter Controls */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-1.5 bg-[#0d1635] border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-300">
            <Filter className="w-3.5 h-3.5 text-blue-400" />
            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="bg-transparent text-white focus:outline-none"
            >
              <option value="all" className="bg-[#0d1635]">All Types</option>
              <option value="message" className="bg-[#0d1635]">Messages</option>
              <option value="url" className="bg-[#0d1635]">URLs</option>
              <option value="screenshot" className="bg-[#0d1635]">Screenshots</option>
              <option value="news" className="bg-[#0d1635]">News</option>
            </select>
          </div>

          <div className="flex items-center gap-1.5 bg-[#0d1635] border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-300">
            <select
              value={filterRisk}
              onChange={(e) => setFilterRisk(e.target.value)}
              className="bg-transparent text-white focus:outline-none"
            >
              <option value="all" className="bg-[#0d1635]">All Risk Levels</option>
              <option value="low" className="bg-[#0d1635]">Low Risk</option>
              <option value="medium" className="bg-[#0d1635]">Medium Risk</option>
              <option value="high" className="bg-[#0d1635]">High Risk</option>
            </select>
          </div>

          <button
            onClick={fetchScans}
            className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
            title="Refresh History"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      {loading ? (
        <div className="py-20 text-center space-y-3">
          <RefreshCw className="w-8 h-8 animate-spin text-blue-400 mx-auto" />
          <p className="text-xs text-slate-400">Loading audit history...</p>
        </div>
      ) : scans.length === 0 ? (
        <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-12 text-center space-y-3">
          <History className="w-10 h-10 text-slate-600 mx-auto" />
          <h3 className="text-base font-bold text-white">No Scan Records Found</h3>
          <p className="text-xs text-slate-400 max-w-sm mx-auto">
            You have not recorded any scans matching the selected filters. Use the Threat Scanners on the home dashboard to analyze messages or links.
          </p>
          <Link
            to="/"
            className="inline-block px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold"
          >
            Go to Scanners
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Scans List Column */}
          <div className="lg:col-span-1 space-y-3 max-h-[75vh] overflow-y-auto pr-1">
            {scans.map((scan) => {
              const isSelected = selectedScan && selectedScan.id === scan.id;
              const isHigh = scan.risk_level === 'high';
              const isMedium = scan.risk_level === 'medium';

              return (
                <div
                  key={scan.id}
                  onClick={() => setSelectedScan(scan)}
                  className={`p-4 rounded-2xl border cursor-pointer transition-all ${
                    isSelected
                      ? 'bg-blue-950/40 border-blue-500/80 shadow-lg shadow-blue-500/10'
                      : 'bg-[#0d1635] border-slate-800 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-semibold">
                      {scan.scan_type}
                    </span>
                    
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                      isHigh
                        ? 'bg-rose-500/10 border-rose-500/30 text-rose-400'
                        : isMedium
                        ? 'bg-amber-500/10 border-amber-500/30 text-amber-400'
                        : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
                    }`}>
                      {scan.risk_score}/100 ({scan.risk_level.toUpperCase()})
                    </span>
                  </div>

                  <p className="text-xs text-slate-200 line-clamp-2 leading-relaxed">
                    {scan.submitted_content}
                  </p>

                  <div className="flex items-center justify-between text-[10px] text-slate-500 mt-3 pt-2 border-t border-slate-800/80">
                    <span>{new Date(scan.created_at).toLocaleDateString()}</span>
                    
                    <div className="flex items-center gap-2">
                      <button
                        onClick={(e) => handleDownloadPdf(scan, e)}
                        className="p-1 hover:text-blue-400 transition-colors"
                        title="Download PDF"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => handleDelete(scan.id, e)}
                        className="p-1 hover:text-rose-400 transition-colors"
                        title="Delete Record"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Details / Preview Column */}
          <div className="lg:col-span-2">
            {selectedScan ? (
              <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-6 sm:p-8">
                <div className="flex items-center justify-between pb-4 border-b border-slate-800">
                  <div>
                    <h3 className="text-base font-bold text-white">
                      Scan Audit #{selectedScan.id}
                    </h3>
                    <span className="text-xs text-slate-400">
                      Executed on {new Date(selectedScan.created_at).toLocaleString()}
                    </span>
                  </div>
                  <button
                    onClick={() => setSelectedScan(null)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-white"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>

                <div className="mt-4">
                  <div className="text-xs font-semibold text-slate-400 mb-1">
                    Submitted Content:
                  </div>
                  <div className="p-3 bg-[#0a0e1a] border border-slate-800 rounded-xl text-xs text-slate-300 max-h-32 overflow-y-auto">
                    {selectedScan.submitted_content}
                  </div>
                </div>

                {/* Render the RiskReport component for this scan */}
                <RiskReport
                  result={selectedScan.analysis_result}
                  scanType={selectedScan.scan_type}
                  submittedContent={selectedScan.submitted_content}
                  t={t}
                  lang={lang}
                />
              </div>
            ) : (
              <div className="h-full min-h-[350px] bg-[#0d1635]/50 border border-dashed border-slate-800 rounded-3xl flex flex-col items-center justify-center p-8 text-center text-slate-500">
                <Eye className="w-10 h-10 mb-3 opacity-40 text-blue-400" />
                <p className="text-sm font-semibold text-slate-400">Select a scan from the left list</p>
                <p className="text-xs text-slate-500 mt-1">
                  View full explainability metrics, trigger flags, and re-download official PDF reports.
                </p>
              </div>
            )}
          </div>

        </div>
      )}

    </div>
  );
}

