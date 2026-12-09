'use client';

import React, { useState, useEffect } from 'react';
import { ShieldCheck, Save, Plus, Trash2 } from 'lucide-react';
import api from '@/lib/api';

export default function PolicyEditor() {
    const [policyId, setPolicyId] = useState(null);
    const [dailyLimit, setDailyLimit] = useState('10000');
    const [limit, setLimit] = useState('2500');
    const [protocols, setProtocols] = useState(['Uniswap', 'Aave', '0x', 'Li.Fi', 'Polymarket', 'Arc']);
    const [isActive, setIsActive] = useState(true);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [newProtocol, setNewProtocol] = useState('');

    useEffect(() => {
        fetchPolicy();
    }, []);

    const fetchPolicy = async () => {
        try {
            const res = await api.get('spending-policies/');
            if (res.data && res.data.length > 0) {
                const p = res.data[0];
                setPolicyId(p.id);
                setLimit(p.max_single_tx.toString());
                setDailyLimit(p.max_daily_spend.toString());
                setProtocols(p.allowed_protocols || []);
                setIsActive(p.is_active);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            const data = {
                max_single_tx: limit,
                max_daily_spend: dailyLimit,
                allowed_protocols: protocols,
                is_active: isActive
            };
            if (policyId) {
                await api.patch(`spending-policies/${policyId}/`, data);
            } else {
                await api.post('spending-policies/', data);
            }
            alert('Settings saved successfully!');
        } catch (err) {
            console.error(err);
            alert('Failed to save settings.');
        } finally {
            setSaving(false);
        }
    };

    const removeProtocol = (name: string) => {
        setProtocols(protocols.filter(p => p !== name));
    };

    const addProtocol = () => {
        if (newProtocol && !protocols.includes(newProtocol)) {
            setProtocols([...protocols, newProtocol]);
            setNewProtocol('');
        }
    };

    const restoreDefaults = () => {
        setProtocols(['Uniswap', 'Aave', '0x', 'Li.Fi', 'Polymarket', 'Arc']);
    };

    if (loading) return <div className="animate-pulse text-gray-500 font-mono">LOADING_POLICY...</div>;

    return (
        <div className="space-y-8 bg-black/20 backdrop-blur-md border border-white/5 rounded-2xl p-8">
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-purple-500/10 flex items-center justify-center border border-purple-500/20">
                        <ShieldCheck className="w-6 h-6 text-purple-400" />
                    </div>
                    <div>
                        <h3 className="text-xl font-bold text-white">Rule Configuration</h3>
                        <p className="text-sm text-gray-500">Define guardrails for autonomous agent execution.</p>
                    </div>
                </div>
                <div className="flex items-center gap-6">
                    <div className="flex items-center gap-3">
                        <span className={`text-xs font-bold uppercase tracking-widest ${isActive ? 'text-green-500' : 'text-red-500'}`}>
                            System {isActive ? 'Active' : 'Paused'}
                        </span>
                        <button 
                            onClick={() => setIsActive(!isActive)}
                            className={`w-12 h-6 rounded-full p-1 transition-all duration-300 ${isActive ? 'bg-green-500' : 'bg-gray-700'}`}
                        >
                            <div className={`w-4 h-4 rounded-full bg-white transition-all duration-300 ${isActive ? 'translate-x-6' : ''}`} />
                        </button>
                    </div>
                    <button 
                        onClick={handleSave}
                        disabled={saving}
                        className="flex items-center gap-2 bg-white text-black px-6 py-2 rounded-xl font-bold hover:bg-gray-200 transition-all"
                    >
                        <Save className="w-4 h-4" /> {saving ? 'SAVING...' : 'Save Changes'}
                    </button>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <div className="space-y-4">
                    <label className="text-xs font-bold text-gray-500 uppercase tracking-widest">Max Daily Spend (USDC)</label>
                    <div className="flex items-center gap-3">
                        <input 
                            type="number" 
                            value={dailyLimit}
                            onChange={(e) => setDailyLimit(e.target.value)}
                            className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-lg font-bold text-white focus:outline-none focus:border-purple-500/50" 
                        />
                        <span className="text-gray-500 font-medium">USDC</span>
                    </div>
                </div>
                <div className="space-y-4">
                    <label className="text-xs font-bold text-gray-500 uppercase tracking-widest">Max Single Transaction (USDC)</label>
                    <div className="flex items-center gap-3">
                        <input 
                            type="number" 
                            value={limit}
                            onChange={(e) => setLimit(e.target.value)}
                            className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-lg font-bold text-white focus:outline-none focus:border-purple-500/50" 
                        />
                        <span className="text-gray-500 font-medium">USDC</span>
                    </div>
                </div>
            </div>

            <div className="space-y-4 border-t border-white/5 pt-8">
                <div className="flex items-center justify-between">
                    <label className="text-xs font-bold text-gray-500 uppercase tracking-widest">Protocol Whitelist</label>
                    <div className="flex items-center gap-4">
                        <button onClick={restoreDefaults} className="text-[10px] text-gray-500 hover:text-white font-bold transition-all">RESTORE DEFAULTS</button>
                    </div>
                </div>
                
                <div className="flex flex-wrap gap-3 mb-4">
                    {protocols.map(p => (
                        <div key={p} className="flex items-center gap-2 px-4 py-2 rounded-full bg-white/5 border border-white/10 text-sm text-gray-300 group hover:border-purple-500/30 transition-all">
                            {p}
                            <button onClick={() => removeProtocol(p)} className="text-gray-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-all">
                                <Trash2 className="w-3 h-3" />
                            </button>
                        </div>
                    ))}
                </div>

                <div className="flex items-center gap-2 max-w-sm">
                    <input 
                        type="text" 
                        value={newProtocol}
                        onChange={(e) => setNewProtocol(e.target.value)}
                        placeholder="Add new protocol..."
                        className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-purple-500/50"
                    />
                    <button 
                        onClick={addProtocol}
                        className="text-xs text-purple-400 hover:text-purple-300 font-bold flex items-center gap-1 bg-purple-500/10 px-3 py-1.5 rounded-lg border border-purple-500/20"
                    >
                        <Plus className="w-3 h-3" /> ADD
                    </button>
                </div>
            </div>
        </div>
    );
}
