'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { createClient } from '@/lib/supabase/client';
import { Activity, Mail, ArrowRight, CheckCircle, ArrowLeft, ShieldAlert } from 'lucide-react';

export default function SignupPage() {
  const [email, setEmail] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleWaitlistSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    // Simple email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email.trim())) {
      setError('Please enter a valid email address.');
      setLoading(false);
      return;
    }

    try {
      const supabase = createClient();
      
      // Insert email into 'waitlist' table
      const { error: insertError } = await supabase
        .from('waitlist')
        .insert([{ email: email.trim().toLowerCase() }]);

      if (insertError) {
        // Check for unique constraint violation (code '23505' in Postgres)
        if (insertError.code === '23505' || insertError.message?.includes('duplicate')) {
          setSuccess(true); // Treat duplicate as success page to avoid frustration, but we can clarify
          setLoading(false);
          return;
        }

        // Check if table doesn't exist error (typically code '42P01')
        if (insertError.code === '42P01' || insertError.message?.includes('does not exist')) {
          throw new Error("The 'waitlist' table was not found in your Supabase database. Please create the table in your Supabase SQL Editor as outlined in the implementation plan.");
        }

        throw new Error(insertError.message || 'Failed to register. Please try again.');
      }

      setSuccess(true);
    } catch (err: any) {
      console.error('Waitlist error:', err);
      setError(err.message || 'An unexpected error occurred. Please verify your connection.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] text-gray-100 flex flex-col justify-center items-center relative overflow-hidden font-sans selection:bg-cyan-500/30">
      {/* Background Gradients */}
      <div className="absolute top-1/4 left-1/4 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-cyan-500/10 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 translate-x-1/2 translate-y-1/2 w-96 h-96 bg-purple-500/10 rounded-full blur-[120px] pointer-events-none" />

      {/* Brand logo */}
      <div className="flex items-center gap-3 mb-8 z-10">
        <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
          <Activity className="w-7 h-7 text-white" />
        </div>
        <h1 className="text-2xl font-bold tracking-tight bg-gradient-to-r from-white to-gray-400 bg-clip-text text-transparent">
          AgentOS
        </h1>
      </div>

      {/* Request Access Card */}
      <div className="w-full max-w-md p-8 rounded-2xl border border-white/5 bg-black/20 backdrop-blur-xl shadow-2xl z-10 transition-all duration-500">
        {!success ? (
          <>
            <div className="mb-8">
              <h2 className="text-xl font-bold text-white mb-2" id="waitlist-title">
                Request Operator Access
              </h2>
              <p className="text-sm text-gray-400">
                AgentOS is currently in private beta. Join the waitlist to receive your network operator credentials and gas allocation.
              </p>
            </div>

            {error && (
              <div className="mb-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-sm text-red-400 flex items-start gap-3">
                <ShieldAlert className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
                <span className="leading-relaxed">{error}</span>
              </div>
            )}

            <form onSubmit={handleWaitlistSubmit} className="space-y-6">
              <div className="space-y-2">
                <label className="text-xs font-semibold text-gray-400 uppercase tracking-wider block">
                  Email Address
                </label>
                <div className="relative">
                  <Mail className="absolute left-4 top-3.5 w-4 h-4 text-gray-500" />
                  <input
                    id="waitlist-email-input"
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="operator@agentos.network"
                    className="w-full bg-white/5 border border-white/10 rounded-xl pl-11 pr-4 py-3 text-sm focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/50 transition-all placeholder-gray-600"
                  />
                </div>
              </div>

              <button
                id="waitlist-submit-btn"
                type="submit"
                disabled={loading}
                className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white py-3 rounded-xl font-semibold transition-all disabled:opacity-50 shadow-lg shadow-cyan-500/10 cursor-pointer group"
              >
                {loading ? (
                  'Requesting Access...'
                ) : (
                  <>
                    Request Access Key
                    <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
                  </>
                )}
              </button>
            </form>

            <div className="mt-6 text-center text-sm">
              <Link
                href="/login"
                className="inline-flex items-center gap-2 text-gray-400 hover:text-white transition-colors group"
              >
                <ArrowLeft className="w-4 h-4 transition-transform group-hover:-translate-x-1" />
                Back to Sign In
              </Link>
            </div>
          </>
        ) : (
          <div className="text-center py-4 animate-in fade-in zoom-in-95 duration-500">
            <div className="w-16 h-16 bg-cyan-500/10 border border-cyan-500/30 rounded-full flex items-center justify-center mx-auto mb-6 shadow-lg shadow-cyan-500/5">
              <CheckCircle className="w-8 h-8 text-cyan-400" />
            </div>

            <h2 className="text-2xl font-bold text-white mb-3" id="success-title">
              Request Submitted
            </h2>
            <p className="text-sm text-gray-400 leading-relaxed mb-8 max-w-sm mx-auto">
              Your operator credentials request for <span className="text-cyan-400 font-medium">{email}</span> has been successfully queued. We will email you with your access credentials and setup instructions as new nodes open.
            </p>

            <Link
              href="/login"
              className="inline-flex items-center justify-center gap-2 w-full bg-white/5 hover:bg-white/10 text-white border border-white/10 py-3 rounded-xl font-semibold transition-all cursor-pointer"
            >
              <ArrowLeft className="w-4 h-4" />
              Return to Login
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
