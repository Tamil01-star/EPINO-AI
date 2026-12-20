# EPINO AI — Existing UI Design Reference Specification

## 1. Source UI Files in `UI/`

| File | Role | Notes |
| :--- | :--- | :--- |
| `UI/epino_ai_neon_ai_dashboard.html` | **Primary HTML/Tailwind Reference** | 927-line Google Stitch prototype defining layout, Tailwind tokens, typography, neon-glass CSS, 12 sidebar items, and dashboard composition |
| `UI/Futuristic Neon AI Dashboard.png` | **Primary Visual Reference** | Visual counterpart to `epino_ai_neon_ai_dashboard.html` |
| `UI/LOGO.jpeg` | **Brand Logo (Preserve Unchanged)** | Holographic orb unicorn emblem; must never be replaced or altered |
| `UI/EPINO AI Neon Dashboard.png` | Secondary visual exploration | Alternative Overview layout (`Today's Plan`, `Workspace Status`, `Timeline`) |
| `UI/Futuristic EPINO AI Dashboard.png` / `UI/48159055-d1f0-4150-8271-20b1b7b6b1d0.png` | Secondary visual exploration | `Today's Productivity`, 5 top cards, `Recent Activity`, `Upcoming Schedule`, `Tasks & Plans`, `Edge-First Hybrid AI` card |
| `UI/Edenic AI Workspace Dashboard.png` | Earlier concept mockup | Earlier exploration prior to final EPINO AI naming |

---

## 2. Shell Layout & Dimensions (`UI/epino_ai_neon_ai_dashboard.html`)

- **Root Desktop Shell:** Full-viewport (`h-screen overflow-hidden`) flex column with `p-1.5` outer padding, `gap-2` panel spacing, fixed left sidebar + scrollable main workspace + fixed bottom Neon AI Prompt Bar.
- **Left Sidebar (`aside`):** `w-[210px] lg:w-[224px]`, rounded `16px` (`neon-sidebar`), containing:
  1. Brand logo orb (`64px` / `68px` circular with `.orb-blend`), title `EPINO AI`, tagline `One Intelligence. Every Digital Task.`
  2. **Exact 12 Navigation Modules:**
     1. `Home` (Overview) — `#home`
     2. `AI Assistant` — `#ai-assistant`
     3. `My Files` — `#my-files`
     4. `Documents` — `#documents`
     5. `Media Studio` — `#media-studio`
     6. `Communication` — `#communication`
     7. `AI Workflows` — `#ai-workflows`
     8. `Knowledge Base` — `#knowledge-base`
     9. `Task History` — `#task-history`
     10. `Model Manager` — `#model-manager`
     11. `Cloud Storage` — `#cloud-storage`
     12. `Settings` — `#settings`
  3. Bottom `Upgrade to Pro` (`Go Pro`) card.
- **Top Header Bar (`header`):** `h-[44px]` (`topbar-h: 52px` token), breadcrumb (`EPINO AI > Dashboard`), Global Search Bar (`max-w-[440px]`, `h-[30px]`), Theme switches (`light_mode` / `dark_mode`), Notifications badge, and User Profile.
- **Center + Right Grid (`grid-cols-1 xl:grid-cols-[1fr_344px]`):**
  - **Center Column:**
    - **Hero Welcome Banner (`h-[176px]`):** Greeting, `Welcome to EPINO AI`, subtitle `Your local-first AI workspace`, status pill (`Private • Secure • Fast • Smart`), holographic orb (`138px`), and quote `"Smarter Tools. Bigger Possibilities."`.
    - **6 Quick Feature Cards (`grid-cols-2 sm:grid-cols-3 lg:grid-cols-6`):** `Local AI`, `Files & Folders`, `Media Studio`, `Communication`, `Workflows`, `Knowledge Base`.
    - **Middle 2-Column Split (`lg:grid-cols-[1.34fr_1fr]`):** `Today's Tasks` (with `Today` / `Upcoming` / `Completed` filter tabs + task rows) and `Upcoming Schedule`.
  - **Right Column (`344px` on `xl`):**
    - `System Status` (`Online` badge, `Local AI`, `Cloud Services`, `Storage`, `Internet`).
    - `Quick Actions` (6 pill/card action buttons: `Summarize PDF`, `Search Files`, `Transcribe Audio`, `Draft Email`, `Generate Image`, `Open WhatsApp`).
    - `Recent Activity` (activity feed rows with timestamps).
- **Fixed Bottom Prompt Bar:** `.neon-prompt-ring` (`rounded-full`) containing `#neon-prompt-form` (`h-[44px]`), `#neon-prompt-input`, attach file button, voice mic button, and `Send` CTA (`h-[34px]`).

---

## 3. Color Tokens, Typography & Motion

### Theme Tokens (`EPINO_AI_Architecture_and_Features.pdf` Section 8 & HTML Tailwind Config)
- **Supported Modes:** `Dark` (`dark` class), `Light`, `System` (`prefers-color-scheme`). Switching themes **must never** change layout, dimensions, or component hierarchy.
- **Dark Palette:**
  - `dark-outer-canvas`: `#40366F` (gradient `#51477E` -> `#29244B`)
  - `dark-surface-app`: `#090B12` | `dark-surface`: `#0D111B` | `dark-surface-sidebar`: `#11111B` | `dark-surface-secondary`: `#151522`
  - `dark-surface-card`: `#1B1B2A` (`hover`: `#222235`, `elevated`: `#242437`)
  - `dark-border-subtle`: `#292A3A` | `dark-border-strong`: `#38394B`
  - `dark-text-primary`: `#F4F3F8` | `dark-text-secondary`: `#A6A6B7` | `dark-text-muted`: `#77788B`
  - Accents: `dark-primary` `#8D7CE8`, `dark-accent-coral` `#F36B91`, `dark-accent-amber` `#E9B454`, `dark-accent-teal` `#45C7A6`, `dark-accent-blue` `#6E8FE8`
- **Light Palette:**
  - `light-outer-canvas`: `#E8E3F5` (gradient `#DCD4F0` -> `#F0EDF7`)
  - `light-surface-app`: `#F4F3F8` | `light-surface`: `#F8F8FC` | `light-surface-sidebar`: `#EEEAF6` | `light-surface-secondary`: `#F0EFF6`
  - `light-surface-card`: `#FFFFFF` (`hover`: `#F6F3FB`)
  - `light-border-subtle`: `#E2DFEA` | `light-border-strong`: `#D2CDDF`
  - `light-text-primary`: `#20202B` | `light-text-secondary`: `#626174` | `light-text-muted`: `#858397`
  - Accents: `light-primary` `#7563CF`, `light-accent-coral` `#D94F7A`, `light-accent-amber` `#B77A20`, `light-accent-teal` `#168B73`, `light-accent-blue` `#4D6FC6`

### Typography, Radii & Motion Tokens
- **Font Families:** `"Inter", sans-serif` + `Material Symbols Outlined` icons
- **Type Scale:** `page-title` (`20px/28px`, 600), `section-title` (`14px/20px`, 600), `card-title` (`12px/16px`, 600), `body-md` (`12px/18px`, 400), `body-sm` (`11px/16px`, 400), `label-lg` (`12px/16px`, 500), `label-md` (`11px/14px`, 500), `micro` (`9px/12px`, 500)
- **Radii:** `btn-sm` `5px`, `btn` `6px`, `card` `8px`, `panel` `10px`, `badge` `5px`, `full` `9999px` (plus `14px`/`16px` shell panels in HTML)
- **Motion:** `state-change`: `100ms ease-out`; `surface-enter`: `180ms cubic-bezier(0.2, 0, 0, 1)`

---

## 4. Non-Negotiable UI Rules (`Detailed features/Prompt_flow.md`)

1. Preserve `UI/LOGO.jpeg` and the existing visual identity/layout — do not invent a different dashboard design.
2. Back up existing files in `UI/` before modifying anything.
3. Convert `UI/epino_ai_neon_ai_dashboard.html` into React + TypeScript + Tailwind CSS components connected to real backend endpoints (never dummy data or hardcoded success states).
4. Keep exactly the 12 sidebar modules; do not add unrequested dashboard sections or unrelated settings.
5. Maintain strict visual parity across `Dark`, `Light`, and `System` themes (color tokens only; zero layout shifts).
