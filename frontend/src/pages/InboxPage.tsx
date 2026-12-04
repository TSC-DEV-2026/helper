import { Building2, MessageSquarePlus, RefreshCw } from "lucide-react"
import { FormEvent, useState } from "react"
import { Link } from "react-router-dom"

import { StatusBadge } from "@/components/StatusBadge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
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
  { value: "closed", label: "Encerrados" },
  { value: "all", label: "Todos" },
]

export function InboxPage() {
  const inbox = useInbox()
  const [companyLabel, setCompanyLabel] = useState("")
  const [q, setQ] = useState("")

  function onSearch(event: FormEvent) {
    event.preventDefault()
    inbox.search({ companyLabel, q })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-xl font-semibold">Atendimentos</h1>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => void inbox.reload()} aria-label="Atualizar lista">
            <RefreshCw className="h-4 w-4" aria-hidden />
            Atualizar
          </Button>
          <Button asChild>
            <Link to={ROUTES.newConversation}>
              <MessageSquarePlus className="h-4 w-4" aria-hidden />
              Novo atendimento
            </Link>
          </Button>
        </div>
      </div>

      <form className="grid gap-3 sm:grid-cols-[1fr_1fr_auto]" onSubmit={onSearch}>
        <div className="space-y-2">
          <Label htmlFor="company_label">Empresa</Label>
          <Input
            id="company_label"
            value={companyLabel}
            onChange={(event) => setCompanyLabel(event.target.value)}
            placeholder="Nome ou trecho"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="q">Texto</Label>
          <Input
            id="q"
            value={q}
            onChange={(event) => setQ(event.target.value)}
            placeholder="Solicitante, mensagem ou #id"
          />
        </div>
        <div className="flex items-end">
          <Button type="submit">Buscar</Button>
        </div>
      </form>

      <div className="flex gap-1 border-b border-border">
        {TABS.map((tab) => (
          <button
            key={tab.value}
            type="button"
            onClick={() => inbox.changeStatus(tab.value)}
            className={cn(
              "-mb-px border-b-2 px-4 py-2 text-sm font-medium transition-colors",
              inbox.status === tab.value
                ? "border-primary text-primary"
                : "border-transparent text-muted-foreground hover:text-foreground",
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <Card className="overflow-hidden">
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
                      <p className="truncate text-sm font-medium">
                        {item.requester_name || `Pessoa #${item.requester_person_id}`}
                      </p>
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
                    {item.assignee_name ? (
                      <p className="mt-1 text-xs text-muted-foreground">com {item.assignee_name}</p>
                    ) : null}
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
