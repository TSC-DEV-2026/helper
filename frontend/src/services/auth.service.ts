import { api, ensureCsrf } from "@/services/api"
import type { ApiResponse, SessionUser } from "@/types/api"
import { apiErrorMessage } from "@/utils/api-error"

async function request<T>(work: () => Promise<{ data: ApiResponse<T> }>): Promise<T> {
  try {
    const response = await work()
    return response.data.data as T
  } catch (error) {
    throw new Error(apiErrorMessage(error))
  }
}

export async function login(cpf: string, password: string): Promise<SessionUser> {
  await ensureCsrf()
  return request(() => api.post<ApiResponse<SessionUser>>("/auth/login", { cpf, password }))
}

export async function me(): Promise<SessionUser> {
  return request(() => api.get<ApiResponse<SessionUser>>("/auth/me", { silent: true }))
}

export async function logout(): Promise<void> {
  await ensureCsrf()
  await api.post("/auth/logout", {}, { skipAuthRefresh: true, silent: true })
}

export async function logoutAll(): Promise<void> {
  await ensureCsrf()
  await request(() => api.post<ApiResponse<null>>("/auth/logout-all", {}, { skipAuthRefresh: true }))
}

export async function forgotPassword(email: string): Promise<{ message: string }> {
  await ensureCsrf()
  return request(() => api.post<ApiResponse<{ message: string }>>("/auth/forgot-password", { email }))
}

export async function resetPassword(token: string, newPassword: string): Promise<null> {
  await ensureCsrf()
  return request(() =>
    api.post<ApiResponse<null>>("/auth/reset-password", {
      token,
      new_password: newPassword,
    }),
  )
}

export async function changePassword(currentPassword: string, newPassword: string): Promise<null> {
  await ensureCsrf()
  return request(() =>
    api.post<ApiResponse<null>>("/auth/change-password", {
      current_password: currentPassword,
      new_password: newPassword,
    }),
  )
}
