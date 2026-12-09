'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import Shell from '@/components/layout/Shell';
import AgentGraph from '@/components/dashboard/AgentGraph';
import EmergencyPause from '@/components/dashboard/EmergencyPause';
import LiveFeed from '@/components/dashboard/LiveFeed';
import api, { runDemo, getWorkflows } from '@/lib/api';
import { Play, TrendingUp, ShieldCheck, Cpu, ArrowRight, Activity } from 'lucide-react';

export default function Home() {
  const [objective, setObjective] = useState('Optimize treasury allocation across emerging protocols');
  const [isSimulation, setIsSimulation] = useState(true);
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState({ total_balance: 0, wallet_count: 0, agents_count: 4 });
  const [riskLevel, setRiskLevel] = useState('Safe');

  useEffect(() => {
    fetchWorkflows();
    fetchStats();
  }, []);

  const fetchWorkflows = async () => {
    try {
      const res = await getWorkflows();
      setWorkflows(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchStats = async () => {
    try {
      const [walletRes, agentRes, govRes] = await Promise.all([
        api.get('wallets/summary/'),
        api.get('agents/'),
        api.get('governance-core/system_state/')
      ]);
      setStats({
        total_balance: walletRes.data.total_balance,
        wallet_count: walletRes.data.wallet_count,
        agents_count: agentRes.data.length
      });
      setRiskLevel(govRes.data.is_paused ? 'Alert' : 'Safe');
      
      // Load preference from cache, fallback to backend live mode
      const cached = localStorage.getItem('isSimulation');
      if (cached !== null) {
        setIsSimulation(cached === 'true');
      } else {
        setIsSimulation(!govRes.data.live_execution_mode);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleRunDemo = async () => {
    setLoading(true);
    try {
      await runDemo(objective, isSimulation);
      await fetchWorkflows();
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Shell>
      <div className="max-w-6xl mx-auto space-y-10">
        {/* Header Section */}
        <section className="flex items-end justify-between">
          <div>
            <h2 className="text-3xl font-bold text-white mb-2">Runtime Overview</h2>
            <p className="text-gray-400">Manage and observe your network of autonomous economic agents.</p>
          </div>
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-3 bg-white/5 px-4 py-2 rounded-xl border border-white/10">
              <span className="text-xs font-bold text-gray-400 uppercase tracking-widest">Simulation Mode</span>
              <button
                onClick={() => {
                  const nextVal = !isSimulation;
                  setIsSimulation(nextVal);
                  localStorage.setItem('isSimulation', String(nextVal));
                }}
                className={`w-10 h-5 rounded-full transition-all relative ${isSimulation ? 'bg-cyan-500' : 'bg-gray-700'}`}
              >
                <div className={`absolute top-1 w-3 h-3 bg-white rounded-full transition-all ${isSimulation ? 'right-1' : 'left-1'}`} />
              </button>
            </div>
            <div className="flex gap-3">
              <input
                type="text"
                value={objective}
                onChange={(e) => setObjective(e.target.value)}
                className="w-96 bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-cyan-500/50 transition-colors"
                placeholder="Enter agent objective..."
              />
              <button
                onClick={handleRunDemo}
                disabled={loading}
                className={`flex items-center gap-2 px-6 py-2 rounded-xl font-semibold transition-all disabled:opacity-50 ${isSimulation ? 'bg-purple-500 hover:bg-purple-400 text-white' : 'bg-cyan-500 hover:bg-cyan-400 text-black'
                  }`}
              >
                {loading ? 'Executing...' : <>
                  <Play className="w-4 h-4 fill-current" />
                  {isSimulation ? 'Run Simulation' : 'Execute Live'}
                </>}
              </button>
            </div>
          </div>
        </section>

        {/* Stats Grid */}
        <section className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <StatCard title="Active Agents" value={stats.agents_count.toString()} sub="All systems healthy" icon={<Cpu className="text-cyan-400" />} />
          <StatCard title="Treasury Balance" value={`$${parseFloat(stats.total_balance.toString()).toLocaleString()}`} sub="Arc Testnet (USDC)" icon={<TrendingUp className="text-green-400" />} />
          <StatCard 
            title="Risk Level" 
            value={riskLevel} 
            sub={riskLevel === 'Safe' ? "Shield Active" : "Circuit Breaker Tripped"} 
            icon={<ShieldCheck className={riskLevel === 'Safe' ? "text-purple-400" : "text-red-500"} />} 
          />
          <StatCard title="Total Workflows" value={workflows.length.toString()} sub="Last 24 hours" icon={<Activity className="text-blue-400" />} />
        </section>

        {/* Graph Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 h-[600px] bg-black/20 backdrop-blur-md border border-white/5 rounded-2xl overflow-hidden relative group">
            <div className="absolute top-4 left-4 z-10 flex items-center gap-2 bg-black/50 backdrop-blur-md px-3 py-1.5 rounded-lg border border-white/10">
              <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
              <span className="text-[10px] font-bold text-white uppercase tracking-widest">Active Runtime Topology</span>
            </div>
            <AgentGraph />
          </div>

          <div className="space-y-8">
            <EmergencyPause />
            <LiveFeed />
          </div>
        </div>

        {/* Recent Activity */}
        <section className="space-y-4">
          <h3 className="text-xl font-semibold text-white">Recent Workflows</h3>
          <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
            <table className="w-full text-left">
              <thead>
                <tr className="border-b border-white/5 bg-white/[0.02]">
                  <th className="px-6 py-4 text-sm font-medium text-gray-400">Objective</th>
                  <th className="px-6 py-4 text-sm font-medium text-gray-400">Status</th>
                  <th className="px-6 py-4 text-sm font-medium text-gray-400">Priority</th>
                  <th className="px-6 py-4 text-sm font-medium text-gray-400">Timestamp</th>
                  <th className="px-6 py-4"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {workflows.map((w: any) => (
                  <tr key={w.id} className="hover:bg-white/[0.02] transition-colors group">
                    <td className="px-6 py-4">
                      <div className="font-medium text-gray-200">{w.objective}</div>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 rounded-md text-[10px] font-bold uppercase ${w.status === 'COMPLETED' ? 'bg-green-500/10 text-green-500 border border-green-500/20' :
                          w.status === 'RUNNING' ? 'bg-cyan-500/10 text-cyan-500 border border-cyan-500/20 animate-pulse' :
                            'bg-yellow-500/10 text-yellow-500 border border-yellow-500/20'
                        }`}>
                        {w.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-400">{w.priority}</td>
                    <td className="px-6 py-4 text-sm text-gray-400">
                      {new Date(w.created_at).toLocaleString()}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <Link href={`/traces/${w.id}`} className="p-2 rounded-lg hover:bg-white/10 transition-colors opacity-0 group-hover:opacity-100 inline-block">
                        <ArrowRight className="w-4 h-4 text-gray-400" />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </Shell>
  );
}

function StatCard({ title, value, sub, icon }: { title: string, value: string, sub: string, icon: React.ReactNode }) {
  return (
    <div className="p-6 rounded-2xl border border-white/5 bg-black/20 backdrop-blur-md hover:border-white/10 transition-all duration-300">
      <div className="flex items-center justify-between mb-4">
        <div className="w-10 h-10 rounded-xl bg-white/5 flex items-center justify-center border border-white/5">
          {icon}
        </div>
        <span className="text-xs text-gray-500 font-medium tracking-wider uppercase">{title}</span>
      </div>
      <div className="text-3xl font-bold text-white mb-1">{value}</div>
      <div className="text-xs text-gray-400">{sub}</div>
    </div>
  );
}
