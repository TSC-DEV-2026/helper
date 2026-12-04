import { create } from "zustand"

import type { SessionUser } from "@/types/api"

type AuthState = {
  user: SessionUser | null
  isAuthenticated: boolean
  ready: boolean
  setSession: (user: SessionUser) => void
  clear: () => void
  setReady: (ready: boolean) => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  ready: false,
  setSession: (user) => set({ user, isAuthenticated: true }),
  clear: () => set({ user: null, isAuthenticated: false }),
  setReady: (ready) => set({ ready }),
}))
