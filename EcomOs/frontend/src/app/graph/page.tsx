'use client';

import React from 'react';
import Shell from '@/components/layout/Shell';
import AgentGraph from '@/components/dashboard/AgentGraph';

export default function GraphPage() {
  return (
    <Shell>
      <div className="max-w-6xl mx-auto space-y-8">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">Agent Runtime Topology</h2>
          <p className="text-gray-400">Real-time visualization of the multi-agent coordination layer.</p>
        </div>
        <div className="h-[700px]">
          <AgentGraph />
        </div>
      </div>
    </Shell>
  );
}
