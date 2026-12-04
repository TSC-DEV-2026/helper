import { FormEvent, useState } from "react"
import { Link, useNavigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { Input, Textarea } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { ROUTES } from "@/routes"
import * as conversationService from "@/services/conversation.service"
import { toastSuccess } from "@/store/toast.store"
import { apiErrorMessage } from "@/utils/api-error"

export function NewConversationPage() {
  const navigate = useNavigate()
  const [companyLabel, setCompanyLabel] = useState("")
  const [firstMessage, setFirstMessage] = useState("")
  const [error, setError] = useState("")
  const [saving, setSaving] = useState(false)

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    setError("")
    setSaving(true)
    try {
      const created = await conversationService.create({
        company_label: companyLabel.trim() || undefined,
        first_message: firstMessage.trim() || undefined,
      })
      toastSuccess("Atendimento aberto.")
      navigate(ROUTES.conversation(created.id), { replace: true })
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : apiErrorMessage(caught))
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className="mx-auto max-w-lg space-y-4" onSubmit={onSubmit}>
      <h1 className="text-xl font-semibold">Novo atendimento</h1>
      <p className="text-sm text-muted-foreground">
        Abertura manual para teste. O solicitante é você; no futuro as conversas chegam pelo balão do Ponto.
      </p>
      <div className="space-y-2">
        <Label htmlFor="company_label">Empresa (contexto)</Label>
        <Input
          id="company_label"
          placeholder="Ex.: Padaria Central LTDA"
          value={companyLabel}
          onChange={(event) => setCompanyLabel(event.target.value)}
          maxLength={255}
        />
      </div>
      <div className="space-y-2">
        <Label htmlFor="first_message">Primeira mensagem</Label>
        <Textarea
          id="first_message"
          rows={4}
          placeholder="Descreva o pedido de ajuda"
          value={firstMessage}
          onChange={(event) => setFirstMessage(event.target.value)}
          maxLength={5000}
        />
      </div>
      {error ? <p className="text-sm text-destructive">{error}</p> : null}
      <div className="flex items-center gap-3">
        <Button type="submit" disabled={saving}>
          Abrir atendimento
        </Button>
        <Link to={ROUTES.inbox} className="text-sm text-muted-foreground">
          Cancelar
        </Link>
      </div>
    </form>
  )
}
