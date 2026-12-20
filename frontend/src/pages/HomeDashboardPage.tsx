import { useState } from 'react';
import { TaskStatusBadge } from '../components/StatusBadges';
import { QUICK_ACTIONS, QUICK_FEATURE_CARDS } from '../data/modules';
import type {
  ModelStatusResponse,
  ModuleId,
  SystemStatusSnapshot,
  TaskRecord,
} from '../types/epino';

interface HomeDashboardPageProps {
  onSelectModule: (id: ModuleId) => void;
  onPrefillPrompt: (text: string, targetModule?: ModuleId) => void;
  systemStatus: SystemStatusSnapshot | null;
  modelStatus: ModelStatusResponse | null;
  tasks: TaskRecord[];
  searchQuery: string;
}

type TaskTab = 'today' | 'upcoming' | 'completed';

export function HomeDashboardPage({
  onSelectModule,
  onPrefillPrompt,
  systemStatus,
  modelStatus,
  tasks,
  searchQuery,
}: HomeDashboardPageProps) {
  const [taskTab, setTaskTab] = useState<TaskTab>('today');

  const query = searchQuery.trim().toLowerCase();
  const matchingTasks = query
    ? tasks.filter(
        (t) =>
          t.user_request.toLowerCase().includes(query) ||
          t.description.toLowerCase().includes(query),
      )
    : tasks;

  const todayCount = matchingTasks.filter(
    (t) =>
      t.status === 'Running' ||
      t.status === 'AwaitingApproval' ||
      t.status === 'Pending',
  ).length;
  const upcomingCount = matchingTasks.filter(
    (t) => t.status === 'Pending',
  ).length;
  const completedCount = matchingTasks.filter(
    (t) => t.status === 'Completed',
  ).length;

  const filteredTasks = matchingTasks.filter((t) => {
    if (taskTab === 'completed') return t.status === 'Completed';
    if (taskTab === 'upcoming') return t.status === 'Pending';
    return t.status !== 'Completed';
  });

  const localAiOnline = Boolean(modelStatus?.loaded);
  const backendOnline = Boolean(systemStatus?.backend_connected);

  return (
    <div className="flex-1 grid grid-cols-1 xl:grid-cols-[1fr_344px] gap-2 items-stretch">
      {/* Center Column */}
      <div className="flex flex-col gap-2.5 min-w-0">
        {/* Hero Welcome Banner */}
        <section
          aria-label="Welcome Banner"
          className="relative rounded-[16px] overflow-hidden border border-[#6366F1]/55 shadow-[0_0_32px_rgba(99,102,241,0.28)] h-[176px] flex items-center justify-between px-6 py-4 bg-gradient-to-r from-[#0F172A] via-[#1E1B4B] to-[#312E81]"
        >
          <div
            className="absolute inset-0 bg-gradient-to-r from-[#080D2A]/80 via-[#13194B]/40 to-transparent"
            aria-hidden="true"
          />

          <div className="relative z-10 flex flex-col gap-1.5 max-w-[460px]">
            <span className="font-body text-[15px] text-[#F1F5F9] inline-flex items-center gap-1.5">
              Edge-First Hybrid Desktop Workspace
              <span
                className="material-symbols-outlined text-[16px] text-[#FBBF24]"
                style={{ fontVariationSettings: "'FILL' 1" }}
                aria-hidden="true"
              >
                waving_hand
              </span>
            </span>
            <h1 className="font-title text-[32px] font-bold tracking-tight text-white leading-none">
              Welcome to{' '}
              <span className="text-[#38BDF8] drop-shadow-[0_0_16px_rgba(56,189,248,0.7)]">
                EPINO AI
              </span>
            </h1>
            <p className="font-body text-[15px] text-[#E2E8F0]">
              Your local-first AI workspace powered by UNICON 2.0
            </p>
            <div className="mt-1 inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-gradient-to-r from-[#6D28D9]/75 via-[#4F46E5]/70 to-[#2563EB]/70 border border-[#A855F7]/65 w-fit shadow-[0_0_16px_rgba(139,92,246,0.45)]">
              <span
                className="material-symbols-outlined text-[13px] text-[#F472B6]"
                style={{ fontVariationSettings: "'FILL' 1" }}
                aria-hidden="true"
              >
                lock
              </span>
              <span className="font-label text-[11.5px] font-medium text-white">
                Private &nbsp;•&nbsp; Secure &nbsp;•&nbsp; Fast &nbsp;•&nbsp; Smart
              </span>
            </div>
          </div>

          {/* Right Holographic Orb & Quote */}
          <div className="relative z-10 hidden sm:flex items-center gap-4">
            <div className="w-[144px] h-[144px] rounded-full flex items-center justify-center relative">
              <div className="absolute inset-0 rounded-full bg-gradient-to-tr from-[#38BDF8]/50 via-[#818CF8]/45 to-[#EC4899]/50 blur-lg" />
              <img
                src="/logo.jpeg"
                alt="EPINO AI Hologram"
                className="relative w-[138px] h-[138px] rounded-full object-cover orb-blend"
              />
            </div>
            <p className="hidden md:block font-body italic text-[13.5px] text-[#F1F5F9] leading-snug max-w-[115px]">
              “Smarter Tools.
              <br />
              Bigger Possibilities.”
            </p>
          </div>
        </section>

        {/* 6 Quick Feature Cards Row */}
        <section
          aria-label="Workspace Modules"
          className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5"
        >
          {QUICK_FEATURE_CARDS.map((card) => (
            <button
              key={card.id}
              type="button"
              onClick={() => onSelectModule(card.targetModule)}
              className={`rounded-[14px] p-2.5 bg-gradient-to-br ${card.gradientClass} border flex flex-col justify-between h-[94px] hover:brightness-110 transition-all text-left`}
            >
              <div
                className={`w-9 h-9 rounded-[9px] bg-white/15 border ${card.iconBgClass} flex items-center justify-center text-white`}
              >
                <span
                  className="material-symbols-outlined text-[19px]"
                  style={{ fontVariationSettings: "'FILL' 1" }}
                  aria-hidden="true"
                >
                  {card.icon}
                </span>
              </div>
              <div className="w-full">
                <div className="font-title text-[13px] font-semibold text-white leading-tight truncate">
                  {card.title}
                </div>
                <div
                  className={`flex items-center justify-between text-[10px] ${card.subtitleClass} mt-0.5`}
                >
                  <span className="truncate">{card.subtitle}</span>
                  <span aria-hidden="true">&gt;</span>
                </div>
              </div>
            </button>
          ))}
        </section>

        {/* Middle 2-Column Split: Today's Tasks & Upcoming Schedule */}
        <div className="flex-1 grid grid-cols-1 lg:grid-cols-[1.34fr_1fr] gap-2.5 items-stretch">
          {/* Today's Tasks */}
          <section
            aria-label="Today's Tasks"
            className="neon-panel rounded-[16px] border p-3.5 flex flex-col gap-2"
          >
            <header className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="w-6 h-6 rounded-[7px] bg-[#8B5CF6]/25 border border-[#A78BFA]/45 flex items-center justify-center text-[#C4B5FD]">
                  <span className="material-symbols-outlined text-[15px]" aria-hidden="true">
                    assignment
                  </span>
                </span>
                <h2 className="font-title text-[15px] font-semibold text-[var(--text-primary)]">
                  Today&apos;s Tasks
                </h2>
              </div>
              <button
                type="button"
                onClick={() => onSelectModule('task-history')}
                className="text-[11px] text-[var(--text-secondary)] hover:text-[var(--text-primary)] inline-flex items-center gap-1"
              >
                <span>View All</span>
                <span aria-hidden="true">&rarr;</span>
              </button>
            </header>

            {/* Filter Pills */}
            <div className="flex items-center gap-2">
              {(
                [
                  { id: 'today', label: `Today (${todayCount})` },
                  { id: 'upcoming', label: `Upcoming (${upcomingCount})` },
                  { id: 'completed', label: `Completed (${completedCount})` },
                ] as const
              ).map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setTaskTab(tab.id)}
                  className={
                    taskTab === tab.id
                      ? 'px-3 py-1 rounded-full bg-gradient-to-r from-[#6366F1] to-[#8B5CF6] text-white text-[11.5px] font-medium shadow-[0_0_12px_rgba(139,92,246,0.45)] tabular-nums'
                      : 'px-3 py-1 rounded-full bg-[var(--surface-row)] border border-[var(--border-subtle)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] text-[11.5px] font-medium tabular-nums'
                  }
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="flex-1 flex flex-col gap-2">
              {filteredTasks.length === 0 ? (
                <div className="flex-1 rounded-[10px] border border-dashed border-[var(--border-strong)] p-4 flex flex-col items-center justify-center text-center gap-1.5">
                  <span
                    className="material-symbols-outlined text-[24px] text-[var(--text-muted)]"
                    aria-hidden="true"
                  >
                    inbox
                  </span>
                  <p className="text-[12px] font-medium text-[var(--text-primary)]">
                    {backendOnline
                      ? 'No tasks recorded in this view yet.'
                      : 'Waiting for local backend connection.'}
                  </p>
                  <p className="text-[11px] text-[var(--text-muted)]">
                    Submit a command below or open My Files to begin a verified local task.
                  </p>
                </div>
              ) : (
                filteredTasks.slice(0, 5).map((task) => (
                  <div
                    key={task.id}
                    className="flex items-center justify-between gap-2 px-3 py-2 rounded-[10px] epino-card-row border border-[var(--border-subtle)]"
                  >
                    <div className="min-w-0">
                      <div className="font-title text-[12.5px] font-semibold text-[var(--text-primary)] truncate">
                        {task.user_request}
                      </div>
                      <div className="font-body text-[10.5px] text-[var(--text-secondary)] truncate mt-0.5">
                        {task.description}
                      </div>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <span className="text-[10.5px] text-[var(--text-muted)] tabular-nums">
                        {new Date(task.created_at).toLocaleTimeString([], {
                          hour: '2-digit',
                          minute: '2-digit',
                        })}
                      </span>
                      <TaskStatusBadge status={task.status} />
                    </div>
                  </div>
                ))
              )}
            </div>
          </section>

          {/* Upcoming Schedule */}
          <section
            aria-label="Upcoming Schedule"
            className="neon-panel rounded-[16px] border p-3.5 flex flex-col gap-2"
          >
            <header className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="w-6 h-6 rounded-[7px] bg-[#3B82F6]/25 border border-[#60A5FA]/45 flex items-center justify-center text-[#93C5FD]">
                  <span className="material-symbols-outlined text-[15px]" aria-hidden="true">
                    calendar_month
                  </span>
                </span>
                <h2 className="font-title text-[15px] font-semibold text-[var(--text-primary)]">
                  Upcoming Schedule
                </h2>
              </div>
              <button
                type="button"
                onClick={() => onSelectModule('ai-workflows')}
                className="text-[11px] text-[var(--text-secondary)] hover:text-[var(--text-primary)] inline-flex items-center gap-1"
              >
                <span>Workflows</span>
                <span aria-hidden="true">&rarr;</span>
              </button>
            </header>

            <div className="flex-1 rounded-[10px] border border-dashed border-[var(--border-strong)] p-4 flex flex-col items-center justify-center text-center gap-1.5">
              <span
                className="material-symbols-outlined text-[24px] text-[var(--text-muted)]"
                aria-hidden="true"
              >
                event_note
              </span>
              <p className="text-[12px] font-medium text-[var(--text-primary)]">
                No queued workflows scheduled.
              </p>
              <p className="text-[11px] text-[var(--text-muted)]">
                Multi-step workflows created in AI Workflows appear here once scheduled.
              </p>
            </div>
          </section>
        </div>
      </div>

      {/* Right Column: System Status, Quick Actions, Recent Activity */}
      <aside className="flex flex-col gap-2.5">
        {/* System Status */}
        <section
          aria-label="System Status"
          className="neon-panel rounded-[16px] border p-3 flex flex-col gap-2"
        >
          <header className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="w-6 h-6 rounded-full bg-[#10B981]/25 border border-[#34D399]/55 flex items-center justify-center text-[#34D399]">
                <span
                  className="material-symbols-outlined text-[14px]"
                  style={{ fontVariationSettings: "'FILL' 1" }}
                  aria-hidden="true"
                >
                  radar
                </span>
              </span>
              <h2 className="font-title text-[14px] font-semibold text-[var(--text-primary)]">
                System Status
              </h2>
            </div>
            <span
              className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full border text-[10.5px] font-medium ${
                backendOnline
                  ? 'bg-[#065F46]/70 border-[#10B981]/55 text-[#34D399]'
                  : 'bg-amber-500/15 border-amber-500/45 text-amber-400'
              }`}
            >
              <span
                className={`w-1.5 h-1.5 rounded-full ${
                  backendOnline ? 'bg-[#34D399]' : 'bg-amber-400'
                }`}
              />
              {backendOnline ? 'Backend Online' : 'UI Only (Phase 1)'}
            </span>
          </header>

          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => onSelectModule('model-manager')}
              className="rounded-[11px] p-2.5 epino-card-row border border-[var(--border-subtle)] hover:border-[#34D399]/60 flex items-center gap-2 text-left"
            >
              <div className="w-8 h-8 rounded-full bg-[#10B981]/20 border border-[#34D399]/50 flex items-center justify-center text-[#34D399] shrink-0">
                <span className="material-symbols-outlined text-[17px]" aria-hidden="true">
                  psychology
                </span>
              </div>
              <div className="leading-tight min-w-0">
                <div className="text-[11.5px] font-semibold text-[var(--text-primary)]">
                  Local AI
                </div>
                <div
                  className={`text-[10px] ${
                    localAiOnline ? 'text-[#34D399]' : 'text-amber-400'
                  }`}
                >
                  {localAiOnline ? 'UNICON 2.0 Ready' : 'Not Loaded'}
                </div>
                <div className="text-[9.5px] text-[var(--text-muted)] truncate">
                  {modelStatus?.runtime ?? 'Inspect models/'}
                </div>
              </div>
            </button>

            <button
              type="button"
              onClick={() => onSelectModule('cloud-storage')}
              className="rounded-[11px] p-2.5 epino-card-row border border-[var(--border-subtle)] hover:border-[#38BDF8]/60 flex items-center gap-2 text-left"
            >
              <div className="w-8 h-8 rounded-full bg-[#3B82F6]/20 border border-[#60A5FA]/50 flex items-center justify-center text-[#38BDF8] shrink-0">
                <span className="material-symbols-outlined text-[17px]" aria-hidden="true">
                  cloud
                </span>
              </div>
              <div className="leading-tight min-w-0">
                <div className="text-[11.5px] font-semibold text-[var(--text-primary)]">
                  Cloud Services
                </div>
                <div className="text-[10px] text-[#38BDF8]">Optional</div>
                <div className="text-[9.5px] text-[var(--text-muted)] truncate">
                  {systemStatus?.cloud_optional_configured
                    ? 'Configured'
                    : 'Not Configured'}
                </div>
              </div>
            </button>

            <div className="rounded-[11px] p-2.5 epino-card-row border border-[var(--border-subtle)] flex flex-col gap-1.5">
              <div className="flex items-center gap-2">
                <div className="w-7 h-7 rounded-full bg-[#8B5CF6]/20 border border-[#A78BFA]/50 flex items-center justify-center text-[#C4B5FD] shrink-0">
                  <span className="material-symbols-outlined text-[15px]" aria-hidden="true">
                    database
                  </span>
                </div>
                <div className="leading-tight min-w-0">
                  <div className="text-[11.5px] font-semibold text-[var(--text-primary)]">
                    Storage
                  </div>
                  <div className="text-[9.5px] text-[var(--text-secondary)] tabular-nums truncate">
                    {systemStatus?.storage_used_gb != null &&
                    systemStatus.storage_quota_gb != null
                      ? `${systemStatus.storage_used_gb.toFixed(1)} GB / ${systemStatus.storage_quota_gb} GB`
                      : 'Pending backend'}
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-1.5">
                <div className="flex-1 h-1.5 rounded-full bg-[var(--border-subtle)] overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-[#A855F7] to-[#38BDF8]"
                    style={{
                      width:
                        systemStatus?.storage_used_gb != null &&
                        systemStatus.storage_quota_gb
                          ? `${Math.min(
                              100,
                              Math.round(
                                (systemStatus.storage_used_gb /
                                  systemStatus.storage_quota_gb) *
                                  100,
                              ),
                            )}%`
                          : '0%',
                    }}
                  />
                </div>
                <span className="text-[9.5px] text-[var(--text-muted)] tabular-nums">
                  {systemStatus?.storage_used_gb != null &&
                  systemStatus.storage_quota_gb
                    ? `${Math.round(
                        (systemStatus.storage_used_gb /
                          systemStatus.storage_quota_gb) *
                          100,
                      )}%`
                    : '--'}
                </span>
              </div>
            </div>

            <div className="rounded-[11px] p-2.5 epino-card-row border border-[var(--border-subtle)] flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-[#10B981]/20 border border-[#34D399]/50 flex items-center justify-center text-[#34D399] shrink-0">
                <span className="material-symbols-outlined text-[17px]" aria-hidden="true">
                  wifi
                </span>
              </div>
              <div className="leading-tight min-w-0">
                <div className="text-[11.5px] font-semibold text-[var(--text-primary)]">
                  Internet
                </div>
                <div className="text-[10px] text-[var(--text-secondary)]">
                  {systemStatus
                    ? systemStatus.internet_connected
                      ? 'Connected'
                      : 'Offline (Local OK)'
                    : navigator.onLine
                      ? 'Browser Online'
                      : 'Offline'}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Quick Actions */}
        <section
          aria-label="Quick Actions"
          className="neon-panel rounded-[16px] border p-3 flex flex-col gap-2"
        >
          <header className="flex items-center gap-2">
            <span className="w-6 h-6 rounded-full bg-[#8B5CF6]/25 border border-[#A78BFA]/45 flex items-center justify-center text-[#C4B5FD]">
              <span
                className="material-symbols-outlined text-[14px]"
                style={{ fontVariationSettings: "'FILL' 1" }}
                aria-hidden="true"
              >
                bolt
              </span>
            </span>
            <h2 className="font-title text-[14px] font-semibold text-[var(--text-primary)]">
              Quick Actions
            </h2>
          </header>

          <div className="grid grid-cols-2 gap-2">
            {QUICK_ACTIONS.map((action) => (
              <button
                key={action.id}
                type="button"
                onClick={() =>
                  onPrefillPrompt(action.promptTemplate, action.targetModule)
                }
                className={`flex items-center justify-between px-2.5 py-2 rounded-[10px] bg-gradient-to-r ${action.buttonClass} border text-white hover:brightness-110 transition-all`}
              >
                <span className="flex items-center gap-1.5 text-[11px] font-medium whitespace-nowrap truncate">
                  <span
                    className={`material-symbols-outlined text-[15px] ${action.iconClass}`}
                    style={{ fontVariationSettings: "'FILL' 1" }}
                    aria-hidden="true"
                  >
                    {action.icon}
                  </span>
                  {action.label}
                </span>
                <span className="text-white/70 text-[10px]" aria-hidden="true">
                  &gt;
                </span>
              </button>
            ))}
          </div>
        </section>

        {/* Recent Activity */}
        <section
          aria-label="Recent Activity"
          className="flex-1 neon-panel rounded-[16px] border p-3 flex flex-col gap-2"
        >
          <header className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="w-6 h-6 rounded-full bg-[#3B82F6]/25 border border-[#60A5FA]/45 flex items-center justify-center text-[#93C5FD]">
                <span className="material-symbols-outlined text-[14px]" aria-hidden="true">
                  history
                </span>
              </span>
              <h2 className="font-title text-[14px] font-semibold text-[var(--text-primary)]">
                Recent Activity
              </h2>
            </div>
            <button
              type="button"
              onClick={() => onSelectModule('task-history')}
              className="text-[11px] text-[var(--text-secondary)] hover:text-[var(--text-primary)] inline-flex items-center gap-1"
            >
              <span>View All</span>
              <span aria-hidden="true">&rarr;</span>
            </button>
          </header>

          {tasks.length === 0 ? (
            <div className="flex-1 rounded-[10px] border border-dashed border-[var(--border-strong)] p-3 flex items-center justify-center text-center text-[11px] text-[var(--text-muted)]">
              No verified execution history yet.
            </div>
          ) : (
            <div className="flex-1 flex flex-col gap-2">
              {tasks.slice(0, 3).map((t) => (
                <div
                  key={t.id}
                  className="flex items-center justify-between gap-2 px-2.5 py-2 rounded-[10px] epino-card-row border border-[var(--border-subtle)]"
                >
                  <div className="min-w-0">
                    <div className="font-title text-[12px] font-semibold text-[var(--text-primary)] truncate">
                      {t.description}
                    </div>
                    <div className="font-secondary text-[10px] text-[var(--text-muted)] truncate">
                      {t.tools_used.join(', ') || 'UNICON 2.0'}
                    </div>
                  </div>
                  <TaskStatusBadge status={t.status} />
                </div>
              ))}
            </div>
          )}
        </section>
      </aside>
    </div>
  );
}
