'use client';

import React, { useCallback, useEffect } from 'react';
import api from '@/lib/api';
import ReactFlow, { 
  Background, 
  Controls, 
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Edge
} from 'reactflow';
import 'reactflow/dist/style.css';

const initialNodes = [
  { id: '1', position: { x: 0, y: 150 }, data: { label: 'Planner' }, type: 'input', style: { background: '#0891b2', color: '#fff', borderRadius: '8px', border: 'none' } },
  { id: '2', position: { x: 250, y: 150 }, data: { label: 'Research' }, style: { background: '#0284c7', color: '#fff', borderRadius: '8px', border: 'none' } },
  { id: '3', position: { x: 500, y: 50 }, data: { label: 'Risk' }, style: { background: '#7c3aed', color: '#fff', borderRadius: '8px', border: 'none' } },
  { id: '4', position: { x: 500, y: 250 }, data: { label: 'Monitoring' }, style: { background: '#db2777', color: '#fff', borderRadius: '8px', border: 'none' } },
  { id: '5', position: { x: 750, y: 150 }, data: { label: 'Trade Executor (Arc)' }, type: 'output', style: { background: '#06b6d4', color: '#fff', borderRadius: '12px', border: '2px solid #fff', boxShadow: '0 0 20px rgba(6, 182, 212, 0.5)' } },
];

const initialEdges = [
  { id: 'e1-2', source: '1', target: '2', animated: true, style: { stroke: '#0891b2' } },
  { id: 'e2-3', source: '2', target: '3', animated: true, style: { stroke: '#0284c7' } },
  { id: 'e2-4', source: '2', target: '4', animated: true, style: { stroke: '#0284c7' } },
  { id: 'e3-5', source: '3', target: '5', animated: true, style: { stroke: '#7c3aed' } },
  { id: 'e4-5', source: '4', target: '5', animated: true, style: { stroke: '#db2777' } },
];

export default function AgentGraph() {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  useEffect(() => {
    fetchAgents();
  }, []);

  const fetchAgents = async () => {
    try {
      const res = await api.get('agents/');
      const agents = res.data;
      
      // Map agents to nodes
      const newNodes = agents.map((agent: any, index: number) => ({
        id: agent.id.toString(),
        position: { x: index * 200, y: 150 + (index % 2 === 0 ? -50 : 50) },
        data: { label: agent.name },
        style: { 
            background: agent.role === 'PLANNER' ? '#0891b2' : 
                        agent.role === 'EXECUTION' ? '#06b6d4' : 
                        agent.role === 'RISK' ? '#7c3aed' : '#0284c7',
            color: '#fff', 
            borderRadius: '12px', 
            border: agent.role === 'EXECUTION' ? '2px solid #fff' : 'none',
            fontSize: '12px',
            fontWeight: 'bold',
            padding: '10px'
        }
      }));

      // Create edges based on a simple linear/star topology for the demo
      const newEdges = [];
      for (let i = 0; i < newNodes.length - 1; i++) {
        newEdges.push({
          id: `e${newNodes[i].id}-${newNodes[i+1].id}`,
          source: newNodes[i].id,
          target: newNodes[i+1].id,
          animated: true,
          style: { stroke: '#ffffff20' }
        });
      }

      setNodes(newNodes);
      setEdges(newEdges);
    } catch (err) {
      console.error("Failed to fetch graph data:", err);
    }
  };

  const onConnect = useCallback(
    (params: Connection | Edge) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  return (
    <div className="h-[500px] w-full rounded-2xl border border-white/5 bg-black/40 backdrop-blur-sm overflow-hidden">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        fitView
      >
        <Background color="#222" gap={16} />
        <Controls />
        <MiniMap nodeStrokeColor="#333" maskColor="rgba(0,0,0,0.1)" />
      </ReactFlow>
    </div>
  );
}
