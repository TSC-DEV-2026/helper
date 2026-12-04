import { useState, type FormEvent } from "react"
import { Link, Navigate } from "react-router-dom"

import { PublicFrame } from "@/components/PublicFrame"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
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
    <PublicFrame title="Entrar">
      <form className="space-y-4" onSubmit={onSubmit}>
        <div className="space-y-2">
          <Label htmlFor="cpf">CPF</Label>
          <Input
            id="cpf"
            name="username"
            autoComplete="username"
            inputMode="numeric"
            placeholder="000.000.000-00"
            value={cpf}
            onChange={(event) => setCpf(formatCpf(event.target.value))}
            required
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Senha</Label>
          <Input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />
        </div>
        <Button type="submit" className="w-full" disabled={submitting}>
          Entrar
        </Button>
        <Link to={ROUTES.forgotPassword} className="block text-center text-sm text-muted-foreground">
          Esqueci a senha
        </Link>
      </form>
    </PublicFrame>
  )
}
