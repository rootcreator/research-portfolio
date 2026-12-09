'use client';

import React from 'react';
import { useTraces } from '@/lib/hooks/useTraces';
import { Activity, Brain, Radio } from 'lucide-react';

export default function LiveFeed() {
    const { logs, traces, connected } = useTraces();

    return (
        <div className="bg-black/20 backdrop-blur-md border border-white/5 rounded-2xl overflow-hidden flex flex-col h-[600px]">
            <div className="p-4 border-b border-white/5 flex items-center justify-between bg-white/5">
                <div className="flex items-center gap-2">
                    <Radio className={`w-4 h-4 ${connected ? 'text-green-500 animate-pulse' : 'text-red-500'}`} />
                    <h3 className="text-sm font-bold text-white uppercase tracking-widest">Live Trace Stream</h3>
                </div>
                <span className="text-[10px] text-gray-500 font-mono">WS://AGENTOS_CORE</span>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4 scrollbar-hide">
                {logs.length === 0 && traces.length === 0 && (
                    <div className="h-full flex flex-col items-center justify-center text-gray-600 gap-2">
                        <Activity className="w-8 h-8 opacity-20" />
                        <p className="text-xs italic">Waiting for agent activity...</p>
                    </div>
                )}

                {logs.map((log, i) => (
                    <div key={`log-${i}`} className="flex gap-3 animate-in slide-in-from-left duration-300">
                        <div className="text-[10px] font-mono text-gray-600 pt-1">
                            {new Date(log.created_at).toLocaleTimeString([], { hour12: false })}
                        </div>
                        <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                                <span className="text-[9px] font-bold text-cyan-500/80 uppercase tracking-tighter">[{log.service}]</span>
                                <span className={`text-[9px] font-bold uppercase ${
                                    log.log_level === 'ERROR' ? 'text-red-500' : 'text-gray-500'
                                }`}>{log.log_level}</span>
                            </div>
                            <p className="text-xs text-gray-300 leading-relaxed font-medium">{log.message}</p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
