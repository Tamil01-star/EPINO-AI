import { useEffect, useRef } from 'react';
import { NAV_MODULES } from '../data/modules';
import type { AuthSession, ModuleId, ThemeMode } from '../types/epino';

interface TopBarProps {
  activeModule: ModuleId;
  searchQuery: string;
  onSearchChange: (value: string) => void;
  theme: ThemeMode;
  onThemeChange: (mode: ThemeMode) => void;
  pendingApprovalCount: number;
  onOpenNotifications: () => void;
  authSession: AuthSession | null;
  onOpenAccount: () => void;
}

export function TopBar({
  activeModule,
  searchQuery,
  onSearchChange,
  theme,
  onThemeChange,
  pendingApprovalCount,
  onOpenNotifications,
  authSession,
  onOpenAccount,
}: TopBarProps) {
  const searchRef = useRef<HTMLInputElement>(null);
  const current =
    NAV_MODULES.find((m) => m.id === activeModule) ?? NAV_MODULES[0];

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  return (
    <header className="h-[44px] shrink-0 neon-panel rounded-[14px] border px-4 flex items-center justify-between gap-4">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 shrink-0">
        <span className="w-6 h-6 rounded-[7px] bg-[#2563EB]/25 border border-[#38BDF8]/50 flex items-center justify-center text-[#38BDF8]">
          <span
            className="material-symbols-outlined text-[15px]"
            style={{ fontVariationSettings: "'FILL' 1" }}
            aria-hidden="true"
          >
            {current?.icon ?? 'home'}
          </span>
        </span>
        <span className="font-label text-[13px] font-semibold text-[var(--text-primary)]">
          EPINO AI
        </span>
        <span className="text-[var(--text-muted)] text-[13px]" aria-hidden="true">
          &gt;
        </span>
        <span className="font-body text-[13px] text-[var(--text-secondary)]">
          {activeModule === 'home' ? 'Dashboard' : current?.label}
        </span>
      </div>

      {/* Global Search Bar (Ctrl+K) */}
      <div className="flex-1 max-w-[440px] hidden sm:flex items-center relative">
        <span
          className="material-symbols-outlined text-[16px] text-[var(--accent-blue)] absolute left-3.5 pointer-events-none"
          aria-hidden="true"
        >
          search
        </span>
        <input
          ref={searchRef}
          type="text"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          aria-label="Search anything"
          placeholder="Search anything... (files, tasks, commands) [Ctrl+K]"
          className="w-full h-[30px] pl-10 pr-4 rounded-full bg-[var(--surface-row)] border border-[var(--border-strong)] text-[12px] text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:ring-1 focus:ring-[#38BDF8]"
        />
      </div>

      {/* Right Controls: Theme Mode (Light / Dark / System), Bell, Profile */}
      <div className="flex items-center gap-3 shrink-0">
        <div
          className="flex items-center gap-1 rounded-full p-0.5 border border-[var(--border-subtle)] bg-[var(--surface-row)]"
          role="group"
          aria-label="Theme mode"
        >
          <button
            type="button"
            aria-label="Light mode"
            aria-pressed={theme === 'light'}
            onClick={() => onThemeChange('light')}
            className={`w-6 h-6 rounded-full flex items-center justify-center transition-colors ${
              theme === 'light'
                ? 'bg-[#7563CF] text-white'
                : 'text-[#FBBF24] hover:opacity-80'
            }`}
          >
            <span
              className="material-symbols-outlined text-[14px]"
              style={{ fontVariationSettings: "'FILL' 1" }}
              aria-hidden="true"
            >
              light_mode
            </span>
          </button>
          <button
            type="button"
            aria-label="Dark mode"
            aria-pressed={theme === 'dark'}
            onClick={() => onThemeChange('dark')}
            className={`w-6 h-6 rounded-full flex items-center justify-center transition-colors ${
              theme === 'dark'
                ? 'bg-[#2563EB]/60 border border-[#60A5FA]/50 text-[#93C5FD]'
                : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
            }`}
          >
            <span
              className="material-symbols-outlined text-[14px]"
              style={{ fontVariationSettings: "'FILL' 1" }}
              aria-hidden="true"
            >
              dark_mode
            </span>
          </button>
          <button
            type="button"
            aria-label="System theme"
            aria-pressed={theme === 'system'}
            onClick={() => onThemeChange('system')}
            className={`w-6 h-6 rounded-full flex items-center justify-center transition-colors ${
              theme === 'system'
                ? 'bg-[#6366F1] text-white'
                : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
            }`}
          >
            <span
              className="material-symbols-outlined text-[14px]"
              aria-hidden="true"
            >
              desktop_windows
            </span>
          </button>
        </div>

        <button
          type="button"
          onClick={onOpenNotifications}
          aria-label="Pending approvals and notifications"
          className="relative w-8 h-8 rounded-full bg-[var(--surface-row)] border border-[var(--border-subtle)] flex items-center justify-center text-[var(--text-primary)] hover:border-[var(--border-strong)]"
        >
          <span className="material-symbols-outlined text-[17px]" aria-hidden="true">
            notifications
          </span>
          {pendingApprovalCount > 0 ? (
            <span className="absolute -top-0.5 -right-0.5 w-4 h-4 rounded-full bg-[#EF4444] text-white text-[9.5px] font-bold flex items-center justify-center tabular-nums">
              {pendingApprovalCount}
            </span>
          ) : null}
        </button>

        <button
          type="button"
          onClick={onOpenAccount}
          className="flex items-center gap-2 pl-1 rounded-full hover:opacity-90 text-left"
          aria-label="Account and cloud sync"
        >
          <img
            src="/logo.jpeg"
            alt="User profile"
            className="w-8 h-8 rounded-full object-cover border border-[#38BDF8]/60"
          />
          <div className="hidden md:flex flex-col leading-tight">
            <span className="font-title text-[12px] font-semibold text-[var(--text-primary)] max-w-[130px] truncate">
              {authSession?.authenticated && authSession.email
                ? authSession.email
                : 'Local User'}
            </span>
            <span className="font-secondary text-[10px] text-[var(--text-muted)]">
              {authSession?.authenticated ? 'Cloud Synced' : 'Edge-First Mode'}
            </span>
          </div>
        </button>
      </div>
    </header>
  );
}
