"use client";

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft, TrendingUp, TrendingDown, Activity, AlertTriangle, MessageSquare, Database, Target, BrainCircuit, Globe, Clock, Flame, Zap } from 'lucide-react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, ReferenceLine } from 'recharts';

interface PriceHistory {
  date: string;
  close_price: number;
}

interface NewsEvent {
  title: string;
  source: string;
  published_at: string;
  sentiment_label: string;
  sentiment_score: number;
  event_type: string;
}

interface AIInsight {
  overall_sentiment_score: number;
  risk_level: string;
  recovery_potential: string;
  insight_summary: string;
  future_scenario: string;
}

interface StockDetail {
  id: number;
  symbol: string;
  name: string;
  sector: string;
  current_price: number;
  historical_behavior: string;
  price_history: PriceHistory[];
  news_events: NewsEvent[];
  ai_insights: AIInsight[];
}

export default function StockDetailPage() {
  const params = useParams();
  const id = params?.id as string;
  const router = useRouter();
  const [stock, setStock] = useState<StockDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    async function fetchStock() {
      try {
        setLoading(true);
        const res = await axios.get(`http://127.0.0.1:8000/api/stocks/${id}`);
        setStock(res.data);
      } catch (err) {
        console.error("Failed to fetch stock", err);
      } finally {
        setLoading(false);
      }
    }
    fetchStock();
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen bg-gray-950 text-white">
        <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-blue-500"></div>
      </div>
    );
  }

  if (!stock) {
    return (
      <div className="flex justify-center items-center min-h-screen bg-gray-950 text-white">
        <AlertTriangle className="w-12 h-12 text-red-500 mb-4 mr-4" />
        <h2 className="text-2xl font-bold">Stock Not Found</h2>
      </div>
    );
  }

  const latestInsight = stock.ai_insights.length > 0 ? stock.ai_insights[0] : null;

  // Format chart data
  const chartData = stock.price_history.map(p => ({
    date: new Date(p.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    price: p.close_price
  }));

  const getSentimentColor = (label: string) => {
    if (label === 'POSITIVE') return 'text-emerald-400 bg-emerald-400/10 border-emerald-400/30';
    if (label === 'NEGATIVE') return 'text-red-400 bg-red-400/10 border-red-400/30';
    return 'text-gray-300 bg-gray-600/20 border-gray-600/50';
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-emerald-400 shadow-[0_0_30px_rgba(52,211,153,0.3)]';
    if (score >= 60) return 'text-blue-400 shadow-[0_0_30px_rgba(96,165,250,0.3)]';
    if (score >= 40) return 'text-yellow-400 shadow-[0_0_30px_rgba(250,204,21,0.3)]';
    if (score >= 20) return 'text-orange-400 shadow-[0_0_30px_rgba(251,146,60,0.3)]';
    return 'text-red-400 shadow-[0_0_30px_rgba(248,113,113,0.3)]';
  };

  return (
    <main className="min-h-screen bg-[#050510] text-gray-200 pb-20">
      {/* Header */}
      <header className="sticky top-0 z-50 bg-[#050510]/80 backdrop-blur-lg border-b border-white/5 py-4 px-8">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <button onClick={() => router.back()} className="text-gray-400 hover:text-white flex items-center transition-colors">
            <ArrowLeft className="w-5 h-5 mr-2" /> Back
          </button>
          <div className="flex items-center gap-4">
            <h1 className="text-3xl font-black tracking-tight">{stock.symbol}</h1>
            <span className="px-3 py-1 rounded-full bg-blue-500/10 text-blue-400 text-sm font-semibold border border-blue-500/20">
              {stock.sector}
            </span>
          </div>
          <div className="text-2xl font-black text-white">
            ₹{stock.current_price.toFixed(2)}
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-8 mt-12 grid grid-cols-1 xl:grid-cols-3 gap-8">
        
        {/* Left Column: Chart & News */}
        <div className="xl:col-span-2 space-y-8">
          
          {/* Chart Section */}
          <section className="bg-white/[0.02] border border-white/5 rounded-3xl p-6 shadow-2xl relative overflow-hidden">
            <div className="absolute top-0 right-0 w-64 h-64 bg-blue-500/10 rounded-bl-full blur-3xl -z-10"></div>
            <h2 className="text-xl font-bold mb-6 flex items-center gap-2">
              <Activity className="text-blue-400" /> Price Trend (90 Days)
            </h2>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                  <XAxis dataKey="date" stroke="rgba(255,255,255,0.3)" tick={{fill: 'rgba(255,255,255,0.5)', fontSize: 12}} dy={10} />
                  <YAxis domain={['auto', 'auto']} stroke="rgba(255,255,255,0.3)" tick={{fill: 'rgba(255,255,255,0.5)', fontSize: 12}} dx={-10} />
                  <RechartsTooltip 
                    contentStyle={{ backgroundColor: 'rgba(10,10,20,0.9)', borderColor: 'rgba(255,255,255,0.1)', borderRadius: '12px', boxShadow: '0 10px 25px rgba(0,0,0,0.5)' }}
                    itemStyle={{ color: '#fff', fontWeight: 'bold' }}
                    labelStyle={{ color: 'rgba(255,255,255,0.5)', marginBottom: '5px' }}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="price" 
                    stroke="#3b82f6" 
                    strokeWidth={3}
                    dot={{fill: '#050510', stroke: '#3b82f6', strokeWidth: 2, r: 4}}
                    activeDot={{r: 6, fill: '#3b82f6', stroke: '#fff', strokeWidth: 2}}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-8 flex items-center gap-3">
              <div className="bg-blue-500/10 p-2 rounded-lg text-blue-400"><Clock className="w-5 h-5"/></div>
              <div>
                <p className="text-sm font-semibold text-gray-300">Historical Behavior</p>
                <p className="text-gray-500 text-sm mt-1">{stock.historical_behavior}</p>
              </div>
            </div>
          </section>

          {/* News Timeline */}
          <section className="bg-white/[0.02] border border-white/5 rounded-3xl p-6 shadow-2xl">
            <h2 className="text-xl font-bold mb-6 flex items-center gap-2">
              <Globe className="text-purple-400" /> Recent News Impact
            </h2>
            <div className="space-y-4">
              {stock.news_events.length === 0 && <p className="text-gray-500">No recent news events found.</p>}
              {stock.news_events.map((news, i) => (
                <div key={i} className="flex gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/5 hover:bg-white/[0.04] transition-colors">
                  <div className="flex flex-col items-center justify-start mt-1">
                    <div className={`w-3 h-3 rounded-full ${news.sentiment_label === 'POSITIVE' ? 'bg-emerald-500' : news.sentiment_label === 'NEGATIVE' ? 'bg-red-500' : 'bg-gray-500'}`}></div>
                    {i !== stock.news_events.length - 1 && <div className="w-0.5 h-full bg-white/5 mt-2"></div>}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-start justify-between">
                      <h3 className="text-lg font-bold text-gray-200 leading-tight mb-1">{news.title}</h3>
                      <span className={`text-xs font-bold px-2 py-1 rounded-md border ${getSentimentColor(news.sentiment_label)} shrink-0 ml-4`}>
                        {news.sentiment_label}
                      </span>
                    </div>
                    <div className="flex items-center gap-4 mt-3">
                      <span className="text-xs text-gray-500 bg-white/5 px-2 py-1 rounded-md">{news.event_type.toUpperCase()}</span>
                      <span className="text-xs text-gray-500">{news.source} &bull; {new Date(news.published_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>

        </div>

        {/* Right Column: AI Insights */}
        <div className="space-y-8">
          
          {/* Impact Score */}
          <section className="bg-gradient-to-br from-indigo-950/30 to-purple-900/10 border border-indigo-500/20 rounded-3xl p-8 relative overflow-hidden group">
            <div className="absolute top-0 right-0 w-full h-full bg-[radial-gradient(circle_at_top_right,rgba(99,102,241,0.1),transparent_50%)]"></div>
            <h2 className="text-lg font-bold text-indigo-300 flex items-center gap-2 mb-8 relative z-10">
              <BrainCircuit className="w-5 h-5"/> AI Insight Score
            </h2>
            
            {latestInsight ? (
              <div className="flex flex-col items-center justify-center relative z-10">
                <div className={`text-8xl font-black mb-2 ${getScoreColor(latestInsight.overall_sentiment_score)} transition-all duration-700`}>
                  {latestInsight.overall_sentiment_score}
                </div>
                <div className="h-2 w-full max-w-xs bg-gray-800 rounded-full mt-4 overflow-hidden relative">
                  <div 
                    className={`absolute top-0 left-0 h-full ${latestInsight.overall_sentiment_score >= 80 ? 'bg-emerald-500' : latestInsight.overall_sentiment_score >= 60 ? 'bg-blue-500' : latestInsight.overall_sentiment_score >= 40 ? 'bg-yellow-500' : latestInsight.overall_sentiment_score >= 20 ? 'bg-orange-500' : 'bg-red-500'}`} 
                    style={{ width: `${latestInsight.overall_sentiment_score}%` }} 
                  />
                </div>
                <div className="flex items-center justify-between w-full max-w-xs mt-2 text-xs font-bold text-gray-500">
                  <span>0</span><span>100</span>
                </div>
              </div>
            ) : (
              <p className="text-gray-500 text-center">No AI score available.</p>
            )}
          </section>

          {/* AI Report Details */}
          {latestInsight && (
            <section className="bg-white/[0.02] border border-white/5 rounded-3xl p-6 shadow-2xl">
              <h2 className="text-xl font-bold mb-6 flex items-center gap-2 border-b border-white/10 pb-4">
                <Target className="text-emerald-400" /> Executive Report
              </h2>
              
              <div className="space-y-6">
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-black/30 p-4 rounded-2xl border border-white/5">
                    <p className="text-xs text-gray-500 uppercase font-bold tracking-wider mb-2">Risk Level</p>
                    <p className={`text-lg font-black ${latestInsight.risk_level === 'High' ? 'text-red-400' : latestInsight.risk_level === 'Medium' ? 'text-yellow-400' : 'text-emerald-400'}`}>
                      {latestInsight.risk_level}
                    </p>
                  </div>
                  <div className="bg-black/30 p-4 rounded-2xl border border-white/5">
                    <p className="text-xs text-gray-500 uppercase font-bold tracking-wider mb-2">Recovery Potential</p>
                    <p className={`text-lg font-black ${latestInsight.recovery_potential === 'High' ? 'text-emerald-400' : latestInsight.recovery_potential === 'Medium' ? 'text-blue-400' : 'text-red-400'}`}>
                      {latestInsight.recovery_potential}
                    </p>
                  </div>
                </div>

                <div>
                  <h3 className="text-sm font-bold text-gray-300 mb-2 flex items-center gap-2"><Flame className="w-4 h-4 text-orange-400"/> Why it moved</h3>
                  <div className="bg-orange-500/5 border border-orange-500/10 p-4 rounded-2xl text-orange-100/80 leading-relaxed text-sm">
                    {latestInsight.insight_summary}
                  </div>
                </div>

                <div>
                  <h3 className="text-sm font-bold text-gray-300 mb-2 flex items-center gap-2"><Zap className="w-4 h-4 text-blue-400"/> Future Scenario</h3>
                  <div className="bg-blue-500/5 border border-blue-500/10 p-4 rounded-2xl text-blue-100/80 leading-relaxed text-sm">
                    {latestInsight.future_scenario}
                  </div>
                </div>
              </div>
            </section>
          )}

        </div>
      </div>
    </main>
  );
}
