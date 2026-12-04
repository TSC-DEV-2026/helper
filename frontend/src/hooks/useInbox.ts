import { useCallback, useEffect, useState } from "react"

import * as conversationService from "@/services/conversation.service"
import { toastError } from "@/store/toast.store"
import type { Conversation, ConversationStatusFilter } from "@/types/api"
import { apiErrorMessage } from "@/utils/api-error"

const LIMIT = 15

type SearchFilters = {
  companyLabel: string
  q: string
}

export function useInbox() {
  const [status, setStatus] = useState<ConversationStatusFilter>("open")
  const [page, setPage] = useState(1)
  const [companyLabel, setCompanyLabel] = useState("")
  const [q, setQ] = useState("")
  const [items, setItems] = useState<Conversation[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const result = await conversationService.list({
        page,
        limit: LIMIT,
        status,
        company_label: companyLabel || undefined,
        q: q || undefined,
      })
      setItems(result.items)
      setTotal(result.total)
    } catch (error) {
      toastError(apiErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }, [page, status, companyLabel, q])

  useEffect(() => {
    void load()
  }, [load])

  function changeStatus(next: ConversationStatusFilter) {
    setPage(1)
    setStatus(next)
  }

  function search(filters: SearchFilters) {
    setPage(1)
    setCompanyLabel(filters.companyLabel.trim())
    setQ(filters.q.trim())
  }

  return {
    status,
    page,
    limit: LIMIT,
    items,
    total,
    loading,
    setPage,
    changeStatus,
    search,
    reload: load,
  }
}
