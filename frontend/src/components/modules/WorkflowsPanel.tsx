import { useState } from 'react';
import {
  runBatchCompressWorkflowApi,
  runSummarizeEmailWorkflowApi,
} from '../../services/api';
import type { ApprovalRequest, CommPlatform, EpinoError } from '../../types/epino';

interface WorkflowsPanelProps {
  onRequireApproval: (req: ApprovalRequest) => void;
  onError: (err: EpinoError) => void;
}

export function WorkflowsPanel({
  onRequireApproval,
  onError,
}: WorkflowsPanelProps) {
  const [docPaths, setDocPaths] = useState('');
  const [recipient, setRecipient] = useState('');
  const [platform, setPlatform] = useState<CommPlatform>('gmail');
  const [imagePaths, setImagePaths] = useState('');
  const [outputDir, setOutputDir] = useState('');
  const [busy, setBusy] = useState(false);

  const runDocEmailWorkflow = async (e: React.FormEvent) => {
    e.preventDefault();
    const paths = docPaths.split(/[\r\n,]+/).map((s) => s.trim()).filter(Boolean);
    if (paths.length === 0 || !recipient.trim()) return;
    setBusy(true);
    const res = await runSummarizeEmailWorkflowApi({
      file_paths: paths,
      recipient: recipient.trim(),
      platform,
    });
    setBusy(false);
    if (!res.ok) return onError(res.error);
    onRequireApproval(res.data.approval_required);
  };

  const runImageWorkflow = async (e: React.FormEvent) => {
    e.preventDefault();
    const paths = imagePaths.split(/[\r\n,]+/).map((s) => s.trim()).filter(Boolean);
    if (paths.length === 0 || !outputDir.trim()) return;
    setBusy(true);
    const res = await runBatchCompressWorkflowApi({
      image_paths: paths,
      output_dir: outputDir.trim(),
      quality: 80,
    });
    setBusy(false);
    if (!res.ok) return onError(res.error);
    onRequireApproval(res.data.approval_required);
  };

  return (
    <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-3 text-[12px] overflow-y-auto neon-scroll">
      <form
        onSubmit={(e) => void runDocEmailWorkflow(e)}
        className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2.5"
      >
        <h2 className="font-semibold text-[var(--text-primary)]">
          Workflow 1: Summarize Docs &rarr; Draft Message
        </h2>
        <p className="text-[11px] text-[var(--text-secondary)]">
          Reads authorized docs locally, summarizes via UMICON 2.0, and pauses at Approval Gate before sending.
        </p>
        <input
          type="text"
          value={docPaths}
          onChange={(e) => setDocPaths(e.target.value)}
          placeholder="Authorized document path(s), comma-separated"
          className="w-full h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
        />
        <div className="flex gap-2">
          <select
            value={platform}
            onChange={(e) => setPlatform(e.target.value as CommPlatform)}
            className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2 text-[var(--text-primary)]"
          >
            <option value="gmail">Gmail</option>
            <option value="outlook">Outlook</option>
            <option value="telegram">Telegram</option>
            <option value="whatsapp">WhatsApp</option>
          </select>
          <input
            type="text"
            value={recipient}
            onChange={(e) => setRecipient(e.target.value)}
            placeholder="Recipient"
            className="flex-1 h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
          />
        </div>
        <button
          type="submit"
          disabled={busy}
          className="px-4 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-45"
        >
          Run Summarize &amp; Draft
        </button>
      </form>

      <form
        onSubmit={(e) => void runImageWorkflow(e)}
        className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2.5"
      >
        <h2 className="font-semibold text-[var(--text-primary)]">
          Workflow 2: Batch Compress Authorized Images
        </h2>
        <p className="text-[11px] text-[var(--text-secondary)]">
          Lists affected images and requires Step 6 Approval Gate confirmation before writing output files.
        </p>
        <input
          type="text"
          value={imagePaths}
          onChange={(e) => setImagePaths(e.target.value)}
          placeholder="Authorized image path(s), comma-separated"
          className="w-full h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
        />
        <input
          type="text"
          value={outputDir}
          onChange={(e) => setOutputDir(e.target.value)}
          placeholder="Writable authorized output folder"
          className="w-full h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
        />
        <button
          type="submit"
          disabled={busy}
          className="px-4 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-45"
        >
          Prepare Batch Compression
        </button>
      </form>
    </div>
  );
}
