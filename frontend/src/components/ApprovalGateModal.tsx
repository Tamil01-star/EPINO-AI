import { useState } from 'react';
import type { ApprovalRequest } from '../types/epino';

interface ApprovalGateModalProps {
  request: ApprovalRequest | null;
  onApprove: (token: string, editedBody?: string) => void;
  onCancel: (token: string) => void;
  isSubmitting: boolean;
}

export function ApprovalGateModal({
  request,
  onApprove,
  onCancel,
  isSubmitting,
}: ApprovalGateModalProps) {
  const [draftBody, setDraftBody] = useState<string>(request?.draft_body ?? '');

  if (!request) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="approval-gate-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/65 backdrop-blur-sm p-4"
    >
      <div className="w-full max-w-[560px] neon-panel rounded-[16px] border border-[#F59E0B]/60 p-5 flex flex-col gap-3">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="w-8 h-8 rounded-[8px] bg-[#F59E0B]/20 border border-[#FBBF24]/60 flex items-center justify-center text-[#FBBF24]">
              <span className="material-symbols-outlined text-[18px]" aria-hidden="true">
                verified_user
              </span>
            </span>
            <div>
              <h2
                id="approval-gate-title"
                className="font-title text-[15px] font-semibold text-[var(--text-primary)]"
              >
                Approval Gate — Review Before Action
              </h2>
              <p className="text-[11px] text-[var(--text-secondary)]">
                Action: <strong className="uppercase">{request.action_type}</strong> via{' '}
                <span className="font-mono">{request.tool_name}</span>
              </p>
            </div>
          </div>
          <span className="px-2 py-0.5 rounded-full bg-amber-500/20 border border-amber-400/50 text-amber-300 text-[10px] font-medium">
            Step 6 Required
          </span>
        </div>

        <div className="rounded-[10px] border border-[var(--border-subtle)] bg-[var(--surface-row)] p-3 text-[12px] flex flex-col gap-1">
          <div>
            <span className="text-[var(--text-muted)]">Target / Recipient: </span>
            <span className="font-medium text-[var(--text-primary)]">{request.target}</span>
          </div>
          <div>
            <span className="text-[var(--text-muted)]">Platform / Scope: </span>
            <span className="font-medium text-[var(--text-primary)]">
              {request.platform_or_scope}
            </span>
          </div>
          {request.affected_paths && request.affected_paths.length > 0 ? (
            <div className="mt-1">
              <span className="text-[var(--text-muted)]">
                Affected paths ({request.affected_paths.length}):
              </span>
              <ul className="mt-1 max-h-24 overflow-y-auto text-[11px] font-mono text-[var(--text-secondary)] list-disc pl-4">
                {request.affected_paths.map((p) => (
                  <li key={p}>{p}</li>
                ))}
              </ul>
            </div>
          ) : null}
        </div>

        <div className="flex flex-col gap-1">
          <label
            htmlFor="approval-draft-body"
            className="text-[11px] font-medium text-[var(--text-secondary)]"
          >
            {request.draft_title}
          </label>
          <textarea
            id="approval-draft-body"
            rows={5}
            readOnly={!request.editable}
            value={draftBody || request.draft_body}
            onChange={(e) => setDraftBody(e.target.value)}
            className="w-full rounded-[10px] border border-[var(--border-strong)] bg-[var(--surface-row)] p-2.5 text-[12px] text-[var(--text-primary)] focus:outline-none focus:ring-1 focus:ring-[#38BDF8]"
          />
        </div>

        <div className="flex items-center justify-end gap-2 pt-1">
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() => onCancel(request.approval_token)}
            className="px-4 py-1.5 rounded-[8px] border border-[var(--border-strong)] text-[12px] font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
          >
            Cancel
          </button>
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() =>
              onApprove(
                request.approval_token,
                request.editable ? draftBody || request.draft_body : undefined,
              )
            }
            className="px-4 py-1.5 rounded-[8px] bg-gradient-to-r from-[#2563EB] to-[#7C3AED] text-white text-[12px] font-semibold hover:brightness-110 disabled:opacity-50"
          >
            {isSubmitting ? 'Executing...' : 'Approve & Execute'}
          </button>
        </div>
      </div>
    </div>
  );
}
