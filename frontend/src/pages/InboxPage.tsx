import { Building2, MessageSquarePlus, RefreshCw } from "lucide-react"
import { useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router-dom"

import { StatusBadge } from "@/components/StatusBadge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input, Textarea } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Pagination } from "@/components/ui/pagination"
import { Spinner } from "@/components/ui/spinner"
import { useInbox } from "@/hooks/useInbox"
import { ROUTES } from "@/routes"
import type { ConversationStatusFilter } from "@/types/api"
import { cn } from "@/utils/cn"
import { formatLastActivity } from "@/utils/format"

const TABS: { value: ConversationStatusFilter; label: string }[] = [
  { value: "open", label: "Abertos" },
  { value: "resolved", label: "Resolvidos" },
  { value: "all", label: "Todos" },
]

export function InboxPage() {
  const navigate = useNavigate()
  const inbox = useInbox()
  const [creating, setCreating] = useState(false)
  const [companyLabel, setCompanyLabel] = useState("")
  const [firstMessage, setFirstMessage] = useState("")
  const [saving, setSaving] = useState(false)

  async function onCreate(event: FormEvent) {
    event.preventDefault()
    setSaving(true)
    try {
      const id = await inbox.createConversation(companyLabel, firstMessage)
      if (id !== null) {
        navigate(ROUTES.conversation(id))
      }
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="mx-auto max-w-4xl">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Atendimentos</h1>
          <p className="mt-1 text-sm text-muted-foreground">Conversas de pedidos de ajuda, da mais recente para a mais antiga.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => void inbox.reload()} aria-label="Atualizar lista">
            <RefreshCw className="h-4 w-4" aria-hidden />
            Atualizar
          </Button>
          <Button onClick={() => setCreating((value) => !value)}>
            <MessageSquarePlus className="h-4 w-4" aria-hidden />
            Novo atendimento
          </Button>
        </div>
      </div>

      {creating ? (
        <Card className="mt-5 p-5">
          <form className="space-y-4" onSubmit={onCreate}>
            <p className="text-xs text-muted-foreground">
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
                rows={3}
                placeholder="Descreva o pedido de ajuda"
                value={firstMessage}
                onChange={(event) => setFirstMessage(event.target.value)}
                maxLength={5000}
              />
            </div>
            <div className="flex justify-end gap-2">
              <Button type="button" variant="ghost" onClick={() => setCreating(false)}>
                Cancelar
              </Button>
              <Button type="submit" disabled={saving}>
                {saving ? <Spinner /> : null}
                Abrir atendimento
              </Button>
            </div>
          </form>
        </Card>
      ) : null}

      <div className="mt-6 flex gap-1 border-b border-border">
        {TABS.map((tab) => (
          <button
            key={tab.value}
            type="button"
            onClick={() => inbox.changeStatus(tab.value)}
            className={cn(
              "-mb-px border-b-2 px-4 py-2 text-sm font-semibold transition-colors",
              inbox.status === tab.value
                ? "border-primary text-primary"
                : "border-transparent text-muted-foreground hover:text-foreground",
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <Card className="mt-4 overflow-hidden">
        {inbox.loading ? (
          <div className="flex items-center justify-center py-16 text-muted-foreground">
            <Spinner className="h-5 w-5" />
          </div>
        ) : inbox.items.length === 0 ? (
          <p className="py-16 text-center text-sm text-muted-foreground">Nenhum atendimento nesta lista.</p>
        ) : (
          <ul className="divide-y divide-border">
            {inbox.items.map((item) => (
              <li key={item.id}>
                <Link
                  to={ROUTES.conversation(item.id)}
                  className="flex items-start gap-4 px-5 py-4 transition-colors hover:bg-muted/60"
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <p className="truncate text-sm font-semibold">{item.requester_name || `Pessoa #${item.requester_person_id}`}</p>
                      <StatusBadge status={item.status} />
                    </div>
                    {item.company_label ? (
                      <p className="mt-0.5 flex items-center gap-1 text-xs text-muted-foreground">
                        <Building2 className="h-3.5 w-3.5" aria-hidden />
                        {item.company_label}
                      </p>
                    ) : null}
                    {item.last_message_preview ? (
                      <p className="mt-1 truncate text-sm text-muted-foreground">{item.last_message_preview}</p>
                    ) : null}
                  </div>
                  <div className="shrink-0 text-right">
                    <p className="text-xs text-muted-foreground">{formatLastActivity(item.last_message_at)}</p>
                    {item.assignee_name ? <p className="mt-1 text-xs text-muted-foreground">com {item.assignee_name}</p> : null}
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Card>

      <Pagination page={inbox.page} limit={inbox.limit} total={inbox.total} onChange={inbox.setPage} />
    </div>
  )
}
