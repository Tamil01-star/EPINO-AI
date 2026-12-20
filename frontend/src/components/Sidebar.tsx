import { NAV_MODULES } from '../data/modules';
import type { ModuleId } from '../types/epino';

interface SidebarProps {
  activeModule: ModuleId;
  onSelectModule: (id: ModuleId) => void;
}

export function Sidebar({ activeModule, onSelectModule }: SidebarProps) {
  return (
    <aside
      aria-label="Sidebar"
      className="w-[210px] lg:w-[224px] h-full shrink-0 neon-sidebar rounded-[16px] border p-3 flex flex-col justify-between gap-2 overflow-y-auto neon-scroll"
    >
      <div className="flex flex-col gap-2">
        {/* Preserved Brand Logo & Title (UI/LOGO.jpeg) */}
        <div className="flex flex-col items-center text-center pt-0.5 pb-2 border-b border-[var(--border-subtle)]">
          <div className="w-[68px] h-[68px] rounded-full flex items-center justify-center relative mb-1">
            <div className="absolute inset-0 rounded-full bg-gradient-to-tr from-[#38BDF8]/45 via-[#818CF8]/35 to-[#EC4899]/40 blur-md" />
            <img
              src="/logo.jpeg"
              alt="EPINO AI logo"
              className="relative w-[64px] h-[64px] rounded-full object-cover orb-blend"
            />
          </div>
          <span className="font-title text-[18px] font-bold tracking-wide text-[var(--text-primary)] leading-tight">
            EPINO AI
          </span>
          <span className="font-secondary text-[10px] text-[#38BDF8] dark:text-[#93C5FD] mt-0.5">
            One Intelligence. Every Digital Task.
          </span>
        </div>

        {/* Exact 12 Navigation Items */}
        <nav className="flex flex-col gap-0.5" aria-label="Primary Navigation">
          {NAV_MODULES.map((item) => {
            const isActive = item.id === activeModule;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectModule(item.id)}
                aria-current={isActive ? 'page' : undefined}
                className={
                  isActive
                    ? 'flex items-center gap-2.5 px-3 py-1.5 rounded-[9px] bg-gradient-to-r from-[#2563EB] via-[#6366F1] to-[#A855F7] text-white shadow-[0_0_18px_rgba(99,102,241,0.55)] border border-[#60A5FA]/50 text-left transition-all duration-100'
                    : 'flex items-center gap-2.5 px-3 py-1.5 rounded-[9px] text-[var(--text-secondary)] hover:bg-white/5 hover:text-[var(--text-primary)] text-left transition-colors duration-100'
                }
              >
                <span
                  className={`material-symbols-outlined text-[17px] ${
                    isActive ? 'text-white' : 'text-[var(--accent-primary)]'
                  }`}
                  style={isActive ? { fontVariationSettings: "'FILL' 1" } : undefined}
                  aria-hidden="true"
                >
                  {item.icon}
                </span>
                <span
                  className={`font-label text-[12.5px] truncate ${
                    isActive ? 'font-semibold' : 'font-medium'
                  }`}
                >
                  {item.label}
                </span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Preserved Bottom Sidebar Card from UI/epino_ai_neon_ai_dashboard.html */}
      <div className="rounded-[14px] p-2.5 bg-gradient-to-b from-[#2E1065]/80 via-[#1E1B4B]/90 to-[#0F172A]/95 border border-[#A855F7]/50 shadow-[0_0_24px_rgba(168,85,247,0.28)] flex flex-col items-center text-center gap-1">
        <div className="w-7 h-7 rounded-full bg-[#F59E0B]/25 border border-[#FBBF24]/60 flex items-center justify-center shadow-[0_0_14px_rgba(251,191,36,0.5)]">
          <span
            className="material-symbols-outlined text-[16px] text-[#FBBF24]"
            style={{ fontVariationSettings: "'FILL' 1" }}
            aria-hidden="true"
          >
            workspace_premium
          </span>
        </div>
        <span className="font-title text-[13px] font-semibold text-white">
          Upgrade to Pro
        </span>
        <p className="font-body text-[10.5px] text-[#C4B5FD] leading-snug">
          Unlock more features and higher limits.
        </p>
        <button
          type="button"
          onClick={() => onSelectModule('settings')}
          className="mt-1 w-full py-1.5 px-3 rounded-full bg-gradient-to-r from-[#7C3AED] via-[#A855F7] to-[#EC4899] text-white font-label text-[12px] font-semibold shadow-[0_0_18px_rgba(236,72,153,0.5)] hover:brightness-110 transition-all inline-flex items-center justify-center gap-1"
        >
          <span>Go Pro</span>
          <span className="material-symbols-outlined text-[14px]" aria-hidden="true">
            arrow_forward
          </span>
        </button>
      </div>
    </aside>
  );
}
