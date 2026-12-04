import { useCallback, useEffect, useState } from "react"

import * as conversationService from "@/services/conversation.service"
import { toastError, toastSuccess } from "@/store/toast.store"
import type { ConversationDetail, ConversationStatus } from "@/types/api"
import { apiErrorMessage } from "@/utils/api-error"

export function useConversation(id: number) {
  const [conversation, setConversation] = useState<ConversationDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      setConversation(await conversationService.getById(id))
    } catch (error) {
      setConversation(null)
      toastError(apiErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }, [id])

  useEffect(() => {
    void load()
  }, [load])

  async function send(body: string): Promise<boolean> {
    setBusy(true)
    try {
      await conversationService.sendMessage(id, body)
      setConversation(await conversationService.getById(id))
      return true
    } catch {
      return false
    } finally {
      setBusy(false)
    }
  }

  async function setStatus(status: ConversationStatus): Promise<void> {
    setBusy(true)
    try {
      await conversationService.update(id, { status })
      setConversation(await conversationService.getById(id))
      toastSuccess(status === "resolved" ? "Atendimento resolvido." : "Atendimento reaberto.")
    } catch {
      // O interceptor já avisou o erro.
    } finally {
      setBusy(false)
    }
  }

  async function assign(personId: number | null): Promise<void> {
    setBusy(true)
    try {
      await conversationService.update(id, { assignee_person_id: personId })
      setConversation(await conversationService.getById(id))
    } catch {
      // O interceptor já avisou o erro.
    } finally {
      setBusy(false)
    }
  }

  return { conversation, loading, busy, reload: load, send, setStatus, assign }
}
