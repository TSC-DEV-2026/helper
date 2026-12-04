import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios"

import { useAuthStore } from "@/store/auth.store"
import { useLoaderStore } from "@/store/loader.store"
import { toastError, toastWarning } from "@/store/toast.store"
import { apiErrorMessage } from "@/utils/api-error"

const PUBLIC_PATHS = ["/login", "/forgot-password", "/reset-password"]

type RequestConfig = InternalAxiosRequestConfig & {
  skipAuthRefresh?: boolean
  silent?: boolean
  _retried?: boolean
  _releaseCsrf?: () => void
}

function csrfCookieName(): string {
  return window.location.protocol === "https:" ? "__Host-q9c" : "q9c"
}

function readCookie(name: string): string | null {
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`))
  return match ? decodeURIComponent(match[1]) : null
}

let latestCsrf: string | null = null
let csrfGate: Promise<void> = Promise.resolve()

function rememberCsrf(value: string | null | undefined) {
  if (typeof value === "string" && value) {
    latestCsrf = value
  }
}

function currentCsrf(): string | null {
  return latestCsrf || readCookie(csrfCookieName())
}

function isMutation(method: string): boolean {
  return method === "post" || method === "put" || method === "delete"
}

function isPublicPath(path: string): boolean {
  return PUBLIC_PATHS.some((item) => path === item || path.startsWith(`${item}/`))
}

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api/v1",
  withCredentials: true,
})

api.interceptors.request.use(async (config: RequestConfig) => {
  config.headers.set("X-Client", "web")
  if (!config.silent) {
    useLoaderStore.getState().start()
  }
  const method = (config.method || "get").toLowerCase()
  if (isMutation(method)) {
    // Mutations em fila curta para não reutilizar um CSRF já rotacionado.
    const previous = csrfGate
    let release: () => void = () => {}
    csrfGate = new Promise<void>((resolve) => {
      release = () => resolve()
    })
    config._releaseCsrf = release
    await previous
    const csrf = currentCsrf()
    if (csrf) {
      config.headers.set("X-CSRF-Token", csrf)
    }
  }
  return config
})

let refreshPromise: Promise<void> | null = null

function reportActionError(error: AxiosError) {
  const config = error.config as RequestConfig | undefined
  if (!config || config.silent) return
  const method = (config.method || "get").toLowerCase()
  const url = config.url || ""
  if (url.includes("/auth/refresh") || !isMutation(method)) return
  if (error.response?.status === 401 && !url.includes("/auth/login")) {
    toastWarning("Sua sessão expirou. Entre novamente.")
    return
  }
  toastError(apiErrorMessage(error))
}

api.interceptors.response.use(
  (response) => {
    const config = response.config as RequestConfig
    if (!config.silent) {
      useLoaderStore.getState().stop()
    }
    rememberCsrf(response.headers["x-csrf-token-new"])
    config._releaseCsrf?.()
    return response
  },
  async (error: AxiosError) => {
    const config = error.config as RequestConfig | undefined
    if (config && !config.silent) {
      useLoaderStore.getState().stop()
    }
    config?._releaseCsrf?.()
    const url = config?.url || ""
    const skip =
      !config ||
      config.skipAuthRefresh ||
      config._retried ||
      url.includes("/auth/login") ||
      url.includes("/auth/refresh") ||
      url.includes("/auth/forgot-password") ||
      url.includes("/auth/reset-password")
    if (error.response?.status === 401 && !skip) {
      config._retried = true
      try {
        if (!refreshPromise) {
          refreshPromise = api
            .post("/auth/refresh", {}, { skipAuthRefresh: true, silent: true })
            .then((response) => {
              rememberCsrf(response.headers["x-csrf-token-new"])
            })
            .finally(() => {
              refreshPromise = null
            })
        }
        await refreshPromise
        return api.request(config)
      } catch {
        useAuthStore.getState().clear()
        if (!isPublicPath(window.location.pathname)) {
          window.location.assign("/login")
        }
      }
    }
    reportActionError(error)
    return Promise.reject(error)
  },
)

/** O primeiro GET grava o cookie de CSRF, mesmo sem sessão. Necessário antes do login. */
export async function ensureCsrf(): Promise<void> {
  if (currentCsrf()) {
    return
  }
  try {
    const response = await api.get("/auth/me", { skipAuthRefresh: true, silent: true })
    rememberCsrf(response.headers["x-csrf-token-new"])
  } catch (error) {
    if (axios.isAxiosError(error)) {
      rememberCsrf(error.response?.headers["x-csrf-token-new"])
    }
  }
}
