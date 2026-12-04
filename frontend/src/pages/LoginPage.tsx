import { ArrowRight, Lock, User } from "lucide-react"
import { useState, type FormEvent } from "react"
import { Navigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Spinner } from "@/components/ui/spinner"
import { useLogin } from "@/hooks/useSession"
import { ROUTES } from "@/routes"
import { useAuthStore } from "@/store/auth.store"
import { formatCpf, onlyDigits } from "@/utils/digits"

export function LoginPage() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const submitLogin = useLogin()
  const [cpf, setCpf] = useState("")
  const [password, setPassword] = useState("")
  const [submitting, setSubmitting] = useState(false)

  if (isAuthenticated) {
    return <Navigate to={ROUTES.inbox} replace />
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    setSubmitting(true)
    try {
      await submitLogin(onlyDigits(cpf), password)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex min-h-dvh">
      <div className="hidden w-1/2 shrink-0 flex-col justify-between bg-brand-nav p-12 text-white md:flex">
        <p className="text-xl font-bold tracking-tight">Helpr</p>
        <div>
          <h2 className="text-3xl font-bold leading-tight">Atendimento interno,
            <br />
            em um só lugar.</h2>
          <p className="mt-3 max-w-sm text-sm text-brand-nav-text">
            Responda os pedidos de ajuda da equipe com histórico, status e responsável.
          </p>
        </div>
        <p className="text-xs text-brand-nav-text/60">Login pelo Auther</p>
      </div>

      <div className="flex w-full items-center justify-center bg-background px-5 py-10 md:w-1/2">
        <div className="w-full max-w-[420px] rounded-2xl border border-border bg-card px-8 py-10 shadow-sm">
          <p className="text-center text-base font-semibold tracking-tight text-primary">Helpr</p>
          <h1 className="mt-3 text-center text-3xl font-bold tracking-tight">Entrar</h1>
          <p className="mt-2 text-center text-sm text-muted-foreground">Use o CPF e a senha da sua conta.</p>

          <form className="mt-8 space-y-5" onSubmit={onSubmit}>
            <div className="space-y-2">
              <Label htmlFor="cpf">CPF</Label>
              <div className="relative">
                <User className="pointer-events-none absolute left-3 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-muted-foreground" aria-hidden />
                <Input
                  id="cpf"
                  name="username"
                  autoComplete="username"
                  inputMode="numeric"
                  placeholder="000.000.000-00"
                  className="pl-10"
                  value={cpf}
                  onChange={(event) => setCpf(formatCpf(event.target.value))}
                  required
                />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Senha</Label>
              <div className="relative">
                <Lock className="pointer-events-none absolute left-3 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-muted-foreground" aria-hidden />
                <Input
                  id="password"
                  name="password"
                  type="password"
                  autoComplete="current-password"
                  placeholder="Digite sua senha"
                  className="pl-10"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  required
                />
              </div>
            </div>
            <Button type="submit" size="lg" className="w-full" disabled={submitting}>
              {submitting ? <Spinner /> : null}
              Entrar
              {submitting ? null : <ArrowRight className="h-4 w-4" aria-hidden />}
            </Button>
          </form>
        </div>
      </div>
    </div>
  )
}
