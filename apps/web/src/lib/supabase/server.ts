import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

import { SUPABASE_KEY, SUPABASE_URL } from "./env";

export { SUPABASE_KEY, SUPABASE_URL };
export const hasSupabase = Boolean(SUPABASE_URL && SUPABASE_KEY);

// Server Components, Server Functions and Route Handlers. Cookie writes fail silently inside
// Server Components; proxy.ts refreshes the session so that is fine.
export async function createClient() {
  const store = await cookies();
  return createServerClient(SUPABASE_URL, SUPABASE_KEY, {
    cookies: {
      getAll: () => store.getAll(),
      setAll: (list) => {
        try {
          list.forEach(({ name, value, options }) => store.set(name, value, options));
        } catch {}
      },
    },
  });
}
