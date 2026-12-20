import type { EpinoError, TaskStatus } from '../types/epino';

const STATUS_STYLE: Record<TaskStatus, string> = {
  Pending: 'bg-amber-500/20 border-amber-500/50 text-amber-400',
  Running: 'bg-blue-500/20 border-blue-500/50 text-blue-400',
  AwaitingApproval: 'bg-purple-500/20 border-purple-500/50 text-purple-300',
  Completed: 'bg-emerald-500/20 border-emerald-500/50 text-emerald-400',
  Failed: 'bg-rose-500/20 border-rose-500/50 text-rose-400',
  Cancelled: 'bg-slate-500/20 border-slate-500/40 text-slate-400',
};

export function TaskStatusBadge({ status }: { status: TaskStatus }) {
  return (
    <span
      className={`px-2 py-0.5 rounded-full border text-[10px] font-medium whitespace-nowrap ${STATUS_STYLE[status]}`}
    >
      {status}
    </span>
  );
}

export function ErrorBanner({
  error,
  onRetry,
}: {
  error: EpinoError;
  onRetry?: () => void;
}) {
  return (
    <div
      role="alert"
      className="rounded-[10px] border border-rose-500/45 bg-rose-500/10 px-3.5 py-2.5 flex items-start justify-between gap-3 text-[12px]"
    >
      <div className="flex items-start gap-2.5 min-w-0">
        <span
          className="material-symbols-outlined text-[18px] text-rose-400 shrink-0 mt-0.5"
          aria-hidden="true"
        >
          error
        </span>
        <div className="min-w-0">
          <div className="font-semibold text-[var(--text-primary)]">
            {error.user_message}{' '}
            <span className="text-[10px] font-mono text-rose-400">
              [{error.code}]
            </span>
          </div>
          <p className="text-[11px] text-[var(--text-secondary)] mt-0.5">
            {error.remediation}
          </p>
        </div>
      </div>
      {error.retryable && onRetry ? (
        <button
          type="button"
          onClick={onRetry}
          className="shrink-0 px-2.5 py-1 rounded-[6px] border border-rose-400/50 text-[11px] font-medium text-rose-300 hover:bg-rose-500/20 transition-colors"
        >
          Retry
        </button>
      ) : null}
    </div>
  );
}
