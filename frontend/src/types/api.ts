export type ApiResponse<T> = {
  data: T | null
  error: { message: string } | null
}

export type Paginated<T> = {
  items: T[]
  total: number
  page: number
  limit: number
}

export type Role = "admin" | "agent"

export type SessionUser = {
  person_id: number
  full_name: string
  email: string
  cpf: string
  role: Role
}

export type ConversationStatus = "open" | "resolved" | "closed"
export type ConversationStatusFilter = ConversationStatus | "all"
export type AuthorRole = "requester" | "agent" | "admin" | "system"

export type Message = {
  id: number
  conversation_id: number
  author_person_id: number
  author_name: string | null
  author_role: AuthorRole
  body: string
  attachment_name: string | null
  attachment_content_type: string | null
  attachment_url: string | null
  created_at: string
}

export type Conversation = {
  id: number
  requester_person_id: number
  requester_name: string | null
  company_label: string | null
  status: ConversationStatus
  assignee_person_id: number | null
  assignee_name: string | null
  last_message_preview: string | null
  created_at: string
  updated_at: string
  last_message_at: string
}

export type ConversationDetail = Conversation & {
  messages: Message[]
}

export type ConversationCreate = {
  requester_person_id?: number
  requester_name?: string
  company_label?: string
  first_message?: string
}

export type ConversationUpdate = {
  status?: ConversationStatus
  assignee_person_id?: number | null
}

export type Agent = {
  id: number
  person_id: number
  full_name: string
  role: Role
  active: boolean
  created_at: string
}

export type AgentCreate = {
  cpf: string
  full_name: string
  email: string
  role: Role
}

export type AgentUpdate = {
  active?: boolean
  role?: Role
}
