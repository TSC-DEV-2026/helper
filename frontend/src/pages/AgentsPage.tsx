import { UserMinus, UserPlus, UserCheck } from "lucide-react"
import { useState, type FormEvent } from "react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Input, Select } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Pagination } from "@/components/ui/pagination"
import { Spinner } from "@/components/ui/spinner"
import { useAgents } from "@/hooks/useAgents"
import { useAuthStore } from "@/store/auth.store"
import type { Role } from "@/types/api"
import { formatCpf, onlyDigits } from "@/utils/digits"
import { roleLabel } from "@/utils/format"

export function AgentsPage() {
  const agents = useAgents()
  const currentPersonId = useAuthStore((state) => state.user?.person_id)
  const [cpf, setCpf] = useState("")
  const [fullName, setFullName] = useState("")
  const [email, setEmail] = useState("")
  const [role, setRole] = useState<Role>("agent")

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const created = await agents.create({
      cpf: onlyDigits(cpf),
      full_name: fullName.trim(),
      email: email.trim(),
      role,
    })
    if (created) {
      setCpf("")
      setFullName("")
      setEmail("")
      setRole("agent")
    }
  }

  return (
    <div className="mx-auto max-w-4xl">
      <h1 className="text-2xl font-bold tracking-tight">Atendentes</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Quem pode responder atendimentos. A pessoa é criada no Auther e recebe o convite por e-mail.
      </p>

      <Card className="mt-6 p-5">
        <form className="grid gap-4 md:grid-cols-2" onSubmit={onSubmit}>
          <div className="space-y-2">
            <Label htmlFor="agent_cpf">CPF</Label>
            <Input
              id="agent_cpf"
              inputMode="numeric"
              placeholder="000.000.000-00"
              value={cpf}
              onChange={(event) => setCpf(formatCpf(event.target.value))}
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="agent_name">Nome completo</Label>
            <Input
              id="agent_name"
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              maxLength={255}
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="agent_email">E-mail</Label>
            <Input
              id="agent_email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="agent_role">Papel</Label>
            <Select id="agent_role" value={role} onChange={(event) => setRole(event.target.value as Role)}>
              <option value="agent">Atendente</option>
              <option value="admin">Administrador</option>
            </Select>
          </div>
          <div className="flex justify-end md:col-span-2">
            <Button type="submit" disabled={agents.saving}>
              {agents.saving ? <Spinner /> : <UserPlus className="h-4 w-4" aria-hidden />}
              Adicionar atendente
            </Button>
          </div>
        </form>
      </Card>

      <Card className="mt-6 overflow-hidden">
        {agents.loading ? (
          <div className="flex items-center justify-center py-16 text-muted-foreground">
            <Spinner className="h-5 w-5" />
          </div>
        ) : agents.items.length === 0 ? (
          <p className="py-16 text-center text-sm text-muted-foreground">Nenhum atendente cadastrado.</p>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
              <tr>
                <th className="px-5 py-3 font-semibold">Nome</th>
                <th className="px-5 py-3 font-semibold">Papel</th>
                <th className="px-5 py-3 font-semibold">Situação</th>
                <th className="px-5 py-3 text-right font-semibold">Ação</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {agents.items.map((agent) => (
                <tr key={agent.id}>
                  <td className="px-5 py-3 font-medium">{agent.full_name || `Pessoa #${agent.person_id}`}</td>
                  <td className="px-5 py-3">
                    <Badge tone={agent.role === "admin" ? "brand" : "neutral"}>{roleLabel(agent.role)}</Badge>
                  </td>
                  <td className="px-5 py-3">
                    <Badge tone={agent.active ? "resolved" : "danger"}>{agent.active ? "Ativo" : "Inativo"}</Badge>
                  </td>
                  <td className="px-5 py-3 text-right">
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={agent.person_id === currentPersonId && agent.active}
                      title={agent.person_id === currentPersonId && agent.active ? "Você não pode desativar a si mesmo" : undefined}
                      onClick={() => void agents.toggleActive(agent)}
                    >
                      {agent.active ? <UserMinus className="h-4 w-4" aria-hidden /> : <UserCheck className="h-4 w-4" aria-hidden />}
                      {agent.active ? "Desativar" : "Reativar"}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>

      <Pagination page={agents.page} limit={agents.limit} total={agents.total} onChange={agents.setPage} />
    </div>
  )
}
