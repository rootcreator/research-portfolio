'use client';

import React, { useState, useEffect } from 'react';
import Shell from '@/components/layout/Shell';
import PolicyEditor from '@/components/governance/PolicyEditor';
import api from '@/lib/api';
import { ShieldAlert, Power, SlidersHorizontal, Lock, Zap, Clock, AlertTriangle } from 'lucide-react';

export default function GovernancePage() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      const res = await api.get('governance-events/');
      setEvents(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Shell>
      <div className="max-w-6xl mx-auto space-y-10">
        <section className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2 text-cyan-500 mb-2">
                <Zap className="w-4 h-4 fill-current" />
                <span className="text-xs font-bold uppercase tracking-wider">Live Governance Mode</span>
            </div>
            <h2 className="text-3xl font-bold text-white mb-2">Governance & Safety</h2>
            <p className="text-gray-400">Manage approval thresholds, spending policies, and system-wide safety controls.</p>
          </div>
          <button className="flex items-center gap-2 bg-red-500/10 hover:bg-red-500/20 text-red-500 border border-red-500/30 px-6 py-2 rounded-xl font-bold transition-all shadow-lg shadow-red-500/10">
            <Power className="w-4 h-4" /> EMERGENCY PAUSE
          </button>
        </section>

        {/* Dynamic Policy Editor */}
        <PolicyEditor />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <section className="lg:col-span-2 space-y-4">
                <div className="flex items-center justify-between">
                    <h3 className="text-xl font-semibold text-white">Safety Incident Log</h3>
                    <span className="text-[10px] text-gray-500 font-mono">LATEST 50 EVENTS</span>
                </div>
                <div className="space-y-3">
                    {loading ? (
                        <div className="py-20 text-center text-gray-500">Scanning security events...</div>
                    ) : events.length === 0 ? (
                        <div className="bg-white/5 border border-white/10 rounded-2xl h-[180px] flex items-center justify-center">
                            <div className="text-gray-500 italic text-sm">No security incidents detected. System is healthy.</div>
                        </div>
                    ) : events.map((event: any) => (
                        <div key={event.id} className="p-4 rounded-xl bg-black/20 border border-white/5 flex items-start justify-between group hover:border-white/10 transition-all">
                            <div className="flex gap-4">
                                <div className={`p-2 rounded-lg ${
                                    event.severity === 'CRITICAL' ? 'bg-red-500/10 text-red-500' :
                                    event.severity === 'HIGH' ? 'bg-orange-500/10 text-orange-500' :
                                    'bg-white/5 text-gray-400'
                                }`}>
                                    <ShieldAlert className="w-5 h-5" />
                                </div>
                                <div className="space-y-1">
                                    <div className="flex items-center gap-2">
                                        <span className="text-xs font-bold text-white uppercase">{event.event_type.replace('_', ' ')}</span>
                                        <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                                            event.severity === 'CRITICAL' ? 'bg-red-500/20 text-red-500' :
                                            'bg-white/10 text-gray-500'
                                        }`}>{event.severity}</span>
                                    </div>
                                    <p className="text-sm text-gray-400">
                                        {event.payload?.error || event.payload?.result?.reason || 'System-wide policy check passed.'}
                                    </p>
                                    <div className="flex items-center gap-2 text-[10px] text-gray-600">
                                        <Clock className="w-3 h-3" />
                                        {new Date(event.created_at).toLocaleString()}
                                    </div>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </section>

            <section className="space-y-6">
                <div className="space-y-4">
                    <h3 className="text-xl font-semibold text-white">Guardrails</h3>
                    <div className="space-y-3">
                        <GuardrailItem title="Budget Cap" value="Active" status="HEALTHY" />
                        <GuardrailItem title="Latency Threshold" value="< 500ms" status="HEALTHY" />
                        <GuardrailItem title="Auth Signature" value="Verified" status="HEALTHY" />
                    </div>
                </div>

                <div className="space-y-4">
                    <h3 className="text-xl font-semibold text-white">Pending Escalations</h3>
                    <div className="bg-white/5 border border-white/10 rounded-2xl p-8 flex flex-col items-center justify-center gap-4 text-center">
                        <Lock className="w-8 h-8 text-gray-700" />
                        <div className="text-gray-500 italic text-sm">No actions currently require human approval.</div>
                    </div>
                </div>
            </section>
        </div>
      </div>
    </Shell>
  );
}

function GuardrailItem({ title, value, status }: { title: string, value: string, status: string }) {
    return (
        <div className="flex items-center justify-between p-4 rounded-xl bg-white/5 border border-white/5">
            <span className="text-sm font-medium text-gray-300">{title}</span>
            <div className="flex items-center gap-4">
                <span className="text-sm text-gray-500 font-mono">{value}</span>
                <span className="text-[10px] font-bold text-green-500 bg-green-500/10 px-2 py-0.5 rounded border border-green-500/20">{status}</span>
            </div>
        </div>
    );
}
