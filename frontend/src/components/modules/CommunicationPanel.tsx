import { useState } from 'react';
import {
  checkUnreadMessagesApi,
  deleteCommCredentialApi,
  draftCommunicationApi,
  saveCommCredentialApi,
} from '../../services/api';
import type {
  ApprovalRequest,
  CommPlatform,
  CommunicationAccount,
  EpinoError,
} from '../../types/epino';

interface CommunicationPanelProps {
  accounts: CommunicationAccount[];
  onRefreshAccounts: () => void;
  onRequireApproval: (req: ApprovalRequest) => void;
  onError: (err: EpinoError) => void;
}

export function CommunicationPanel({
  accounts,
  onRefreshAccounts,
  onRequireApproval,
  onError,
}: CommunicationPanelProps) {
  const [platform, setPlatform] = useState<CommPlatform>('gmail');
  const [recipient, setRecipient] = useState('');
  const [subject, setSubject] = useState('EPINO AI Update');
  const [instruction, setInstruction] = useState('');
  const [credKey, setCredKey] = useState('gmail_oauth_token');
  const [credValue, setCredValue] = useState('');
  const [unreadResult, setUnreadResult] = useState<string>('');
  const [busy, setBusy] = useState(false);

  const handleCheckUnread = async () => {
    setBusy(true);
    const res = await checkUnreadMessagesApi(platform, 5);
    setBusy(false);
    if (!res.ok) return onError(res.error);
    const lines = res.data.items.map(
      (i) => `• ${i.sender} — ${i.subject}\n  ${i.snippet}`,
    );
    setUnreadResult(
      `[${res.data.platform.toUpperCase()}] ${res.data.count} unread\n${res.data.summary}${
        lines.length ? `\n\n${lines.join('\n')}` : ''
      }`,
    );
  };

  const handleDraft = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!recipient.trim() || !instruction.trim()) return;
    setBusy(true);
    const res = await draftCommunicationApi({
      platform,
      recipient: recipient.trim(),
      subject: subject.trim() || 'EPINO AI Message',
      instruction: instruction.trim(),
    });
    setBusy(false);
    if (!res.ok) return onError(res.error);
    onRequireApproval(res.data.approval_required);
  };

  const handleSaveCred = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!credValue.trim()) return;
    const res = await saveCommCredentialApi(credKey, credValue.trim());
    if (!res.ok) return onError(res.error);
    setCredValue('');
    onRefreshAccounts();
  };

  return (
    <div className="flex-1 flex flex-col gap-3 overflow-y-auto neon-scroll pr-1 text-[12px]">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        {accounts.map((acc) => (
          <div
            key={acc.platform}
            className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3 flex flex-col gap-1"
          >
            <div className="flex items-center justify-between gap-2">
              <span className="font-semibold text-[var(--text-primary)]">{acc.label}</span>
              <span
                className={`px-2 py-0.5 rounded-full text-[10px] border ${
                  acc.connected
                    ? 'bg-emerald-500/20 border-emerald-500/45 text-emerald-400'
                    : 'bg-slate-500/15 border-slate-500/35 text-[var(--text-muted)]'
                }`}
              >
                {acc.connected ? 'Keychain Ready' : 'Not Connected'}
              </span>
            </div>
            <p className="text-[11px] text-[var(--text-secondary)]">{acc.notes}</p>
          </div>
        ))}
      </div>

      <form
        onSubmit={(e) => void handleDraft(e)}
        className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2"
      >
        <h2 className="font-semibold text-[var(--text-primary)]">
          Draft Outbound Message (Requires Step 6 Approval Gate)
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
          <select
            value={platform}
            onChange={(e) => setPlatform(e.target.value as CommPlatform)}
            className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2.5 text-[var(--text-primary)]"
          >
            <option value="gmail">Gmail API</option>
            <option value="outlook">Microsoft Graph (Outlook)</option>
            <option value="telegram">Telegram Bot API</option>
            <option value="whatsapp">WhatsApp Business Cloud</option>
          </select>
          <input
            type="text"
            value={recipient}
            onChange={(e) => setRecipient(e.target.value)}
            placeholder="Recipient email, chat_id, or phone..."
            className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
          />
          <input
            type="text"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="Subject"
            className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
          />
        </div>
        <textarea
          rows={3}
          value={instruction}
          onChange={(e) => setInstruction(e.target.value)}
          placeholder="What should UNICON 2.0 draft?"
          className="w-full rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] p-2.5 text-[var(--text-primary)]"
        />
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="submit"
            disabled={busy || !recipient.trim() || !instruction.trim()}
            className="px-4 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-45"
          >
            {busy ? 'Working...' : 'Prepare Draft for Approval'}
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => void handleCheckUnread()}
            className="px-4 py-1.5 rounded-[8px] border border-[var(--border-strong)] text-[var(--text-primary)] disabled:opacity-45"
          >
            Check &amp; Summarize Unread
          </button>
        </div>
      </form>

      {unreadResult ? (
        <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5">
          <h3 className="font-semibold text-[var(--text-primary)] mb-1">
            Unread Inbox Check
          </h3>
          <pre className="whitespace-pre-wrap font-body text-[11.5px] text-[var(--text-secondary)]">
            {unreadResult}
          </pre>
        </div>
      ) : null}

      <form
        onSubmit={(e) => void handleSaveCred(e)}
        className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2"
      >
        <h2 className="font-semibold text-[var(--text-primary)]">
          OS Secure Keychain Credentials (Never Stored in Frontend or Logs)
        </h2>
        <div className="flex flex-wrap items-center gap-2">
          <select
            value={credKey}
            onChange={(e) => setCredKey(e.target.value)}
            className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2.5 text-[var(--text-primary)]"
          >
            <option value="gmail_oauth_token">gmail_oauth_token</option>
            <option value="ms_graph_oauth_token">ms_graph_oauth_token</option>
            <option value="telegram_bot_token">telegram_bot_token</option>
            <option value="whatsapp_access_token">whatsapp_access_token</option>
            <option value="whatsapp_phone_number_id">whatsapp_phone_number_id</option>
          </select>
          <input
            type="password"
            value={credValue}
            onChange={(e) => setCredValue(e.target.value)}
            placeholder="Paste token to store in OS keychain..."
            className="flex-1 min-w-[200px] h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
          />
          <button
            type="submit"
            className="h-9 px-3.5 rounded-[8px] bg-emerald-600 text-white font-medium"
          >
            Save to Keychain
          </button>
          <button
            type="button"
            onClick={() => {
              void deleteCommCredentialApi(credKey).then((res) => {
                if (!res.ok) onError(res.error);
                else onRefreshAccounts();
              });
            }}
            className="h-9 px-3 rounded-[8px] border border-rose-500/50 text-rose-400"
          >
            Remove
          </button>
        </div>
      </form>
    </div>
  );
}
