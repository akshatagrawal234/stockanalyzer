import Link from 'next/link';
import { ArrowRight, TrendingUp, BarChart3, Activity } from 'lucide-react';

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8 bg-gradient-to-br from-gray-950 via-gray-900 to-black text-white relative overflow-hidden">
      <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20 mix-blend-overlay"></div>
      
      <div className="z-10 w-full max-w-6xl flex flex-col items-center gap-16 text-center">
        <div className="flex flex-col items-center gap-8">
          <div className="bg-blue-500/10 p-5 rounded-3xl ring-1 ring-blue-500/30 backdrop-blur-xl animate-pulse cursor-default">
            <Activity className="w-20 h-20 text-blue-400" />
          </div>
          <h1 className="text-7xl font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-br from-white via-blue-200 to-blue-600 drop-shadow-sm">
            Stock News Impact
          </h1>
          <p className="text-2xl text-gray-400 max-w-3xl leading-relaxed font-light mt-4">
            Demystify market movements. We map real-world news to stock price swings, analyzing sentiment and giving you an edge.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 w-full">
          {/* Section 1 */}
          <Link href="/stocks?min=0&max=500" className="group block">
            <div className="flex flex-col items-center p-10 bg-gray-900/60 border border-gray-800 rounded-3xl hover:bg-gray-800/80 hover:border-blue-500/50 transition-all duration-300 backdrop-blur-md cursor-pointer hover:-translate-y-3 shadow-xl hover:shadow-blue-900/30">
              <div className="bg-blue-950/60 p-5 rounded-2xl mb-8 group-hover:bg-blue-900/80 transition-colors">
                <TrendingUp className="w-12 h-12 text-blue-400" />
              </div>
              <h2 className="text-3xl font-bold mb-3 text-white">₹0 &ndash; ₹500</h2>
              <p className="text-gray-400 text-center mb-8 text-lg">Value & Emerging Stocks</p>
              <div className="mt-auto flex items-center text-blue-400 group-hover:text-blue-300 font-semibold tracking-wide text-lg">
                Explore Segment <ArrowRight className="ml-3 w-6 h-6 group-hover:translate-x-2 transition-transform" />
              </div>
            </div>
          </Link>

          {/* Section 2 */}
          <Link href="/stocks?min=500&max=1000" className="group block">
            <div className="flex flex-col items-center p-10 bg-gray-900/60 border border-gray-800 rounded-3xl hover:bg-gray-800/80 hover:border-purple-500/50 transition-all duration-300 backdrop-blur-md cursor-pointer hover:-translate-y-3 shadow-xl hover:shadow-purple-900/30">
              <div className="bg-purple-950/60 p-5 rounded-2xl mb-8 group-hover:bg-purple-900/80 transition-colors">
                <BarChart3 className="w-12 h-12 text-purple-400" />
              </div>
              <h2 className="text-3xl font-bold mb-3 text-white">₹500 &ndash; ₹1000</h2>
              <p className="text-gray-400 text-center mb-8 text-lg">Growth & Mid-Cap Leaders</p>
              <div className="mt-auto flex items-center text-purple-400 group-hover:text-purple-300 font-semibold tracking-wide text-lg">
                Explore Segment <ArrowRight className="ml-3 w-6 h-6 group-hover:translate-x-2 transition-transform" />
              </div>
            </div>
          </Link>

          {/* Section 3 */}
          <Link href="/stocks?min=1000" className="group block">
            <div className="flex flex-col items-center p-10 bg-gray-900/60 border border-gray-800 rounded-3xl hover:bg-gray-800/80 hover:border-emerald-500/50 transition-all duration-300 backdrop-blur-md cursor-pointer hover:-translate-y-3 shadow-xl hover:shadow-emerald-900/30">
              <div className="bg-emerald-950/60 p-5 rounded-2xl mb-8 group-hover:bg-emerald-900/80 transition-colors">
                <Activity className="w-12 h-12 text-emerald-400" />
              </div>
              <h2 className="text-3xl font-bold mb-3 text-white">₹1000+</h2>
              <p className="text-gray-400 text-center mb-8 text-lg">Premium & Large-Cap Giants</p>
              <div className="mt-auto flex items-center text-emerald-400 group-hover:text-emerald-300 font-semibold tracking-wide text-lg">
                Explore Segment <ArrowRight className="ml-3 w-6 h-6 group-hover:translate-x-2 transition-transform" />
              </div>
            </div>
          </Link>

          {/* Section 4 - Live Portfolio Edge */}
          <Link href="/portfolio" className="group block md:col-span-3">
            <div className="flex flex-col items-center justify-center p-8 bg-black/60 border border-blue-900/50 rounded-3xl hover:bg-gray-900/60 hover:border-cyan-500/50 transition-all duration-300 backdrop-blur-md cursor-pointer hover:-translate-y-2 shadow-2xl hover:shadow-cyan-900/40 relative overflow-hidden">
              <div className="absolute inset-0 bg-gradient-to-r from-blue-900/20 via-transparent to-cyan-900/20 opacity-0 group-hover:opacity-100 transition-opacity"></div>
              <div className="z-10 bg-cyan-950/60 p-4 rounded-2xl mb-4 group-hover:bg-cyan-900/80 transition-colors border border-cyan-800/50">
                <Activity className="w-10 h-10 text-cyan-400 animate-pulse" />
              </div>
              <h2 className="text-4xl font-black mb-2 text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500 z-10">Live AI Trading Ledger</h2>
              <p className="text-gray-400 text-center text-lg z-10">Monitor the BlackBox Quant Engine as it autonomously scans and executes trades natively in INR.</p>
            </div>
          </Link>
        </div>
      </div>
    </main>
  );
}
