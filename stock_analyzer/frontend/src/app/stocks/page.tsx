"use client";

import { useEffect, useState, Suspense } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft, TrendingUp, TrendingDown, Activity, AlertTriangle } from 'lucide-react';
import axios from 'axios';

interface StockListItem {
  id: number;
  symbol: string;
  name: string;
  current_price: number;
  sector: string;
  three_month_change: number;
  sentiment_score: number;
}

function StockListContent() {
  const searchParams = useSearchParams();
  const min = searchParams.get('min');
  const max = searchParams.get('max');
  const [stocks, setStocks] = useState<StockListItem[]>([]);
  const [loading, setLoading] = useState(true);
  
  const [simulationText, setSimulationText] = useState("");
  const [simulating, setSimulating] = useState(false);
  const [simulationResults, setSimulationResults] = useState<any>(null);

  const handleSimulate = async () => {
    if (!simulationText) return;
    setSimulating(true);
    try {
      const res = await axios.post('http://127.0.0.1:8000/api/simulate', { scenario: simulationText });
      const resultMap: any = {};
      res.data.forEach((r: any) => resultMap[r.symbol] = r);
      setSimulationResults(resultMap);
    } catch (err) {
      console.error(err);
    } finally {
      setSimulating(false);
    }
  };

  useEffect(() => {
    async function fetchStocks() {
      try {
        setLoading(true);
        let url = 'http://127.0.0.1:8000/api/stocks?';
        if (min) url += `min_price=${min}&`;
        if (max) url += `max_price=${max}&`;
        
        const res = await axios.get(url);
        setStocks(res.data);
      } catch (err) {
        console.error("Failed to fetch stocks", err);
      } finally {
        setLoading(false);
      }
    }
    fetchStocks();
  }, [min, max]);

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-emerald-400 bg-emerald-400/10 border-emerald-400/20';
    if (score >= 60) return 'text-blue-400 bg-blue-400/10 border-blue-400/20';
    if (score >= 40) return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20';
    if (score >= 20) return 'text-orange-400 bg-orange-400/10 border-orange-400/20';
    return 'text-red-400 bg-red-400/10 border-red-400/20';
  };

  const getScoreLabel = (score: number) => {
    if (score >= 80) return 'Strong Opportunity';
    if (score >= 60) return 'Potential Recovery';
    if (score >= 40) return 'Neutral';
    if (score >= 20) return 'Risky';
    return 'Avoid';
  };

  return (
    <main className="flex min-h-screen flex-col items-center bg-gray-950 text-white p-8">
      <div className="w-full max-w-6xl">
        <div className="mb-12 flex items-center justify-between">
          <Link href="/" className="inline-flex items-center text-gray-400 hover:text-white transition-colors">
            <ArrowLeft className="w-5 h-5 mr-2" /> Back to Ranges
          </Link>
          <div className="text-right">
            <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
              {min ? `₹${min}` : '₹0'} {max ? `- ₹${max}` : '+'} Range
            </h1>
            <p className="text-gray-500">AI Analyzed Equities</p>
          </div>
        </div>

        {/* Futures Simulator */}
        <div className="bg-blue-900/10 border border-blue-500/20 rounded-3xl p-6 mb-12 flex flex-col items-center">
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2 text-blue-300">
             Future Scenario Engine
          </h2>
          <p className="text-sm text-gray-400 mb-4 text-center max-w-2xl">
            Type a hypothetical news event or market condition (e.g. "what will happen after war stopped") and our AI will simulate its impact on these stocks.
          </p>
          <div className="flex w-full max-w-3xl gap-4">
            <input 
              type="text" 
              className="flex-1 bg-gray-900 border border-gray-700 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-blue-500 transition-colors"
              placeholder="Enter a news scenario..." 
              value={simulationText}
              onChange={(e) => setSimulationText(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSimulate()}
            />
            <button 
              onClick={handleSimulate}
              disabled={simulating || !simulationText}
              className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 px-6 rounded-xl transition-colors disabled:opacity-50 flex items-center whitespace-nowrap"
            >
              {simulating ? "Simulating..." : "Simulate Impact"}
            </button>
          </div>
          {simulationResults && (
             <button onClick={() => setSimulationResults(null)} className="text-xs text-gray-500 mt-4 hover:text-gray-300 underline">Clear Simulation</button>
          )}
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-blue-500"></div>
          </div>
        ) : stocks.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64 border border-dashed border-gray-800 rounded-2xl bg-gray-900/50">
            <AlertTriangle className="w-12 h-12 text-yellow-500 mb-4" />
            <h2 className="text-xl font-medium text-gray-300">No stocks found in this range.</h2>
            <p className="text-gray-600 mt-2">Try another price range.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {stocks.map(stock => (
              <Link href={`/stocks/${stock.id}`} key={stock.id}>
                <div className="bg-gray-900/80 border border-gray-800 hover:border-gray-600 rounded-2xl p-6 cursor-pointer transition-all hover:shadow-2xl hover:-translate-y-1 relative overflow-hidden group">
                  <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/5 rounded-bl-full -z-10 group-hover:scale-110 transition-transform"></div>
                  
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-2xl font-bold">{stock.symbol}</h3>
                      <p className="text-gray-400 flex items-center gap-1"><Activity className="w-4 h-4"/> {stock.name}</p>
                    </div>
                    <div className="text-right text-xl font-semibold">
                      ₹{stock.current_price.toFixed(2)}
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4 mb-6">
                    <div className="bg-gray-950 p-3 rounded-xl border border-gray-800/50">
                      <p className="text-xs text-gray-500 mb-1 uppercase tracking-wider">3M Change</p>
                      <p className={`font-bold text-lg flex items-center ${stock.three_month_change >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                        {stock.three_month_change >= 0 ? <TrendingUp className="w-4 h-4 mr-1"/> : <TrendingDown className="w-4 h-4 mr-1"/>}
                        {Math.abs(stock.three_month_change).toFixed(2)}%
                      </p>
                    </div>
                    <div className="bg-gray-950 p-3 rounded-xl border border-gray-800/50">
                      <p className="text-xs text-gray-500 mb-1 uppercase tracking-wider">Sector</p>
                      <p className="font-semibold text-gray-300 truncate">{stock.sector}</p>
                    </div>
                  </div>

                  {simulationResults && simulationResults[stock.symbol] ? (
                    <div className="mt-4 p-4 border border-blue-500/30 bg-blue-500/10 rounded-xl text-sm">
                      <p className="font-bold text-blue-300 mb-1 flex justify-between">
                         Simulated Impact Score: 
                         <span className={getScoreColor(simulationResults[stock.symbol].simulated_score).split(' ')[0]}>
                            {simulationResults[stock.symbol].simulated_score}
                         </span>
                      </p>
                      <p className="text-gray-300">{simulationResults[stock.symbol].impact_analysis}</p>
                    </div>
                  ) : (
                    <div className={`mt-auto border rounded-xl p-3 flex flex-col items-center justify-center ${getScoreColor(stock.sentiment_score)}`}>
                      <p className="text-xs font-bold uppercase tracking-wider mb-1 opacity-80">AI Impact Score</p>
                      <div className="flex items-end gap-2 text-center">
                        <span className="text-3xl font-black">{stock.sentiment_score}</span>
                        <span className="text-sm font-semibold opacity-90 pb-1">{getScoreLabel(stock.sentiment_score)}</span>
                      </div>
                    </div>
                  )}
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}

export default function StockList() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <StockListContent />
    </Suspense>
  )
}
