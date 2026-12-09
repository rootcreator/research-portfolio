'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Wallet, GitBranch, History, ShieldAlert, Activity } from 'lucide-react';

interface ShellProps {
    children: React.ReactNode;
}

export default function Shell({ children }: ShellProps) {
    const pathname = usePathname();

    return (
        <div className="min-h-screen bg-[#050505] text-gray-100 font-sans selection:bg-cyan-500/30">
            {/* Sidebar */}
            <aside className="fixed left-0 top-0 h-full w-64 border-r border-white/5 bg-black/20 backdrop-blur-xl z-50">
                <div className="p-6">
                    <div className="flex items-center gap-3 mb-10">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
                            <Activity className="w-6 h-6 text-white" />
                        </div>
                        <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-white to-gray-400 bg-clip-text text-transparent">
                            AgentOS
                        </h1>
                    </div>

                    <nav className="space-y-1">
                        <NavLink href="/" icon={<LayoutDashboard className="w-5 h-5" />} label="Dashboard" active={pathname === '/'} />
                        <NavLink href="/graph" icon={<GitBranch className="w-5 h-5" />} label="Agent Graph" active={pathname === '/graph'} />
                        <NavLink href="/treasury" icon={<Wallet className="w-5 h-5" />} label="Treasury" active={pathname === '/treasury'} />
                        <NavLink href="/traces" icon={<History className="w-5 h-5" />} label="Trace Explorer" active={pathname === '/traces'} />
                        <NavLink href="/governance" icon={<ShieldAlert className="w-5 h-5" />} label="Governance" active={pathname === '/governance'} />
                    </nav>
                </div>
            </aside>

            {/* Main Content */}
            <main className="pl-64 min-h-screen">
                <header className="h-16 border-b border-white/5 bg-black/10 backdrop-blur-md flex items-center justify-between px-8 sticky top-0 z-40">
                    <div className="text-sm font-medium text-gray-400 flex items-center gap-2">
                        <div className="w-2 h-2 rounded-full bg-cyan-500 animate-pulse" />
                        Arc Testnet <span className="text-gray-600">|</span> 
                        <span className="font-mono text-xs text-cyan-500/80">0x4CEF52</span>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="px-3 py-1 rounded-full bg-white/5 border border-white/10 text-xs text-gray-300">
                            v0.1.0-alpha
                        </div>
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-pink-600" />
                    </div>
                </header>

                <div className="p-8">
                    {children}
                </div>
            </main>
        </div>
    );
}

function NavLink({ href, icon, label, active = false }: { href: string, icon: React.ReactNode, label: string, active?: boolean }) {
    return (
        <Link 
            href={href}
            className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group ${
                active 
                ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/20' 
                : 'text-gray-400 hover:text-white hover:bg-white/5'
            }`}
        >
            <span className={`${active ? 'text-cyan-400' : 'text-gray-500 group-hover:text-gray-300'}`}>
                {icon}
            </span>
            <span className="font-medium">{label}</span>
        </Link>
    );
}
