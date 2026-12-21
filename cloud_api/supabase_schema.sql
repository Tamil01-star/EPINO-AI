-- Run this once in your Supabase Project -> SQL Editor to enable Login + History Storage.

CREATE TABLE IF NOT EXISTS public.epino_task_history (
  id TEXT NOT NULL,
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  user_request TEXT NOT NULL,
  description TEXT NOT NULL,
  status TEXT NOT NULL,
  tools_used JSONB NOT NULL DEFAULT '[]'::jsonb,
  output_location TEXT,
  error_detail TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY (user_id, id)
);

CREATE TABLE IF NOT EXISTS public.epino_conversations (
  id TEXT NOT NULL,
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  session_id TEXT NOT NULL DEFAULT 'default',
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  PRIMARY KEY (user_id, id)
);

CREATE TABLE IF NOT EXISTS public.epino_user_settings (
  user_id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  theme TEXT NOT NULL DEFAULT 'dark',
  privacy_redact_logs BOOLEAN NOT NULL DEFAULT TRUE,
  cloud_backup_enabled BOOLEAN NOT NULL DEFAULT TRUE,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE public.epino_task_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.epino_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.epino_user_settings ENABLE ROW LEVEL SECURITY;

GRANT USAGE ON SCHEMA public TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.epino_task_history, public.epino_conversations, public.epino_user_settings TO authenticated;

DROP POLICY IF EXISTS "Users manage own tasks" ON public.epino_task_history;
CREATE POLICY "Users manage own tasks"
  ON public.epino_task_history
  FOR ALL
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users manage own conversations" ON public.epino_conversations;
CREATE POLICY "Users manage own conversations"
  ON public.epino_conversations
  FOR ALL
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users manage own settings" ON public.epino_user_settings;
CREATE POLICY "Users manage own settings"
  ON public.epino_user_settings
  FOR ALL
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);
