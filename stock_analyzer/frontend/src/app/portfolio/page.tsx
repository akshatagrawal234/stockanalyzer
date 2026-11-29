"use client";
import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, Activity, Wallet, Briefcase, History } from 'lucide-react';

interface PortfolioData {
  balance_inr: number;
  holdings: Record<string, number>;
  recent_trades: Array<{
    symbol: string;
    action: string;
    qty: number;
    price_inr: number;
    timestamp: string;
  }>;
}

export default function PortfolioPage() {
  const [data, setData] = useState<PortfolioData | null>(null);

  const fetchPortfolio = () => {
    fetch('http://localhost:8000/api/portfolio')
      .then(res => res.json())
      .then(d => setData(d))
      .catch(e => console.error("Could not load portfolio", e));
  };

  useEffect(() => {
    fetchPortfolio();
    const interval = setInterval(fetchPortfolio, 10000); // Polling every 10 sec
    return () => clearInterval(interval);
  }, []);

  if (!data) return <div className="min-h-screen bg-gray-950 flex items-center justify-center text-white"><Activity className="animate-spin w-12 h-12 text-blue-500" /></div>;

  return (
    <div className="min-h-screen bg-gray-950 text-white p-8">
      <Link href="/" className="inline-flex items-center text-gray-400 hover:text-white mb-8 transition-colors">
        <ArrowLeft className="w-5 h-5 mr-2" /> Back to Dashboard
      </Link>
      
      <div className="max-w-6xl mx-auto space-y-8">
        
        <div className="flex items-center justify-between">
            <h1 className="text-5xl font-black tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-500">
            BlackBox AI Engine
            </h1>
            <div className="px-4 py-2 bg-emerald-500/10 border border-emerald-500/30 rounded-full text-emerald-400 animate-pulse font-bold tracking-widest text-sm">
                LIVE SEARCHING
            </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Balance Card */}
            <div className="bg-gray-900 border border-gray-800 p-8 rounded-3xl shadow-xl flex flex-col justify-center">
                <div className="flex items-center gap-4 mb-4 text-gray-400">
                    <Wallet className="w-8 h-8 text-cyan-400" />
                    <h2 className="text-2xl font-semibold">Available Capital</h2>
                </div>
                <div className="text-6xl font-black text-white">
                    ₹{data.balance_inr.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </div>
            </div>

            {/* Holdings Card */}
            <div className="bg-gray-900 border border-gray-800 p-8 rounded-3xl shadow-xl">
                <div className="flex items-center gap-4 mb-6 text-gray-400">
                    <Briefcase className="w-8 h-8 text-purple-400" />
                    <h2 className="text-2xl font-semibold">Current Holdings</h2>
                </div>
                {Object.keys(data.holdings).length === 0 ? (
                    <div className="text-gray-500 italic p-4 bg-gray-800/50 rounded-xl">No active positions. AI is scanning.</div>
                ) : (
                    <div className="grid grid-cols-2 gap-4">
                        {Object.entries(data.holdings).map(([symbol, qty]) => (
                            <div key={symbol} className="bg-gray-950 border border-gray-800 p-4 rounded-xl flex justify-between items-center">
                                <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">{symbol}</span>
                                <span className="text-lg font-mono text-gray-300">{qty} Shares</span>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>

        {/* Trade Ledger */}
        <div className="bg-gray-900 border border-gray-800 rounded-3xl p-8 shadow-xl mt-8">
            <div className="flex items-center gap-4 mb-6 text-gray-400">
                <History className="w-8 h-8 text-orange-400" />
                <h2 className="text-2xl font-semibold">Algorithm Ledger</h2>
            </div>
            
            <div className="overflow-hidden rounded-xl border border-gray-800">
                <table className="w-full text-left">
                    <thead className="bg-gray-950 text-gray-400 text-sm uppercase font-semibold">
                        <tr>
                            <th className="p-4">Time</th>
                            <th className="p-4">Action</th>
                            <th className="p-4">Asset</th>
                            <th className="p-4">Qty</th>
                            <th className="p-4">Execution Price</th>
                            <th className="p-4">Value</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-800">
                        {data.recent_trades.length === 0 ? (
                            <tr><td colSpan={6} className="p-8 text-center text-gray-500">Awaiting Quantum Matrices...</td></tr>
                        ) : data.recent_trades.map((t, i) => (
                            <tr key={i} className="hover:bg-gray-800/50 transition-colors">
                                <td className="p-4 text-gray-400 text-sm">{new Date(t.timestamp).toLocaleTimeString()}</td>
                                <td className={`p-4 font-bold ${t.action === 'BUY' ? 'text-emerald-400' : 'text-red-400'}`}>{t.action}</td>
                                <td className="p-4 font-bold tracking-wide">{t.symbol}</td>
                                <td className="p-4 font-mono">{t.qty}</td>
                                <td className="p-4 font-mono text-gray-300">₹{t.price_inr.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
                                <td className="p-4 font-mono font-bold text-white">₹{(t.qty * t.price_inr).toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>

      </div>
    </div>
  );
}
