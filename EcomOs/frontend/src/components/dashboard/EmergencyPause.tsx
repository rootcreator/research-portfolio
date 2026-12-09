'use client';

import React, { useState, useEffect } from 'react';
import api from '@/lib/api';
import { ShieldAlert, ShieldCheck, Power } from 'lucide-react';

export default function EmergencyPause() {
    const [isPaused, setIsPaused] = useState(false);
    const [loading, setLoading] = useState(false);

    const fetchState = async () => {
        try {
            const res = await api.get('/governance-core/system_state/');
            setIsPaused(res.data.is_paused);
        } catch (err) {
            console.error('Failed to fetch governance state', err);
        }
    };

    useEffect(() => {
        fetchState();
        const interval = setInterval(fetchState, 5000);
        return () => clearInterval(interval);
    }, []);

    const togglePause = async () => {
        setLoading(true);
        try {
            const res = await api.post('/governance-core/toggle_pause/', {
                reason: isPaused ? 'Emergency situation resolved.' : 'Manual emergency shutdown triggered.'
            });
            setIsPaused(res.data.is_paused);
        } catch (err) {
            console.error('Failed to toggle pause', err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className={`p-6 rounded-2xl border transition-all duration-500 ${
            isPaused 
            ? 'bg-red-500/10 border-red-500/50 shadow-[0_0_30px_rgba(239,68,68,0.2)]' 
            : 'bg-white/5 border-white/10 hover:border-white/20'
        }`}>
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg ${isPaused ? 'bg-red-500 text-white' : 'bg-green-500 text-white'}`}>
                        {isPaused ? <ShieldAlert className="w-5 h-5" /> : <ShieldCheck className="w-5 h-5" />}
                    </div>
                    <div>
                        <h3 className="text-lg font-bold text-white leading-tight">Emergency Circuit</h3>
                        <p className={`text-[10px] font-mono uppercase tracking-widest ${isPaused ? 'text-red-400' : 'text-green-400'}`}>
                            Status: {isPaused ? 'SYSTEM_PAUSED' : 'OPERATIONAL'}
                        </p>
                    </div>
                </div>
                
                <button
                    onClick={togglePause}
                    disabled={loading}
                    className={`group relative flex items-center justify-center w-12 h-12 rounded-full transition-all duration-300 ${
                        isPaused 
                        ? 'bg-green-500 hover:bg-green-400 shadow-[0_0_15px_rgba(34,197,94,0.4)]' 
                        : 'bg-red-600 hover:bg-red-500 shadow-[0_0_15px_rgba(220,38,38,0.4)] hover:scale-105 active:scale-95'
                    }`}
                >
                    <Power className={`w-6 h-6 text-white transition-transform duration-300 ${loading ? 'animate-spin' : 'group-hover:rotate-12'}`} />
                </button>
            </div>

            <p className="text-xs text-gray-400 leading-relaxed italic">
                {isPaused 
                    ? "Warning: Autonomous runtime is currently halted. No transactions or reasoning traces will be processed until resumed."
                    : "Safety protocol active. Use the button above to instantly halt all agent activity in case of unexpected behavior."
                }
            </p>
        </div>
    );
}
