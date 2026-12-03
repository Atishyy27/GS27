// Supabase project URL and publishable key, shared by the browser client, the server client and proxy.ts.
// The GS27 project made through the Vercel Marketplace (4 Dec 2026) sets NEXT_PUBLIC_GS27_*; the older
// NEXT_PUBLIC_SUPABASE_* names stay as a fallback for hand-written .env.local files.
// Each name is written out in full so Next.js can inline it into the browser bundle at build time.
export const SUPABASE_URL = process.env.NEXT_PUBLIC_GS27_SUPABASE_URL || process.env.NEXT_PUBLIC_SUPABASE_URL || "";
export const SUPABASE_KEY =
  process.env.NEXT_PUBLIC_GS27_SUPABASE_PUBLISHABLE_KEY || process.env.NEXT_PUBLIC_SUPABASE_KEY || "";
