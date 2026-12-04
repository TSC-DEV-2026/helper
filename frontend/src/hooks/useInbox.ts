import { useCallback, useEffect, useState } from "react"

import * as conversationService from "@/services/conversation.service"
import { toastError, toastSuccess } from "@/store/toast.store"
import type { Conversation, ConversationStatusFilter } from "@/types/api"
import { apiErrorMessage } from "@/utils/api-error"

const LIMIT = 15

export function useInbox() {
  const [status, setStatus] = useState<ConversationStatusFilter>("open")
  const [page, setPage] = useState(1)
  const [items, setItems] = useState<Conversation[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const result = await conversationService.list({ page, limit: LIMIT, status })
      setItems(result.items)
      setTotal(result.total)
    } catch (error) {
      toastError(apiErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }, [page, status])

  useEffect(() => {
    void load()
  }, [load])

  function changeStatus(next: ConversationStatusFilter) {
    setPage(1)
    setStatus(next)
  }

  async function createConversation(companyLabel: string, firstMessage: string): Promise<number | null> {
    try {
      const created = await conversationService.create({
        company_label: companyLabel.trim() || undefined,
        first_message: firstMessage.trim() || undefined,
      })
      toastSuccess("Atendimento aberto.")
      return created.id
    } catch {
      return null
    }
  }

  return { status, page, limit: LIMIT, items, total, loading, setPage, changeStatus, reload: load, createConversation }
}
