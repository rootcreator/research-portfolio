import { useState, useEffect } from 'react';

export function useTraces() {
    const [logs, setLogs] = useState<any[]>([]);
    const [traces, setTraces] = useState<any[]>([]);
    const [connected, setConnected] = useState(false);

    useEffect(() => {
        // Derive WS URL from API URL (https -> wss, http -> ws)
        const apiBase = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/';
        const wsBase = apiBase.replace('http', 'ws').replace('/api/', '');
        
        const socket = new WebSocket(`${wsBase}/ws/traces/`);

        socket.onopen = () => {
            console.log('Connected to AgentOS Trace Bus');
            setConnected(true);
        };

        socket.onmessage = (event) => {
            const message = JSON.parse(event.data);
            if (message.type === 'log') {
                setLogs((prev) => [message.data, ...prev].slice(0, 50));
            } else if (message.type === 'trace') {
                setTraces((prev) => [message.data, ...prev].slice(0, 50));
            }
        };

        socket.onclose = () => {
            console.log('Disconnected from AgentOS Trace Bus');
            setConnected(false);
        };

        return () => {
            socket.close();
        };
    }, []);

    return { logs, traces, connected };
}
