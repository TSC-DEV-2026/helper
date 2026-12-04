import { useCallback, useEffect, useState } from "react"

import * as agentService from "@/services/agent.service"
import { toastError, toastSuccess } from "@/store/toast.store"
import type { Agent, AgentCreate } from "@/types/api"
import { apiErrorMessage } from "@/utils/api-error"

const LIMIT = 15

export function useAgents() {
  const [page, setPage] = useState(1)
  const [items, setItems] = useState<Agent[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const result = await agentService.list(page, LIMIT)
      setItems(result.items)
      setTotal(result.total)
    } catch (error) {
      toastError(apiErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }, [page])

  useEffect(() => {
    void load()
  }, [load])

  async function create(payload: AgentCreate): Promise<boolean> {
    setSaving(true)
    try {
      await agentService.create(payload)
      toastSuccess("Atendente cadastrado. O convite segue por e-mail pelo Auther.")
      await load()
      return true
    } catch {
      return false
    } finally {
      setSaving(false)
    }
  }

  async function toggleActive(agent: Agent): Promise<void> {
    try {
      await agentService.update(agent.id, { active: !agent.active })
      toastSuccess(agent.active ? "Atendente desativado." : "Atendente reativado.")
      await load()
    } catch {
      // O interceptor já avisou o erro.
    }
  }

  return { page, limit: LIMIT, items, total, loading, saving, setPage, create, toggleActive }
}
