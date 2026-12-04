import { useEffect } from "react"
import { useNavigate } from "react-router-dom"

import { ROUTES } from "@/routes"
import { login, logout, me } from "@/services/auth.service"
import { useAuthStore } from "@/store/auth.store"
import { toastError } from "@/store/toast.store"
import { apiErrorMessage } from "@/utils/api-error"

/** Hidrata a sessão com GET /auth/me (cookies vão sozinhos). Chamar uma vez na raiz. */
export function useSessionBoot() {
  useEffect(() => {
    let active = true
    const { setSession, clear, setReady } = useAuthStore.getState()
    me()
      .then((user) => {
        if (active) setSession(user)
      })
      .catch(() => {
        if (active) clear()
      })
      .finally(() => {
        if (active) setReady(true)
      })
    return () => {
      active = false
    }
  }, [])
}

export function useLogin() {
  const navigate = useNavigate()
  return async (cpf: string, password: string): Promise<boolean> => {
    try {
      const user = await login(cpf, password)
      useAuthStore.getState().setSession(user)
      navigate(ROUTES.inbox, { replace: true })
      return true
    } catch (error) {
      toastError(apiErrorMessage(error))
      return false
    }
  }
}

export function useLogout() {
  const navigate = useNavigate()
  return async () => {
    try {
      await logout()
    } finally {
      useAuthStore.getState().clear()
      navigate(ROUTES.login, { replace: true })
    }
  }
}
