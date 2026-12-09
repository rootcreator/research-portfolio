'use client';

import React, { useState } from 'react';
import { X, Wallet, ShieldCheck, Cpu } from 'lucide-react';
import api from '@/lib/api';

interface AddWalletModalProps {
    onClose: () => void;
    onSuccess: () => void;
}

export default function AddWalletModal({ onClose, onSuccess }: AddWalletModalProps) {
    const [name, setName] = useState('');
    const [type, setType] = useState('OPERATIONAL');
    const [address, setAddress] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        try {
            await api.post('wallets/', {
                name,
                wallet_type: type,
                address,
                balance: 0,
                asset: 'USDC'
            });
            onSuccess();
            onClose();
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
            <div className="w-full max-w-md bg-[#0a0a0a] border border-white/10 rounded-2xl overflow-hidden shadow-2xl">
                <div className="p-6 border-b border-white/5 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg bg-cyan-500/10 flex items-center justify-center">
                            <Wallet className="w-5 h-5 text-cyan-400" />
                        </div>
                        <h3 className="text-lg font-bold text-white">Add Agent Wallet</h3>
                    </div>
                    <button onClick={onClose} className="text-gray-500 hover:text-white transition-colors">
                        <X className="w-5 h-5" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-6 space-y-5">
                    <div className="space-y-2">
                        <label className="text-xs font-bold text-gray-500 uppercase tracking-widest">Wallet Name</label>
                        <input 
                            type="text" 
                            required
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-cyan-500/50"
                            placeholder="e.g. Research Agent Wallet"
                        />
                    </div>

                    <div className="space-y-2">
                        <label className="text-xs font-bold text-gray-500 uppercase tracking-widest">Wallet Type</label>
                        <select 
                            value={type}
                            onChange={(e) => setType(e.target.value)}
                            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-cyan-500/50 appearance-none text-gray-300"
                        >
                            <option value="OPERATIONAL">Operational Treasury</option>
                            <option value="STRATEGY">Strategy Treasury</option>
                            <option value="MASTER">Master Treasury</option>
                            <option value="ESCROW">Escrow Treasury</option>
                        </select>
                    </div>

                    <div className="space-y-2">
                        <label className="text-xs font-bold text-gray-500 uppercase tracking-widest">Circle Wallet Address / ID</label>
                        <input 
                            type="text" 
                            required
                            value={address}
                            onChange={(e) => setAddress(e.target.value)}
                            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-sm font-mono focus:outline-none focus:border-cyan-500/50"
                            placeholder="0x..."
                        />
                        <p className="text-[10px] text-gray-500 flex items-center gap-1">
                            <ShieldCheck className="w-3 h-3 text-green-500" />
                            Settled on Arc Layer-1 Mainnet
                        </p>
                    </div>

                    <div className="pt-4">
                        <button 
                            type="submit"
                            disabled={loading}
                            className="w-full bg-cyan-500 hover:bg-cyan-400 text-black font-bold py-3 rounded-xl transition-all shadow-lg shadow-cyan-500/20"
                        >
                            {loading ? 'Registering...' : 'Add Wallet to AgentOS'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
