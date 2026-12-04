import { api, ensureCsrf } from "@/services/api"
import type { ApiResponse, SessionUser } from "@/types/api"

export async function login(cpf: string, password: string): Promise<SessionUser> {
  await ensureCsrf()
  const response = await api.post<ApiResponse<SessionUser>>("/auth/login", { cpf, password })
  return response.data.data as SessionUser
}

export async function me(): Promise<SessionUser> {
  const response = await api.get<ApiResponse<SessionUser>>("/auth/me", { silent: true })
  return response.data.data as SessionUser
}

export async function logout(): Promise<void> {
  await api.post("/auth/logout", {}, { skipAuthRefresh: true, silent: true })
}

export async function logoutAll(): Promise<void> {
  await api.post("/auth/logout-all", {}, { skipAuthRefresh: true })
}
