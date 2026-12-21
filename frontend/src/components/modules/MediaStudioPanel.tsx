import { useState } from 'react';
import {
  ocrImageApi,
  processImageApi,
  processVideoApi,
  synthesizeTtsApi,
  transcribeAudioApi,
} from '../../services/api';
import type { EpinoError } from '../../types/epino';

interface MediaStudioPanelProps {
  onError: (err: EpinoError) => void;
}

export function MediaStudioPanel({ onError }: MediaStudioPanelProps) {
  const [tab, setTab] = useState<'image' | 'audio' | 'video'>('image');
  const [sourcePath, setSourcePath] = useState('');
  const [outputPath, setOutputPath] = useState('');
  const [quality, setQuality] = useState(80);
  const [videoOp, setVideoOp] = useState<'trim' | 'extract_audio' | 'convert'>('convert');
  const [startSec, setStartSec] = useState('0');
  const [endSec, setEndSec] = useState('');
  const [ttsText, setTtsText] = useState('');
  const [busy, setBusy] = useState(false);
  const [resultText, setResultText] = useState('');

  const handleImageRun = async (runOcr: boolean) => {
    if (!sourcePath.trim()) return;
    setBusy(true);
    if (runOcr) {
      const res = await ocrImageApi(sourcePath.trim());
      setBusy(false);
      if (!res.ok) return onError(res.error);
      setResultText(res.data.text || '(No text detected)');
      return;
    }
    if (!outputPath.trim()) {
      setBusy(false);
      return;
    }
    const res = await processImageApi({
      source_path: sourcePath.trim(),
      output_path: outputPath.trim(),
      quality,
    });
    setBusy(false);
    if (!res.ok) return onError(res.error);
    setResultText(
      `Saved ${res.data.output_path} (${res.data.source_bytes} B -> ${res.data.output_bytes} B)`,
    );
  };

  const handleAudioRun = async () => {
    if (!sourcePath.trim()) return;
    setBusy(true);
    const res = await transcribeAudioApi(sourcePath.trim());
    setBusy(false);
    if (!res.ok) return onError(res.error);
    setResultText(
      `[${res.data.language}, ${res.data.duration_sec.toFixed(1)}s]\n${res.data.transcript}`,
    );
  };

  const handleTtsRun = async () => {
    if (!ttsText.trim() || !outputPath.trim()) return;
    setBusy(true);
    const res = await synthesizeTtsApi(ttsText.trim(), outputPath.trim());
    setBusy(false);
    if (!res.ok) return onError(res.error);
    setResultText(`Synthesized local speech WAV: ${res.data.output_path} (${res.data.output_bytes} bytes)`);
  };

  const handleVideoRun = async () => {
    if (!sourcePath.trim() || !outputPath.trim()) return;
    setBusy(true);
    const parsedStart = startSec.trim() ? Number(startSec) : undefined;
    const parsedEnd = endSec.trim() ? Number(endSec) : undefined;
    const res = await processVideoApi({
      source_path: sourcePath.trim(),
      output_path: outputPath.trim(),
      operation: videoOp,
      start_sec: videoOp === 'trim' && Number.isFinite(parsedStart) ? parsedStart : undefined,
      end_sec: videoOp === 'trim' && Number.isFinite(parsedEnd) ? parsedEnd : undefined,
    });
    setBusy(false);
    if (!res.ok) return onError(res.error);
    setResultText(`Created ${res.data.output_path} (${res.data.output_bytes} bytes)`);
  };

  return (
    <div className="flex-1 flex flex-col gap-3 min-h-0 text-[12px]">
      <div className="flex items-center gap-2">
        {(
          [
            { id: 'image', label: 'Image & OCR (OpenCV)' },
            { id: 'audio', label: 'Audio (Whisper STT)' },
            { id: 'video', label: 'Video (FFmpeg)' },
          ] as const
        ).map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setTab(item.id)}
            className={`px-3 py-1.5 rounded-[8px] border font-medium ${
              tab === item.id
                ? 'bg-[#6366F1] border-[#818CF8] text-white'
                : 'border-[var(--border-strong)] text-[var(--text-secondary)]'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2.5">
        <input
          type="text"
          value={sourcePath}
          onChange={(e) => setSourcePath(e.target.value)}
          placeholder="Authorized input media path..."
          className="w-full h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
        />

        <input
          type="text"
          value={outputPath}
          onChange={(e) => setOutputPath(e.target.value)}
          placeholder={
            tab === 'audio'
              ? 'Output .wav path inside writable authorized folder (for TTS)...'
              : 'Output path inside writable authorized folder...'
          }
          className="w-full h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
        />

        {tab === 'image' ? (
          <div className="flex flex-wrap items-center gap-2">
            <label className="text-[11px] text-[var(--text-secondary)]">
              Quality: {quality}%
              <input
                type="range"
                min={10}
                max={100}
                value={quality}
                onChange={(e) => setQuality(Number(e.target.value))}
                className="ml-2 align-middle"
              />
            </label>
            <button
              type="button"
              disabled={busy}
              onClick={() => void handleImageRun(false)}
              className="px-3.5 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-50"
            >
              Compress / Convert
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={() => void handleImageRun(true)}
              className="px-3.5 py-1.5 rounded-[8px] border border-[var(--border-strong)] text-[var(--text-primary)] disabled:opacity-50"
            >
              Run Local OCR
            </button>
          </div>
        ) : null}

        {tab === 'audio' ? (
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                disabled={busy || !sourcePath.trim()}
                onClick={() => void handleAudioRun()}
                className="px-3.5 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-50"
              >
                {busy ? 'Transcribing...' : 'Transcribe Audio Locally'}
              </button>
            </div>
            <div className="flex flex-wrap items-center gap-2 pt-1 border-t border-[var(--border-subtle)]">
              <input
                type="text"
                value={ttsText}
                onChange={(e) => setTtsText(e.target.value)}
                placeholder="Text to synthesize offline (local TTS WAV)..."
                className="flex-1 min-w-[200px] h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
              />
              <button
                type="button"
                disabled={busy || !ttsText.trim() || !outputPath.trim()}
                onClick={() => void handleTtsRun()}
                className="px-3.5 py-1.5 rounded-[8px] border border-[var(--border-strong)] text-[var(--text-primary)] disabled:opacity-50"
              >
                Synthesize Speech (TTS)
              </button>
            </div>
          </div>
        ) : null}

        {tab === 'video' ? (
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={videoOp}
              onChange={(e) =>
                setVideoOp(e.target.value as 'trim' | 'extract_audio' | 'convert')
              }
              className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2.5 text-[var(--text-primary)]"
            >
              <option value="convert">Convert Format</option>
              <option value="extract_audio">Extract Audio</option>
              <option value="trim">Trim Video</option>
            </select>
            {videoOp === 'trim' ? (
              <>
                <input
                  type="number"
                  min={0}
                  step="0.5"
                  value={startSec}
                  onChange={(e) => setStartSec(e.target.value)}
                  placeholder="Start sec"
                  className="w-24 h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2.5 text-[var(--text-primary)]"
                />
                <input
                  type="number"
                  min={0}
                  step="0.5"
                  value={endSec}
                  onChange={(e) => setEndSec(e.target.value)}
                  placeholder="End sec"
                  className="w-24 h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2.5 text-[var(--text-primary)]"
                />
              </>
            ) : null}
            <button
              type="button"
              disabled={busy}
              onClick={() => void handleVideoRun()}
              className="px-3.5 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-50"
            >
              {busy ? 'Processing...' : 'Run FFmpeg'}
            </button>
          </div>
        ) : null}
      </div>

      <div className="flex-1 rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 overflow-y-auto neon-scroll">
        <pre className="whitespace-pre-wrap font-body text-[var(--text-primary)]">
          {resultText || 'Local media results and transcripts appear here.'}
        </pre>
      </div>
    </div>
  );
}
