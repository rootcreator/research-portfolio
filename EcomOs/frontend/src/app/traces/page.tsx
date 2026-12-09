'use client';

import React, { useState, useEffect } from 'react';
import Shell from '@/components/layout/Shell';
import api from '@/lib/api';
import { History, Search, Brain, Clock, ChevronRight, X } from 'lucide-react';

export default function TracesPage() {
  const [memories, setMemories] = useState([]);
  const [traces, setTraces] = useState([]);
  const [activeTab, setActiveTab] = useState('memory');
  const [loading, setLoading] = useState(true);
  const [selectedItem, setSelectedItem] = useState<any | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [memRes, traceRes] = await Promise.all([
        api.get('memories/'),
        api.get('traces/')
      ]);
      setMemories(memRes.data);
      setTraces(traceRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Shell>
      <div className="max-w-6xl mx-auto space-y-8">
        <div className="flex items-end justify-between">
          <div>
            <h2 className="text-3xl font-bold text-white mb-2">Trace & Memory Explorer</h2>
            <p className="text-gray-400">Inspect the verifiable reasoning chains and long-term memory of autonomous agents.</p>
          </div>
          <div className="relative">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
            <input 
              type="text" 
              className="bg-white/5 border border-white/10 rounded-xl pl-10 pr-4 py-2 text-sm w-80 focus:outline-none focus:border-cyan-500/50 transition-all"
              placeholder="Search memories..."
            />
          </div>
        </div>

        <section className="space-y-6">
          <div className="flex items-center gap-4 border-b border-white/5 pb-4">
            <button 
              onClick={() => setActiveTab('memory')}
              className={`${activeTab === 'memory' ? 'text-cyan-500 border-b-2 border-cyan-500' : 'text-gray-500'} font-bold text-sm pb-4 -mb-4 transition-all`}
            >
              LONG-TERM MEMORY
            </button>
            <button 
              onClick={() => setActiveTab('traces')}
              className={`${activeTab === 'traces' ? 'text-cyan-500 border-b-2 border-cyan-500' : 'text-gray-500'} font-bold text-sm pb-4 -mb-4 transition-all hover:text-gray-300`}
            >
              EPISODIC TRACES
            </button>
          </div>

          <div className="grid grid-cols-1 gap-4">
            {loading ? (
               <div className="py-20 text-center text-gray-500">Querying Distributed Ledger...</div>
            ) : activeTab === 'traces' ? (
                traces.length === 0 ? (
                    <div className="bg-white/5 border border-white/10 rounded-2xl min-h-[300px] flex flex-col items-center justify-center gap-4 text-center p-8">
                        <History className="w-12 h-12 text-gray-700" />
                        <div className="text-gray-400 font-medium">No execution traces found</div>
                        <p className="text-sm text-gray-500 max-w-xs">
                        Completed workflows will appear here with full step-by-step reasoning logs.
                        </p>
                    </div>
                ) : (
                  traces.map((t: any) => (
                    <div 
                      key={t.id} 
                      onClick={() => setSelectedItem({ ...t, type: 'TRACE' })}
                      className="p-6 rounded-2xl border border-white/5 bg-black/20 backdrop-blur-md hover:border-white/10 transition-all cursor-pointer group flex items-start justify-between"
                    >
                        <div className="flex gap-4">
                            <div className="p-3 rounded-xl bg-white/5 border border-white/10 text-cyan-400">
                                <History className="w-6 h-6" />
                            </div>
                            <div className="space-y-1">
                                <div className="flex items-center gap-2">
                                    <span className="text-xs font-bold text-cyan-500 uppercase">{t.agent_name}</span>
                                    <span className="text-[10px] text-gray-600 tracking-widest uppercase">● TRACE ID: {t.id}</span>
                                </div>
                                <p className="text-gray-200 leading-relaxed max-w-3xl line-clamp-2">{t.reasoning}</p>
                                <div className="flex items-center gap-4 pt-2">
                                    <div className="flex items-center gap-1 text-[10px] text-gray-500 font-medium">
                                        <Clock className="w-3 h-3" />
                                        {new Date(t.created_at).toLocaleString()}
                                    </div>
                                    <div className="text-[10px] text-green-500/80 font-mono">CONFIDENCE: {(t.confidence * 100).toFixed(1)}%</div>
                                </div>
                            </div>
                        </div>
                        <button className="p-2 rounded-lg hover:bg-white/10 transition-colors opacity-0 group-hover:opacity-100">
                           <ChevronRight className="w-5 h-5 text-gray-500" />
                        </button>
                    </div>
                  ))
                )
            ) : memories.length === 0 ? (
              <div className="bg-white/5 border border-white/10 rounded-2xl min-h-[300px] flex flex-col items-center justify-center gap-4 text-center p-8">
                <Brain className="w-12 h-12 text-gray-700" />
                <div className="text-gray-400 font-medium">Memory bank is currently empty</div>
                <p className="text-sm text-gray-500 max-w-xs">
                  Run a workflow to generate agent experiences and store them in the semantic memory layer.
                </p>
              </div>
            ) : (
              memories.map((m: any) => (
                <div 
                  key={m.id} 
                  onClick={() => setSelectedItem({ ...m, type: 'MEMORY' })}
                  className="p-6 rounded-2xl border border-white/5 bg-black/20 backdrop-blur-md hover:border-white/10 transition-all cursor-pointer group flex items-start justify-between"
                >
                  <div className="flex gap-4">
                    <div className={`p-3 rounded-xl bg-white/5 border border-white/10 ${
                      m.memory_type === 'SEMANTIC' ? 'text-purple-400' : 'text-blue-400'
                    }`}>
                        <Brain className="w-6 h-6" />
                    </div>
                    <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-bold text-cyan-500 uppercase">{m.agent_name || 'Global System'}</span>
                          <span className="text-[10px] text-gray-600 tracking-widest uppercase">● {m.memory_type}</span>
                        </div>
                        <p className="text-gray-200 leading-relaxed max-w-3xl line-clamp-2">{m.content}</p>
                        <div className="flex items-center gap-4 pt-2">
                          <div className="flex items-center gap-1 text-[10px] text-gray-500 font-medium">
                            <Clock className="w-3 h-3" />
                            {new Date(m.created_at).toLocaleString()}
                          </div>
                          <div className="text-[10px] text-gray-600 font-mono">HASH: {m.id.toString().padStart(6, '0')}</div>
                        </div>
                    </div>
                  </div>
                  <button className="p-2 rounded-lg hover:bg-white/10 transition-colors opacity-0 group-hover:opacity-100">
                    <ChevronRight className="w-5 h-5 text-gray-500" />
                  </button>
                </div>
              ))
            )}
          </div>
        </section>

        {/* Detail Modal */}
        {selectedItem && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
            <div className="bg-zinc-900 border border-white/10 rounded-3xl w-full max-w-2xl overflow-hidden animate-in fade-in zoom-in duration-200">
              <div className="p-6 border-b border-white/5 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className={`p-2 rounded-lg bg-white/5 ${selectedItem.type === 'TRACE' ? 'text-cyan-400' : 'text-purple-400'}`}>
                    {selectedItem.type === 'TRACE' ? <History className="w-5 h-5" /> : <Brain className="w-5 h-5" />}
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white uppercase">{selectedItem.type} Details</h3>
                    <p className="text-xs text-gray-500 tracking-widest uppercase">{selectedItem.agent_name || 'Global System'}</p>
                  </div>
                </div>
                <button 
                  onClick={() => setSelectedItem(null)}
                  className="p-2 hover:bg-white/5 rounded-xl transition-colors"
                >
                  <X className="w-6 h-6 text-gray-400" />
                </button>
              </div>
              
              <div className="p-8 space-y-8 overflow-y-auto max-h-[70vh]">
                <div className="space-y-3">
                  <h4 className="text-xs font-bold text-gray-500 tracking-widest uppercase">Content / Reasoning</h4>
                  <div className="p-6 rounded-2xl bg-white/5 border border-white/5 text-gray-200 leading-relaxed">
                    {selectedItem.reasoning || selectedItem.content}
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-8">
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold text-gray-500 tracking-widest uppercase">Confidence / Sentiment</h4>
                    <div className="text-2xl font-mono text-cyan-400">
                      {selectedItem.confidence ? `${(selectedItem.confidence * 100).toFixed(1)}%` : 'N/A'}
                    </div>
                  </div>
                  <div className="space-y-3">
                    <h4 className="text-xs font-bold text-gray-500 tracking-widest uppercase">Created At</h4>
                    <div className="text-gray-300">
                      {new Date(selectedItem.created_at).toLocaleString()}
                    </div>
                  </div>
                </div>

                <div className="space-y-3">
                  <h4 className="text-xs font-bold text-gray-500 tracking-widest uppercase">Metadata Payload</h4>
                  <pre className="p-6 rounded-2xl bg-black/50 border border-white/5 text-xs text-cyan-500/70 overflow-x-auto font-mono">
                    {JSON.stringify(selectedItem.metadata || selectedItem.input_context || selectedItem.decisions, null, 2)}
                  </pre>
                </div>
              </div>
              
              <div className="p-6 bg-white/5 border-t border-white/5 flex justify-end">
                <button 
                  onClick={() => setSelectedItem(null)}
                  className="px-6 py-2 bg-white/5 hover:bg-white/10 text-white rounded-xl font-bold transition-all"
                >
                  CLOSE
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </Shell>
  );
}
