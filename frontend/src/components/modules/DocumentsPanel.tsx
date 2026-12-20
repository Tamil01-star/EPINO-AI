import { useState } from 'react';
import { processDocumentsApi } from '../../services/api';
import type { DocumentCitation, EpinoError } from '../../types/epino';

interface DocumentsPanelProps {
  onError: (err: EpinoError) => void;
}

export function DocumentsPanel({ onError }: DocumentsPanelProps) {
  const [pathsText, setPathsText] = useState('');
  const [action, setAction] = useState<'summarize' | 'extract' | 'compare' | 'qa'>('summarize');
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [answer, setAnswer] = useState<string>('');
  const [citations, setCitations] = useState<DocumentCitation[]>([]);

  const handleRun = async (e: React.FormEvent) => {
    e.preventDefault();
    const paths = pathsText
      .split(/[\r\n,]+/)
      .map((s) => s.trim())
      .filter(Boolean);
    if (paths.length === 0) return;

    setLoading(true);
    const res = await processDocumentsApi(action, paths, question.trim() || undefined);
    setLoading(false);
    if (!res.ok) {
      onError(res.error);
      return;
    }
    if (res.data.sections) {
      setAnswer(
        res.data.sections
          .map((s) => `[${s.file_path} — ${s.location}]\n${s.text}`)
          .join('\n\n'),
      );
      setCitations([]);
    } else {
      setAnswer(res.data.answer ?? '');
      setCitations(res.data.citations ?? []);
    }
  };

  return (
    <div className="flex-1 flex flex-col gap-3 min-h-0">
      <form
        onSubmit={(e) => void handleRun(e)}
        className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 flex flex-col gap-2.5 text-[12px]"
      >
        <div className="flex flex-wrap items-center gap-2">
          <label className="text-[11px] font-medium text-[var(--text-secondary)]">
            Operation:
          </label>
          {(['summarize', 'extract', 'compare', 'qa'] as const).map((op) => (
            <button
              key={op}
              type="button"
              onClick={() => setAction(op)}
              className={`px-2.5 py-1 rounded-[7px] border uppercase text-[10.5px] font-medium ${
                action === op
                  ? 'bg-[#6366F1] border-[#818CF8] text-white'
                  : 'border-[var(--border-strong)] text-[var(--text-secondary)]'
              }`}
            >
              {op}
            </button>
          ))}
        </div>

        <input
          type="text"
          value={pathsText}
          onChange={(e) => setPathsText(e.target.value)}
          placeholder="Authorized file path(s), comma-separated (PDF, DOCX, TXT, CSV, XLSX)"
          className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[12px] text-[var(--text-primary)]"
        />

        {action === 'qa' ? (
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question grounded strictly in the document..."
            className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[12px] text-[var(--text-primary)]"
          />
        ) : null}

        <div className="flex items-center justify-between gap-2">
          <span className="text-[11px] text-[var(--text-muted)]">
            Processed locally with UNICON 2.0 and source/page citations.
          </span>
          <button
            type="submit"
            disabled={loading || !pathsText.trim()}
            className="px-4 py-1.5 rounded-[8px] bg-gradient-to-r from-[#2563EB] to-[#7C3AED] text-white text-[11.5px] font-semibold disabled:opacity-45"
          >
            {loading ? 'Processing...' : 'Run Document Action'}
          </button>
        </div>
      </form>

      <div className="flex-1 rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 overflow-y-auto neon-scroll text-[12px]">
        {answer ? (
          <div className="space-y-3">
            <pre className="whitespace-pre-wrap font-body text-[var(--text-primary)] leading-relaxed">
              {answer}
            </pre>
            {citations.length > 0 ? (
              <div className="border-t border-[var(--border-subtle)] pt-2 space-y-1">
                <div className="text-[11px] font-semibold text-[#38BDF8]">
                  Sources &amp; Citations
                </div>
                {citations.map((c) => (
                  <div
                    key={`${c.file_path}:${c.page_or_location}`}
                    className="text-[11px] text-[var(--text-secondary)] font-mono"
                  >
                    {c.file_path} ({c.page_or_location})
                  </div>
                ))}
              </div>
            ) : null}
          </div>
        ) : (
          <p className="text-[var(--text-muted)]">
            Enter an authorized PDF, DOCX, TXT, CSV, or XLSX path to inspect or summarize it locally.
          </p>
        )}
      </div>
    </div>
  );
}
