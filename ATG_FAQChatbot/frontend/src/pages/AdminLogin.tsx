/**
 * Admin Login page with legacy key.
 */
import React, { useState } from 'react';
import { useNavigate, Link, useSearchParams } from 'react-router-dom';
import { useAdminLogin } from '../hooks/useAdminLogin';
import { Lock, AlertCircle, Loader2, Key, Eye, EyeOff } from 'lucide-react';
import { clsx } from 'clsx';

export const AdminLogin: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { adminLogin, isLoading, error, clearError } = useAdminLogin();

  const [legacyKey, setLegacyKey] = useState('');
  const [showKey, setShowKey] = useState(false);
  const [isDevMode, setIsDevMode] = useState(false);

  const redirectTo = searchParams.get('redirect') || '/dashboard';

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!legacyKey.trim()) return;
    try {
      await adminLogin(legacyKey.trim());
      navigate(redirectTo, { replace: true });
    } catch (err) {
      // Error handled by hook
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-primary-600">CiteFAQ</h1>
          <p className="text-gray-600 mt-2">Developer Admin Access</p>
        </div>

        <div className="card p-8">
          <div className="mb-6 p-4 bg-amber-50 border border-amber-200 rounded-lg">
            <div className="flex items-center gap-2 text-amber-800 mb-2">
              <Key className="w-5 h-5" />
              <h3 className="font-medium">Development Admin Access</h3>
            </div>
            <p className="text-sm text-amber-700">
              Enter the legacy developer key to unlock admin features.
              This is for development and testing purposes only.
            </p>
          </div>

          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700">
              <AlertCircle className="w-5 h-5 flex-shrink-0" />
              <p className="text-sm">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label htmlFor="legacy_key" className="label">
                Legacy Admin Key
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  id="legacy_key"
                  type={showKey ? 'text' : 'password'}
                  value={legacyKey}
                  onChange={(e) => setLegacyKey(e.target.value)}
                  className="input pl-10 pr-10"
                  placeholder="Enter legacy admin key"
                  required
                  autoComplete="off"
                />
                <button
                  type="button"
                  onClick={() => setShowKey(!showKey)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                >
                  {showKey ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={isLoading || !legacyKey.trim()}
              className="w-full btn-primary py-3"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin mr-2" />
                  Verifying...
                </>
              ) : (
                'Unlock Admin Access'
              )}
            </button>
          </form>

          <div className="mt-6 pt-6 border-t border-gray-200">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={isDevMode}
                onChange={(e) => setIsDevMode(e.target.checked)}
                className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
              />
              <span className="text-sm text-gray-600">Auto-fill with development key (local only)</span>
            </label>
          </div>

          <p className="mt-6 text-center text-sm text-gray-600">
            <Link to="/login" className="text-primary-600 hover:text-primary-700 font-medium">
              Back to Sign In
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};