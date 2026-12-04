import {
  ArrowLeft,
  Building2,
  CheckCircle2,
  Paperclip,
  RefreshCw,
  RotateCcw,
  Send,
  UserCheck,
  XCircle,
} from "lucide-react"
import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react"
import { Link, useParams } from "react-router-dom"

import { StatusBadge } from "@/components/StatusBadge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Textarea } from "@/components/ui/input"
import { Spinner } from "@/components/ui/spinner"
import { useConversation } from "@/hooks/useConversation"
import { ROUTES } from "@/routes"
import { useAuthStore } from "@/store/auth.store"
import type { Message } from "@/types/api"
import { cn } from "@/utils/cn"
import { formatDateTime } from "@/utils/format"

const ACCEPT = "image/png,image/jpeg,image/webp,image/gif,.zip,.rar,application/zip,application/vnd.rar"

function MessageBubble({ message, mine }: { message: Message; mine: boolean }) {
  if (message.author_role === "system") {
    return (
      <p className="py-1 text-center text-xs text-muted-foreground">
        {message.body} · {formatDateTime(message.created_at)}
      </p>
    )
  }
  const fromRequester = message.author_role === "requester"
  const isImage = Boolean(message.attachment_content_type?.startsWith("image/") && message.attachment_url)
  return (
    <div className={cn("flex", fromRequester ? "justify-start" : "justify-end")}>
      <div
        className={cn(
          "max-w-[75%] rounded-2xl px-4 py-2.5 text-sm shadow-sm",
          fromRequester ? "rounded-bl-sm border border-border bg-card" : "rounded-br-sm bg-primary text-primary-foreground",
        )}
      >
        <p className={cn("text-xs font-semibold", fromRequester ? "text-muted-foreground" : "text-primary-foreground/80")}>
          {mine ? "Você" : message.author_name || `Pessoa #${message.author_person_id}`}
        </p>
        {message.body ? <p className="mt-0.5 whitespace-pre-wrap break-words">{message.body}</p> : null}
        {message.attachment_url ? (
          <div className="mt-2">
            {isImage ? (
              <a href={message.attachment_url} target="_blank" rel="noreferrer">
                <img src={message.attachment_url} alt={message.attachment_name || "anexo"} className="max-h-48 rounded-lg" />
              </a>
            ) : (
              <a
                href={message.attachment_url}
                target="_blank"
                rel="noreferrer"
                className={cn("inline-flex items-center gap-1 underline", fromRequester ? "text-primary" : "text-primary-foreground")}
              >
                <Paperclip className="h-3.5 w-3.5" aria-hidden />
                {message.attachment_name || "Baixar anexo"}
              </a>
            )}
          </div>
        ) : null}
        <p className={cn("mt-1 text-right text-[11px]", fromRequester ? "text-muted-foreground" : "text-primary-foreground/70")}>
          {formatDateTime(message.created_at)}
        </p>
      </div>
    </div>
  )
}

export function ConversationPage() {
  const params = useParams()
  const id = Number(params.id)
  const userId = useAuthStore((state) => state.user?.person_id)
  const { conversation, loading, busy, reload, send, sendFile, setStatus, assign } = useConversation(id)
  const [draft, setDraft] = useState("")
  const bottomRef = useRef<HTMLDivElement>(null)
  const fileRef = useRef<HTMLInputElement>(null)
  const messageCount = conversation?.messages.length ?? 0

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" })
  }, [messageCount])

  async function submit(event?: FormEvent) {
    event?.preventDefault()
    const body = draft.trim()
    if (!body || busy) return
    if (await send(body)) setDraft("")
  }

  async function onPickFile(file: File | undefined) {
    if (!file || busy) return
    await sendFile(file, draft.trim())
    setDraft("")
    if (fileRef.current) fileRef.current.value = ""
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault()
      void submit()
    }
  }

  if (loading && !conversation) {
    return (
      <div className="flex items-center justify-center py-24 text-muted-foreground">
        <Spinner className="h-6 w-6" />
      </div>
    )
  }

  if (!conversation) {
    return (
      <div className="mx-auto max-w-3xl">
        <Link to={ROUTES.inbox} className="inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline">
          <ArrowLeft className="h-4 w-4" aria-hidden />
          Voltar aos atendimentos
        </Link>
        <p className="mt-8 text-center text-sm text-muted-foreground">Atendimento não encontrado.</p>
      </div>
    )
  }

  const closed = conversation.status === "closed"
  const resolved = conversation.status === "resolved"
  const ended = closed || resolved
  const assignedToMe = conversation.assignee_person_id === userId

  return (
    <div className="mx-auto flex h-[calc(100dvh-4rem)] max-w-3xl flex-col">
      <Link to={ROUTES.inbox} className="inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline">
        <ArrowLeft className="h-4 w-4" aria-hidden />
        Atendimentos
      </Link>

      <div className="mt-3 flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <h1 className="truncate text-xl font-bold tracking-tight">
              {conversation.requester_name || `Pessoa #${conversation.requester_person_id}`}
            </h1>
            <StatusBadge status={conversation.status} />
          </div>
          <p className="mt-1 flex flex-wrap items-center gap-x-3 text-xs text-muted-foreground">
            {conversation.company_label ? (
              <span className="flex items-center gap-1">
                <Building2 className="h-3.5 w-3.5" aria-hidden />
                {conversation.company_label}
              </span>
            ) : null}
            <span>Aberto em {formatDateTime(conversation.created_at)}</span>
            {conversation.assignee_name ? <span>Responsável: {conversation.assignee_name}</span> : null}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="ghost" size="sm" onClick={() => void reload()} aria-label="Atualizar conversa">
            <RefreshCw className="h-4 w-4" aria-hidden />
          </Button>
          {assignedToMe ? (
            <Button variant="outline" size="sm" disabled={busy} onClick={() => void assign(null)}>
              Soltar
            </Button>
          ) : (
            <Button variant="outline" size="sm" disabled={busy || userId === undefined} onClick={() => userId !== undefined && void assign(userId)}>
              <UserCheck className="h-4 w-4" aria-hidden />
              Pegar pra mim
            </Button>
          )}
          {ended ? (
            <Button variant="outline" size="sm" disabled={busy} onClick={() => void setStatus("open")}>
              <RotateCcw className="h-4 w-4" aria-hidden />
              Reabrir
            </Button>
          ) : (
            <>
              <Button variant="success" size="sm" disabled={busy} onClick={() => void setStatus("resolved")}>
                <CheckCircle2 className="h-4 w-4" aria-hidden />
                Resolver
              </Button>
              <Button variant="outline" size="sm" disabled={busy} onClick={() => void setStatus("closed")}>
                <XCircle className="h-4 w-4" aria-hidden />
                Encerrar
              </Button>
            </>
          )}
        </div>
      </div>

      <Card className="mt-4 flex-1 space-y-3 overflow-y-auto bg-muted/40 p-4">
        {conversation.messages.length === 0 ? (
          <p className="py-10 text-center text-sm text-muted-foreground">Nenhuma mensagem ainda.</p>
        ) : (
          conversation.messages.map((message) => (
            <MessageBubble key={message.id} message={message} mine={message.author_person_id === userId && message.author_role !== "system"} />
          ))
        )}
        <div ref={bottomRef} />
      </Card>

      {closed ? (
        <p className="mt-3 text-center text-sm text-muted-foreground">Atendimento encerrado. Reabra para continuar.</p>
      ) : (
        <form className="mt-3 flex items-end gap-2" onSubmit={submit}>
          <input
            ref={fileRef}
            type="file"
            className="hidden"
            accept={ACCEPT}
            onChange={(event) => void onPickFile(event.target.files?.[0])}
          />
          <Button type="button" variant="outline" size="lg" disabled={busy} onClick={() => fileRef.current?.click()} aria-label="Anexar arquivo">
            <Paperclip className="h-4 w-4" aria-hidden />
          </Button>
          <Textarea
            rows={2}
            placeholder={resolved ? "Enviar uma mensagem reabre o atendimento…" : "Escreva uma resposta (Ctrl+Enter envia)"}
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={onKeyDown}
            maxLength={5000}
            aria-label="Mensagem"
          />
          <Button type="submit" size="lg" disabled={busy || !draft.trim()}>
            {busy ? <Spinner /> : <Send className="h-4 w-4" aria-hidden />}
            Enviar
          </Button>
        </form>
      )}
    </div>
  )
}
