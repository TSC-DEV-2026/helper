import { useCallback, useEffect, useRef, useState } from "react"

import * as conversationService from "@/services/conversation.service"
import { toastError, toastSuccess } from "@/store/toast.store"
import type { ConversationDetail, ConversationStatus, Message } from "@/types/api"
import { apiErrorMessage } from "@/utils/api-error"

const POLL_MS = 2500

export function useConversation(id: number) {
  const [conversation, setConversation] = useState<ConversationDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const lastIdRef = useRef(0)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const detail = await conversationService.getById(id)
      setConversation(detail)
      lastIdRef.current = detail.messages.at(-1)?.id ?? 0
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

  useEffect(() => {
    if (!id || !Number.isFinite(id)) return
    const timer = window.setInterval(async () => {
      try {
        const after = lastIdRef.current
        const detail = await conversationService.getById(id, after || undefined, true)
        setConversation((prev) => {
          if (!prev) return detail
          const incoming = detail.messages
          const merged: Message[] =
            after > 0 && incoming.length > 0
              ? [...prev.messages, ...incoming.filter((m) => m.id > after)]
              : after > 0
                ? prev.messages
                : detail.messages
          const nextLast = merged.at(-1)?.id ?? after
          lastIdRef.current = nextLast
          return {
            ...prev,
            ...detail,
            messages: merged,
          }
        })
      } catch {
        // silencia falhas de polling
      }
    }, POLL_MS)
    return () => window.clearInterval(timer)
  }, [id])

  async function send(body: string): Promise<boolean> {
    setBusy(true)
    try {
      await conversationService.sendMessage(id, body)
      await load()
      return true
    } catch {
      return false
    } finally {
      setBusy(false)
    }
  }

  async function sendFile(file: File, caption = ""): Promise<boolean> {
    setBusy(true)
    try {
      await conversationService.sendAttachment(id, file, caption)
      await load()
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
      await load()
      const label = status === "resolved" ? "resolvido" : status === "closed" ? "encerrado" : "reaberto"
      toastSuccess(`Atendimento ${label}.`)
    } catch {
      // interceptor
    } finally {
      setBusy(false)
    }
  }

  async function assign(personId: number | null): Promise<void> {
    setBusy(true)
    try {
      await conversationService.update(id, { assignee_person_id: personId })
      await load()
    } catch {
      // interceptor
    } finally {
      setBusy(false)
    }
  }

  return { conversation, loading, busy, reload: load, send, sendFile, setStatus, assign }
}
