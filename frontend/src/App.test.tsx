import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import App from './App';
import { NAV_MODULES } from './data/modules';

describe('EPINO AI Frontend Shell & 12 Modules', () => {
  beforeEach(() => {
    window.localStorage.clear();
    document.documentElement.className = 'dark';
    vi.stubGlobal(
      'fetch',
      vi.fn().mockRejectedValue(new Error('connect ECONNREFUSED 127.0.0.1:8742')),
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('renders all 12 sidebar modules and preserved logo', async () => {
    render(<App />);
    const nav = screen.getByRole('navigation', { name: 'Primary Navigation' });
    const navButtons = nav.querySelectorAll('button');
    expect(navButtons.length).toBe(12);
    for (const mod of NAV_MODULES) {
      expect(nav).toHaveTextContent(mod.label);
    }

    const logos = screen.getAllByAltText(/EPINO AI|User profile/i);
    expect(logos.length).toBeGreaterThanOrEqual(2);
    for (const img of logos) {
      expect(img).toHaveAttribute('src', '/logo.jpeg');
    }

    expect(screen.getByPlaceholderText(/UNICON 2\.0/i)).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText('UI Only (Phase 1)')).toBeInTheDocument();
    });
  });

  it('switches themes between Light, Dark, and System without altering layout', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText('UI Only (Phase 1)')).toBeInTheDocument();
    });
    fireEvent.click(screen.getByRole('button', { name: 'Light mode' }));
    expect(document.documentElement.classList.contains('dark')).toBe(false);

    fireEvent.click(screen.getByRole('button', { name: 'Dark mode' }));
    expect(document.documentElement.classList.contains('dark')).toBe(true);

    fireEvent.click(screen.getByRole('button', { name: 'System theme' }));
    expect(document.documentElement.classList.contains('dark')).toBe(true);
  });

  it('navigates across all wired modules cleanly', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText('UI Only (Phase 1)')).toBeInTheDocument();
    });

    const nav = screen.getByRole('navigation', { name: 'Primary Navigation' });

    fireEvent.click(nav.querySelectorAll('button')[3]!); // Documents
    expect(screen.getByRole('button', { name: 'Run Document Action' })).toBeInTheDocument();

    fireEvent.click(nav.querySelectorAll('button')[4]!); // Media Studio
    expect(screen.getByRole('button', { name: 'Image & OCR (OpenCV)' })).toBeInTheDocument();

    fireEvent.click(nav.querySelectorAll('button')[5]!); // Communication
    expect(screen.getByText(/Draft Outbound Message/i)).toBeInTheDocument();

    fireEvent.click(nav.querySelectorAll('button')[6]!); // AI Workflows
    expect(screen.getByText(/Workflow 1: Summarize Docs/i)).toBeInTheDocument();

    fireEvent.click(nav.querySelectorAll('button')[9]!); // Model Manager
    expect(screen.getByText(/UNICON 2\.0 \(Local Primary Engine\)/i)).toBeInTheDocument();
    expect(screen.getByText(/API_CONNECTION_FAILED/i)).toBeInTheDocument();
  });
});
