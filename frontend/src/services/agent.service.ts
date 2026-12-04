import { api } from "@/services/api"
import type { Agent, AgentCreate, AgentUpdate, ApiResponse, Paginated } from "@/types/api"

export async function list(page: number, limit: number): Promise<Paginated<Agent>> {
  const response = await api.get<ApiResponse<Paginated<Agent>>>("/agents", { params: { page, limit } })
  return response.data.data as Paginated<Agent>
}

export async function getById(id: number): Promise<Agent> {
  const response = await api.get<ApiResponse<Agent>>(`/agents/${id}`)
  return response.data.data as Agent
}

export async function create(payload: AgentCreate): Promise<Agent> {
  const response = await api.post<ApiResponse<Agent>>("/agents", payload)
  return response.data.data as Agent
}

export async function update(id: number, payload: AgentUpdate): Promise<Agent> {
  const response = await api.put<ApiResponse<Agent>>(`/agents/${id}`, payload)
  return response.data.data as Agent
}

export async function remove(id: number): Promise<null> {
  await api.delete(`/agents/${id}`)
  return null
}
