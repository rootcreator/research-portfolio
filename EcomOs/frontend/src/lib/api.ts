import axios from 'axios';

const api = axios.create({
    // If NEXT_PUBLIC_API_URL is set (Render), use it. 
    // Otherwise fallback to Vercel proxy /_/backend/api/
    baseURL: process.env.NEXT_PUBLIC_API_URL || '/_/backend/api/',
});

export const getAgents = () => api.get('agents/');
export const getWorkflows = () => api.get('workflows/');
export const getWorkflow = (id: string) => api.get(`workflows/${id}/`);

export const runDemo = (
    objective: string,
    simulationOnly: boolean = false
) =>
    api.post('workflows/run-demo/', {
        objective,
        simulation_only: simulationOnly,
    });

export default api;