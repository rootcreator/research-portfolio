'use client';

import React, { useState, useEffect, useCallback } from 'react';
import Shell from '@/components/layout/Shell';
import api from '@/lib/api';
import { Wallet, Activity, RefreshCcw, Zap, TrendingUp, Shield } from 'lucide-react';

interface WalletData {
  id: number;
  name: string;
  address: string;
  wallet_type: string;
  balance: string;
  asset: string;
  is_active: boolean;
  // live sync extras
  arc_token_balance?: number;
  arc_native_balance?: number;
  eth_gas_balance?: number;
  matic_gas_balance?: number;
  syncing?: boolean;
}

interface TxData {
  id: number;
  amount: string;
  asset: string;
  status: string;
  tx_hash: string | null;
  created_at: string;
}

const CHAIN_COLORS: Record<string, string> = {
  MASTER: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
  OPERATIONAL: 'text-purple-400 bg-purple-500/10 border-purple-500/20',
  STRATEGY: 'text-green-400 bg-green-500/10 border-green-500/20',
  ESCROW: 'text-orange-400 bg-orange-500/10 border-orange-500/20',
};

const STATUS_STYLES: Record<string, string> = {
  EXECUTED: 'bg-green-500/10 text-green-400 border border-green-500/20',
  APPROVED: 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/20',
  REQUESTED: 'bg-yellow-500/10 text-yellow-400 border border-yellow-500/20',
  FAILED: 'bg-red-500/10 text-red-400 border border-red-500/20',
};

export default function TreasuryPage() {
  const [wallets, setWallets] = useState<WalletData[]>([]);
  const [transactions, setTransactions] = useState<TxData[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncingAll, setSyncingAll] = useState(false);

  const fetchWallets = useCallback(async () => {
    try {
      const [walletsRes, txRes] = await Promise.all([
        api.get('wallets/'),
        api.get('transactions/'),
      ]);
      setWallets(walletsRes.data);
      setTransactions(txRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchWallets();
  }, [fetchWallets]);

  const handleSyncAll = async () => {
    setSyncingAll(true);
    try {
      await api.post('wallets/sync_all/');
      await fetchWallets();
    } catch (err) {
      console.error(err);
    } finally {
      setSyncingAll(false);
    }
  };

  const handleLiveSync = async (walletId: number) => {
    setWallets(prev => prev.map(w => w.id === walletId ? { ...w, syncing: true } : w));
    try {
      const res = await api.get(`wallets/${walletId}/live_sync/`);
      setWallets(prev => prev.map(w =>
        w.id === walletId
          ? {
              ...w,
              syncing: false,
              balance: String(res.data.arc_token_balance),
              arc_token_balance: res.data.arc_token_balance,
              arc_native_balance: res.data.arc_native_balance,
              eth_gas_balance: res.data.eth_gas_balance,
              matic_gas_balance: res.data.matic_gas_balance,
            }
          : w
      ));
    } catch (err) {
      setWallets(prev => prev.map(w => w.id === walletId ? { ...w, syncing: false } : w));
      console.error(err);
    }
  };

  const colorClass = (type: string) =>
    CHAIN_COLORS[type] || 'text-gray-400 bg-white/5 border-white/10';

  return (
    <Shell>
      <div className="max-w-6xl mx-auto space-y-10">

        {/* Header */}
        <div className="flex items-end justify-between">
          <div>
            <h2 className="text-3xl font-bold text-white mb-2">Treasury Management</h2>
            <p className="text-gray-400">Monitor live on-chain balances, spending policies, and wallet allocations.</p>
          </div>
          <button
            onClick={handleSyncAll}
            disabled={syncingAll}
            className={`flex items-center gap-2 px-6 py-2 rounded-xl font-bold transition-all border ${
              syncingAll
                ? 'bg-white/5 border-white/10 text-gray-500'
                : 'bg-white/5 border-white/10 text-gray-300 hover:bg-white/10'
            }`}
          >
            <RefreshCcw className={`w-4 h-4 ${syncingAll ? 'animate-spin' : ''}`} />
            {syncingAll ? 'SYNCING...' : 'SYNC ALL BALANCES'}
          </button>
        </div>

        {/* Wallet Cards */}
        <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading ? (
            <div className="col-span-full py-20 text-center text-gray-500 animate-pulse">
              Synchronizing with Arc Testnet...
            </div>
          ) : wallets.map((w) => (
            <div
              key={w.id}
              className="p-6 rounded-2xl border border-white/5 bg-black/20 backdrop-blur-md hover:border-white/10 transition-all group flex flex-col gap-4"
            >
              {/* Header row */}
              <div className="flex items-center justify-between">
                <div className="p-2.5 rounded-xl bg-white/5 border border-white/10 group-hover:border-cyan-500/30 transition-all">
                  <Wallet className="w-5 h-5 text-cyan-400" />
                </div>
                <span className={`text-[9px] font-bold tracking-widest uppercase px-2 py-1 rounded border ${colorClass(w.wallet_type)}`}>
                  {w.wallet_type}
                </span>
              </div>

              {/* Wallet name + primary stablecoin balance */}
              <div>
                <div className="text-xs text-gray-400 mb-1">{w.name}</div>
                <div className="text-3xl font-bold text-white">
                  {w.arc_token_balance !== undefined
                    ? w.arc_token_balance.toLocaleString(undefined, { maximumFractionDigits: 4 })
                    : parseFloat(w.balance).toLocaleString(undefined, { maximumFractionDigits: 4 })}
                  <span className="text-sm text-gray-400 font-medium ml-2">{w.asset}</span>
                </div>
                <div className="text-[10px] text-gray-600 mt-0.5">Arc Testnet · Stablecoin Balance</div>
              </div>

              {/* Multi-chain gas grid (only visible after live_sync) */}
              {(w.eth_gas_balance !== undefined || w.matic_gas_balance !== undefined) && (
                <div className="grid grid-cols-2 gap-2">
                  <div className="bg-white/5 rounded-lg px-3 py-2 border border-white/5">
                    <div className="text-[9px] text-gray-500 uppercase tracking-wider mb-1 flex items-center gap-1">
                      <TrendingUp className="w-2.5 h-2.5" /> ETH Gas
                    </div>
                    <div className="text-sm font-mono text-gray-300">
                      {(w.eth_gas_balance ?? 0).toFixed(6)} ETH
                    </div>
                  </div>
                  <div className="bg-white/5 rounded-lg px-3 py-2 border border-white/5">
                    <div className="text-[9px] text-gray-500 uppercase tracking-wider mb-1 flex items-center gap-1">
                      <Shield className="w-2.5 h-2.5" /> MATIC Gas
                    </div>
                    <div className="text-sm font-mono text-gray-300">
                      {(w.matic_gas_balance ?? 0).toFixed(6)} MATIC
                    </div>
                  </div>
                </div>
              )}

              {/* Arc native */}
              {w.arc_native_balance !== undefined && (
                <div className="bg-white/5 rounded-lg px-3 py-2 border border-white/5">
                  <div className="text-[9px] text-gray-500 uppercase tracking-wider mb-1 flex items-center gap-1">
                    <Zap className="w-2.5 h-2.5" /> Arc Native Gas
                  </div>
                  <div className="text-sm font-mono text-gray-300">
                    {(w.arc_native_balance ?? 0).toFixed(6)} ARC
                  </div>
                </div>
              )}

              {/* Address */}
              <div className="text-[10px] font-mono text-gray-500 bg-white/5 px-3 py-2 rounded-lg break-all">
                {w.address}
              </div>

              {/* Live Sync button */}
              <button
                onClick={() => handleLiveSync(w.id)}
                disabled={w.syncing}
                className="w-full flex items-center justify-center gap-2 px-4 py-2 rounded-xl text-xs font-bold text-cyan-400 border border-cyan-500/20 bg-cyan-500/5 hover:bg-cyan-500/10 transition-all disabled:opacity-40"
              >
                <RefreshCcw className={`w-3 h-3 ${w.syncing ? 'animate-spin' : ''}`} />
                {w.syncing ? 'SYNCING LIVE...' : 'LIVE SYNC WALLET'}
              </button>
            </div>
          ))}
        </section>

        {/* Execution History */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xl font-semibold text-white">Execution History</h3>
            <span className="text-xs text-gray-500">{transactions.length} records</span>
          </div>
          {transactions.length === 0 ? (
            <div className="bg-white/5 border border-white/10 rounded-2xl p-12 text-center text-gray-500 italic">
              <Activity className="w-8 h-8 text-gray-700 mx-auto mb-4" />
              No transactions yet. Trigger a live workflow to see economic execution history.
            </div>
          ) : (
            <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
              <table className="w-full text-left">
                <thead>
                  <tr className="border-b border-white/5 bg-white/[0.02]">
                    <th className="px-6 py-4 text-xs font-medium text-gray-400">Amount</th>
                    <th className="px-6 py-4 text-xs font-medium text-gray-400">Asset</th>
                    <th className="px-6 py-4 text-xs font-medium text-gray-400">Status</th>
                    <th className="px-6 py-4 text-xs font-medium text-gray-400">Tx Hash</th>
                    <th className="px-6 py-4 text-xs font-medium text-gray-400">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {transactions.map((tx) => (
                    <tr key={tx.id} className="hover:bg-white/[0.02] transition-colors">
                      <td className="px-6 py-4 font-bold text-white">{parseFloat(tx.amount).toLocaleString()}</td>
                      <td className="px-6 py-4 text-gray-400 text-sm">{tx.asset}</td>
                      <td className="px-6 py-4">
                        <span className={`px-2 py-1 rounded text-[10px] font-bold uppercase ${STATUS_STYLES[tx.status] || STATUS_STYLES.REQUESTED}`}>
                          {tx.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-[10px] font-mono text-gray-500 max-w-[160px] truncate">
                        {tx.tx_hash || '—'}
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-400">
                        {new Date(tx.created_at).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

      </div>
    </Shell>
  );
}
