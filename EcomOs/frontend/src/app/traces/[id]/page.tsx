'use client';

import React, { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Shell from '@/components/layout/Shell';
import api from '@/lib/api';
import { Activity, Brain, Clock, Cpu, Shield, Search, ArrowLeft } from 'lucide-react';
import Link from 'next/link';

export default function TraceDetail() {
  const { id } = useParams();
  const [workflow, setWorkflow] = useState<any>(null);
  const [traces, setTraces] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, [id]);

  const fetchData = async () => {
    try {
      const [wfRes, traceRes] = await Promise.all([
        api.get(`workflows/${id}/`),
        api.get(`traces/?workflow_id=${id}`)
      ]);
      setWorkflow(wfRes.data);
      setTraces(traceRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return (
    <Shell>
        <div className="flex items-center justify-center min-h-[400px]">
            <div className="text-gray-500 animate-pulse font-mono">LOADING BRAIN WAVES...</div>
        </div>
    </Shell>
  );

  if (!workflow) return (
    <Shell>
        <div className="text-center py-20 text-gray-500">Workflow not found.</div>
    </Shell>
  );

  return (
    <Shell>
      <div className="max-w-4xl mx-auto space-y-8">
        <div className="flex items-center justify-between border-b border-white/5 pb-6">
            <div className="flex items-center gap-4">
                <Link href="/" className="p-2 rounded-lg hover:bg-white/5 border border-white/10 transition-colors">
                    <ArrowLeft className="w-4 h-4 text-gray-400" />
                </Link>
                <div>
                    <div className="flex items-center gap-2 mb-1">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                            workflow.status === 'COMPLETED' ? 'bg-green-500/10 text-green-500' : 'bg-cyan-500/10 text-cyan-500'
                        }`}>
                            {workflow.status}
                        </span>
                        <span className="text-xs text-gray-600 font-mono">#{workflow.id}</span>
                    </div>
                    <h2 className="text-2xl font-bold text-white">{workflow.objective}</h2>
                </div>
            </div>
            <div className="text-right">
                <div className="text-xs text-gray-500 font-medium tracking-wider uppercase mb-1">Created At</div>
                <div className="text-sm text-gray-300 font-mono">{new Date(workflow.created_at).toLocaleString()}</div>
            </div>
        </div>

        <section className="space-y-4">
            <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Activity className="w-5 h-5 text-cyan-500" />
                Forensic Reasoning Chain
            </h3>
            
            <div className="space-y-4 relative">
                <div className="absolute left-6 top-0 bottom-0 w-px bg-white/5" />
                
                {traces.length === 0 ? (
                    <div className="bg-white/5 border border-white/10 rounded-2xl p-12 text-center text-gray-500 italic">
                        No reasoning logs found for this workflow.
                    </div>
                ) : (
                    traces.map((trace: any, idx: number) => (
                        <div key={trace.id} className="relative pl-14 group">
                            <div className="absolute left-[21px] top-4 w-2.5 h-2.5 rounded-full bg-cyan-500/20 border border-cyan-500/50 group-hover:scale-125 transition-transform" />
                            
                            <div className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:border-white/20 transition-all">
                                <div className="flex items-center justify-between mb-4">
                                    <div className="flex items-center gap-3">
                                        <div className="p-2 rounded-lg bg-white/5 text-gray-400">
                                            {trace.agent_type === 'PLANNER' ? <Brain className="w-4 h-4" /> : 
                                             trace.agent_type === 'EXECUTION' ? <Cpu className="w-4 h-4" /> : 
                                             <Shield className="w-4 h-4" />}
                                        </div>
                                        <div>
                                            <span className="text-xs font-bold text-cyan-500 uppercase tracking-widest">{trace.agent_name || trace.agent_type}</span>
                                            <div className="text-[10px] text-gray-500 font-mono">{new Date(trace.created_at).toLocaleTimeString()}</div>
                                        </div>
                                    </div>
                                    <div className="text-[10px] text-gray-600 font-mono uppercase tracking-widest">SEQ-{idx + 1}</div>
                                </div>
                                <p className="text-gray-300 leading-relaxed text-sm whitespace-pre-wrap">{trace.reasoning}</p>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </section>
      </div>
    </Shell>
  );
}
