import type { FormEvent } from 'react';

interface NeonPromptBarProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: (prompt: string) => void;
  onAttachClick: () => void;
  onVoiceClick: () => void;
  isSubmitting: boolean;
}

export function NeonPromptBar({
  value,
  onChange,
  onSubmit,
  onAttachClick,
  onVoiceClick,
  isSubmitting,
}: NeonPromptBarProps) {
  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || isSubmitting) return;
    onSubmit(trimmed);
  };

  return (
    <div className="shrink-0 z-30 neon-prompt-ring rounded-full">
      <form
        id="neon-prompt-form"
        onSubmit={handleSubmit}
        className="w-full h-[44px] rounded-full neon-prompt-inner px-2.5 flex items-center gap-2.5"
      >
        <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-[#38BDF8]/35 to-[#A855F7]/45 border border-[#38BDF8]/60 flex items-center justify-center text-[#38BDF8] shrink-0">
          <span
            className="material-symbols-outlined text-[17px]"
            style={{ fontVariationSettings: "'FILL' 1" }}
            aria-hidden="true"
          >
            auto_awesome
          </span>
        </div>
        <span className="hidden sm:inline-flex items-center px-2.5 py-0.5 rounded-full bg-[#6366F1]/20 border border-[#818CF8]/45 text-[10.5px] font-semibold tracking-wide text-[var(--accent-primary)] shrink-0">
          UNICON 2.0
        </span>
        <input
          id="neon-prompt-input"
          type="text"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          aria-label="Ask EPINO AI UNICON 2.0"
          placeholder='Ask UNICON 2.0 to do anything... (e.g. "Summarize this PDF", "Draft an email")'
          className="flex-1 bg-transparent border-none text-[13px] text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:ring-0 focus:outline-none min-w-0"
        />
        <button
          type="button"
          onClick={onAttachClick}
          aria-label="Attach or select authorized folder"
          className="w-8 h-8 rounded-full hover:bg-white/10 text-[var(--text-secondary)] flex items-center justify-center shrink-0"
        >
          <span className="material-symbols-outlined text-[17px]" aria-hidden="true">
            attach_file
          </span>
        </button>
        <button
          type="button"
          onClick={onVoiceClick}
          aria-label="Audio transcription module"
          className="w-8 h-8 rounded-full hover:bg-white/10 text-[var(--text-secondary)] flex items-center justify-center shrink-0"
        >
          <span className="material-symbols-outlined text-[17px]" aria-hidden="true">
            mic
          </span>
        </button>
        <button
          type="submit"
          disabled={isSubmitting || value.trim().length === 0}
          className="h-[34px] px-5 rounded-full bg-gradient-to-r from-[#2563EB] via-[#7C3AED] to-[#C084FC] text-white font-label text-[12.5px] font-semibold shadow-[0_0_18px_rgba(124,58,237,0.5)] hover:brightness-110 disabled:opacity-50 transition-all inline-flex items-center gap-1.5 shrink-0"
        >
          <span
            className="material-symbols-outlined text-[15px]"
            style={{ fontVariationSettings: "'FILL' 1" }}
            aria-hidden="true"
          >
            send
          </span>
          <span>{isSubmitting ? 'Running...' : 'Send'}</span>
        </button>
      </form>
    </div>
  );
}
