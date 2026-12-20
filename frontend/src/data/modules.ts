import type { ModuleId, ModuleNavItem } from '../types/epino';

/** Exact 12 sidebar modules defined in EPINO_AI_Architecture_and_Features.pdf & UI/epino_ai_neon_ai_dashboard.html */
export const NAV_MODULES: readonly ModuleNavItem[] = [
  {
    id: 'home',
    label: 'Home',
    icon: 'home',
    description: 'Dashboard overview, tasks, schedule, and live system status',
  },
  {
    id: 'ai-assistant',
    label: 'AI Assistant',
    icon: 'auto_awesome',
    description: 'Natural-language chat, planning, and tool execution with UMICON 2.0',
  },
  {
    id: 'my-files',
    label: 'My Files',
    icon: 'folder',
    description: 'Authorized local folders, file browsing, search, and access control',
  },
  {
    id: 'documents',
    label: 'Documents',
    icon: 'description',
    description: 'Parse, summarize, compare, and Q&A over PDF, DOCX, TXT, CSV, and XLSX',
  },
  {
    id: 'media-studio',
    label: 'Media Studio',
    icon: 'smart_display',
    description: 'Local image/OCR, audio Whisper STT/TTS, and FFmpeg video processing',
  },
  {
    id: 'communication',
    label: 'Communication',
    icon: 'sms',
    description: 'WhatsApp Business Cloud, Telegram Bot, Gmail, and Outlook workflows',
  },
  {
    id: 'ai-workflows',
    label: 'AI Workflows',
    icon: 'account_tree',
    description: 'Multi-step automations with permission check and Approval Gate',
  },
  {
    id: 'knowledge-base',
    label: 'Knowledge Base',
    icon: 'menu_book',
    description: 'Local embeddings, ChromaDB/FAISS semantic search, and index management',
  },
  {
    id: 'task-history',
    label: 'Task History',
    icon: 'history',
    description: 'Audit log of commands, tools used, outcomes, and errors',
  },
  {
    id: 'model-manager',
    label: 'Model Manager',
    icon: 'deployed_code',
    description: 'Inspect, load, and monitor local UMICON 2.0 availability and resources',
  },
  {
    id: 'cloud-storage',
    label: 'Cloud Storage',
    icon: 'cloud',
    description: 'Optional encrypted sync and backup (Cloudflare R2 / Neon PostgreSQL)',
  },
  {
    id: 'settings',
    label: 'Settings',
    icon: 'settings',
    description: 'Theme, local storage, folder permissions, indexing, and privacy controls',
  },
] as const;

export interface QuickFeatureCard {
  id: string;
  targetModule: ModuleId;
  title: string;
  subtitle: string;
  icon: string;
  gradientClass: string;
  iconBgClass: string;
  subtitleClass: string;
}

export const QUICK_FEATURE_CARDS: readonly QuickFeatureCard[] = [
  {
    id: 'local-ai',
    targetModule: 'ai-assistant',
    title: 'Local AI',
    subtitle: 'Chat & Create',
    icon: 'psychology',
    gradientClass:
      'from-[#9333EA]/80 via-[#581C87]/85 to-[#1E093B]/95 border-[#D946EF]/75 shadow-[inset_0_0_16px_rgba(217,70,239,0.38),0_0_24px_rgba(192,132,252,0.45)]',
    iconBgClass: 'border-[#E879F9]/70 shadow-[0_0_14px_rgba(232,121,249,0.55)]',
    subtitleClass: 'text-[#F5D0FE]',
  },
  {
    id: 'files-folders',
    targetModule: 'my-files',
    title: 'Files & Folders',
    subtitle: 'Manage Your Data',
    icon: 'folder_open',
    gradientClass:
      'from-[#2563EB]/85 via-[#1E3A8A]/85 to-[#0B173E]/95 border-[#60A5FA]/75 shadow-[inset_0_0_16px_rgba(59,130,246,0.38),0_0_24px_rgba(59,130,246,0.45)]',
    iconBgClass: 'border-[#93C5FD]/70 shadow-[0_0_14px_rgba(96,165,250,0.55)]',
    subtitleClass: 'text-[#DBEAFE]',
  },
  {
    id: 'media-studio',
    targetModule: 'media-studio',
    title: 'Media Studio',
    subtitle: 'Edit & Create',
    icon: 'play_circle',
    gradientClass:
      'from-[#F59E0B]/85 via-[#B45309]/85 to-[#3B1704]/95 border-[#FBBF24]/80 shadow-[inset_0_0_16px_rgba(245,158,11,0.38),0_0_24px_rgba(245,158,11,0.45)]',
    iconBgClass: 'border-[#FDE68A]/70 shadow-[0_0_14px_rgba(251,191,36,0.55)]',
    subtitleClass: 'text-[#FEF3C7]',
  },
  {
    id: 'communication',
    targetModule: 'communication',
    title: 'Communication',
    subtitle: 'Messages & Email',
    icon: 'chat',
    gradientClass:
      'from-[#10B981]/85 via-[#047857]/85 to-[#03261C]/95 border-[#34D399]/75 shadow-[inset_0_0_16px_rgba(16,185,129,0.38),0_0_24px_rgba(16,185,129,0.45)]',
    iconBgClass: 'border-[#6EE7B7]/70 shadow-[0_0_14px_rgba(52,211,153,0.55)]',
    subtitleClass: 'text-[#D1FAE5]',
  },
  {
    id: 'workflows',
    targetModule: 'ai-workflows',
    title: 'Workflows',
    subtitle: 'Automate Tasks',
    icon: 'hub',
    gradientClass:
      'from-[#06B6D4]/85 via-[#0E7490]/85 to-[#062B38]/95 border-[#22D3EE]/75 shadow-[inset_0_0_16px_rgba(6,182,212,0.38),0_0_24px_rgba(6,182,212,0.45)]',
    iconBgClass: 'border-[#67E8F9]/70 shadow-[0_0_14px_rgba(34,211,238,0.55)]',
    subtitleClass: 'text-[#CFFAFE]',
  },
  {
    id: 'knowledge-base',
    targetModule: 'knowledge-base',
    title: 'Knowledge Base',
    subtitle: 'Learn & Search',
    icon: 'auto_stories',
    gradientClass:
      'from-[#7C3AED]/85 via-[#4C1D95]/85 to-[#1E0845]/95 border-[#A78BFA]/75 shadow-[inset_0_0_16px_rgba(139,92,246,0.38),0_0_24px_rgba(139,92,246,0.45)]',
    iconBgClass: 'border-[#C4B5FD]/70 shadow-[0_0_14px_rgba(167,139,250,0.55)]',
    subtitleClass: 'text-[#EDE9FE]',
  },
] as const;

export interface QuickActionItem {
  id: string;
  label: string;
  icon: string;
  promptTemplate: string;
  targetModule: ModuleId;
  buttonClass: string;
  iconClass: string;
}

export const QUICK_ACTIONS: readonly QuickActionItem[] = [
  {
    id: 'summarize-pdf',
    label: 'Summarize PDF',
    icon: 'picture_as_pdf',
    promptTemplate: 'Summarize the PDF files in my authorized project folder',
    targetModule: 'documents',
    buttonClass:
      'from-[#BE123C]/80 to-[#4C0519]/90 border-[#FB7185]/70 shadow-[inset_0_0_12px_rgba(244,63,94,0.28),0_0_16px_rgba(244,63,94,0.35)]',
    iconClass: 'text-[#FDA4AF]',
  },
  {
    id: 'search-files',
    label: 'Search Files',
    icon: 'search',
    promptTemplate: 'Search my authorized folders for ',
    targetModule: 'my-files',
    buttonClass:
      'from-[#1D4ED8]/80 to-[#0F172A]/90 border-[#60A5FA]/70 shadow-[inset_0_0_12px_rgba(59,130,246,0.28),0_0_16px_rgba(59,130,246,0.35)]',
    iconClass: 'text-[#93C5FD]',
  },
  {
    id: 'transcribe-audio',
    label: 'Transcribe Audio',
    icon: 'mic',
    promptTemplate: 'Transcribe audio file in my authorized folder',
    targetModule: 'media-studio',
    buttonClass:
      'from-[#6D28D9]/80 to-[#2E1065]/90 border-[#A78BFA]/70 shadow-[inset_0_0_12px_rgba(139,92,246,0.28),0_0_16px_rgba(139,92,246,0.35)]',
    iconClass: 'text-[#DDD6FE]',
  },
  {
    id: 'draft-email',
    label: 'Draft Email',
    icon: 'mail',
    promptTemplate: 'Draft an email to ',
    targetModule: 'communication',
    buttonClass:
      'from-[#D97706]/80 to-[#451A03]/90 border-[#FBBF24]/70 shadow-[inset_0_0_12px_rgba(245,158,11,0.28),0_0_16px_rgba(245,158,11,0.35)]',
    iconClass: 'text-[#FDE68A]',
  },
  {
    id: 'compress-image',
    label: 'Process Image',
    icon: 'image',
    promptTemplate: 'Compress or resize images in my authorized folder',
    targetModule: 'media-studio',
    buttonClass:
      'from-[#059669]/80 to-[#022C22]/90 border-[#34D399]/70 shadow-[inset_0_0_12px_rgba(16,185,129,0.28),0_0_16px_rgba(16,185,129,0.35)]',
    iconClass: 'text-[#A7F3D0]',
  },
  {
    id: 'open-comms',
    label: 'Communication',
    icon: 'chat',
    promptTemplate: 'Check unread messages and prepare a draft reply',
    targetModule: 'communication',
    buttonClass:
      'from-[#0D9488]/80 to-[#042F2E]/90 border-[#2DD4BF]/70 shadow-[inset_0_0_12px_rgba(20,184,166,0.28),0_0_16px_rgba(20,184,166,0.35)]',
    iconClass: 'text-[#99F6E4]',
  },
] as const;
