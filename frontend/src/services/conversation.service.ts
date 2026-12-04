import { api } from "@/services/api"
import type {
  ApiResponse,
  Conversation,
  ConversationCreate,
  ConversationDetail,
  ConversationStatusFilter,
  ConversationUpdate,
  Message,
  Paginated,
} from "@/types/api"

export type ConversationListParams = {
  page: number
  limit: number
  status: ConversationStatusFilter
  company_label?: string
  q?: string
}

export async function list(params: ConversationListParams, silent = false): Promise<Paginated<Conversation>> {
  const response = await api.get<ApiResponse<Paginated<Conversation>>>("/conversations", { params, silent })
  return response.data.data as Paginated<Conversation>
}

export async function getById(id: number, afterMessageId?: number, silent = false): Promise<ConversationDetail> {
  const response = await api.get<ApiResponse<ConversationDetail>>(`/conversations/${id}`, {
    params: afterMessageId ? { after_message_id: afterMessageId } : undefined,
    silent,
  })
  return response.data.data as ConversationDetail
}

export async function create(payload: ConversationCreate): Promise<ConversationDetail> {
  const response = await api.post<ApiResponse<ConversationDetail>>("/conversations", payload)
  return response.data.data as ConversationDetail
}

export async function update(id: number, payload: ConversationUpdate): Promise<Conversation> {
  const response = await api.put<ApiResponse<Conversation>>(`/conversations/${id}`, payload)
  return response.data.data as Conversation
}

export async function sendMessage(id: number, body: string): Promise<Message> {
  const response = await api.post<ApiResponse<Message>>(`/conversations/${id}/messages`, { body })
  return response.data.data as Message
}

export async function sendAttachment(id: number, file: File, caption = ""): Promise<Message> {
  const form = new FormData()
  form.append("file", file)
  if (caption) form.append("caption", caption)
  const response = await api.post<ApiResponse<Message>>(`/conversations/${id}/attachments`, form)
  return response.data.data as Message
}

export async function remove(id: number): Promise<null> {
  await api.delete(`/conversations/${id}`)
  return null
}
