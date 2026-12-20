---
name: ui-design
description: EPINO AI UI design and advanced frontend craft skill. Refer to EPINO AI's existing Stitch UI design files (UI/epino_ai_neon_ai_dashboard.html, UI/*.png, UI/LOGO.jpeg) and apply advanced design systems, Dark/Light/System theming, visual hierarchy, micro-interactions, and accessibility without altering the defined layout or adding unrequested features.
compatibility: opencode
metadata:
  project: epino-ai
  sources: "UI/epino_ai_neon_ai_dashboard.html, anthropics/skills/frontend-design, wshobson/agents (design-system-patterns, visual-design-foundations, interaction-design), vercel-labs/agent-skills/web-design-guidelines"
---

# EPINO AI — UI Design & Advanced UI Craft

Use this skill whenever designing, converting, styling, theming, or reviewing any EPINO AI screen, component, modal, or Approval Gate flow.

> **Mandatory Rule:** Always read [`references/epino-ui-spec.md`](references/epino-ui-spec.md) and inspect `UI/epino_ai_neon_ai_dashboard.html` before modifying or creating UI components. Consult [`references/advanced-ui-patterns.md`](references/advanced-ui-patterns.md) for deep design-system, typography, motion, and audit rules.

---

## 1. Ground Truth: EPINO AI's Existing UI Design

EPINO AI already has a complete, user-approved visual identity and Stitch HTML/Tailwind prototype:
- **Primary HTML/CSS Prototype:** `UI/epino_ai_neon_ai_dashboard.html`
- **Primary Visual Counterpart:** `UI/Futuristic Neon AI Dashboard.png`
- **Brand Logo (preserve unchanged):** `UI/LOGO.jpeg`
- **Additional Visual References:** `UI/EPINO AI Neon Dashboard.png`, `UI/Futuristic EPINO AI Dashboard.png`, `UI/48159055-d1f0-4150-8271-20b1b7b6b1d0.png`, `UI/Edenic AI Workspace Dashboard.png`

### Non-Negotiable Preservation Constraints
1. **Do not redesign the dashboard.** Convert `UI/epino_ai_neon_ai_dashboard.html` into React + TypeScript + Tailwind CSS while preserving the sidebar structure, 12 navigation items (`Home` through `Settings`), top header bar, hero banner, 6 quick feature cards, task/schedule split, right status/actions/activity column, and fixed bottom `.neon-prompt-ring` AI prompt bar.
2. **Preserve `UI/LOGO.jpeg` unchanged** and keep a backup of original `UI/` files before editing.
3. **Never add unrequested sections or dummy states.** Every interactive control must wire to real FastAPI / Tauri backend state (loading, empty, success, and actionable error states).
4. **Theme invariance (`Dark`, `Light`, `System`):** Switching themes must change **only** color/surface/shadow tokens — never layout geometry, spacing, sizing, or component hierarchy.

---

## 2. Advanced UI Design Architecture

### A. 3-Tier Semantic Token System
Map the existing `dark-*` and `light-*` tokens from `UI/epino_ai_neon_ai_dashboard.html` into clean CSS custom properties + Tailwind tokens so `Dark`, `Light`, and `System` (`prefers-color-scheme`) stay consistent across all 12 modules:
- **Primitive tokens:** Raw hex colors, radii (`5px`, `6px`, `8px`, `10px`, `14px`, `16px`, `9999px`), spacing (`4px` base unit), and type sizes (`Inter`).
- **Semantic tokens:** `--surface-app`, `--surface-sidebar`, `--surface-card`, `--surface-card-hover`, `--surface-elevated`, `--border-subtle`, `--border-strong`, `--text-primary`, `--text-secondary`, `--text-muted`, `--accent-primary`, `--accent-coral`, `--accent-amber`, `--accent-teal`, `--accent-blue`.
- **Component tokens:** Neon-glass shells (`.neon-frame`, `.neon-sidebar`, `.neon-panel`, `.neon-prompt-ring`), task status badges (`Pending`, `Running`, `Completed`, `Failed`, `Cancelled`), and Light-mode contrast-safe soft surfaces (`*-soft` tokens already defined in `epino_ai_neon_ai_dashboard.html`).

### B. Typography, Data Density & Copy Discipline
- **Font pairing & rhythm:** Use `Inter` with strict tabular alignment (`tabular-nums`) on all timestamps, storage meters (`42.6 GB / 100 GB`), task counters, and progress percentages.
- **Line lengths & truncation:** Cap prose under ~80 characters; use `min-w-0` + `truncate` on dense list items (tasks, recent activity, authorized file rows) so desktop panels never overflow horizontally.
- **Intentional copy:** Use plain, active-voice labels matching user goals (`Summarize PDF`, `Revoke Access`, `Approve & Send`), and treat empty/error states as clear recovery guidance (e.g., missing `UNICON 2.0` model files or unconfigured OAuth credentials — never fake success).

### C. Advanced Desktop Shell & Component Composition
- **Viewport-locked scroll discipline:** Maintain the `h-screen overflow-hidden` outer desktop shell with `min-h-0` inner scroll containers (`.neon-scroll`) so the left sidebar and bottom AI prompt bar stay anchored while module views scroll smoothly.
- **Compound component architecture:** Build reusable primitives (`ShellPanel`, `StatusPill`, `ModuleHeader`, `ActionButton`, `ApprovalGateDialog`, `EmptyState`, `ErrorBanner`) with explicit variants rather than boolean-prop explosion or copy-pasted card markup.
- **Visual hierarchy over generic SaaS cards:** Use EPINO AI's layered elevation (outer canvas -> `.neon-panel` glass container -> `#0B1330` / semantic inner card -> subtle 1px accent border + restrained glow) deliberately to signal active, pending, or high-priority states — not flat identical grey boxes.

### D. Purposeful Micro-Interactions & Approval Gate UX
- **Timing & easing:** Follow the prototype's tokens (`state-change: 100ms ease-out` for hovers/tabs/toggles; `surface-enter: 180ms cubic-bezier(0.2, 0, 0, 1)` for panels, drawers, and dialogs).
- **Approval Gate clarity (Step 6):** For outbound communications (`send`) and destructive file actions (`delete`, `overwrite`, `move`, bulk modify), design high-clarity confirmation surfaces showing exact target/recipient, platform or folder path, editable draft/preview, and explicit **Confirm** vs **Cancel** actions.
- **Respect reduced motion:** Wrap non-essential transitions/glow pulses in `motion-safe:` / `@media (prefers-reduced-motion: reduce)`.

### E. Accessibility & Desktop Usability Floor
- **Contrast:** Verify >= 4.5:1 for normal text and >= 3:1 for UI borders/icons in **both** Dark and Light palettes (pay special attention to muted labels and soft accent badges on `#FFFFFF` / `#F4F3F8` in Light mode).
- **Keyboard & semantics:** Preserve `<aside>`, `<header>`, `<nav aria-label="Primary Navigation">`, `<main>`, `<section aria-label="...">`, `aria-current="page"`, visible `focus-visible` rings, and keyboard shortcuts (e.g., `Ctrl+K` global search as depicted in `UI/` mockups).

---

## 3. UI Design Review Checklist

Before finalizing any UI design or component update:
1. Does it match `UI/epino_ai_neon_ai_dashboard.html` and preserve `UI/LOGO.jpeg`?
2. Are all 12 modules represented without extra unrequested sections?
3. Do Dark, Light, and System themes render with identical layout and passing contrast?
4. Are loading, empty, error, offline, and Approval Gate states explicitly designed with zero dummy data?
5. Are keyboard focus, ARIA labels, `tabular-nums`, and overflow (`min-w-0`) verified?
