import { KeyRound, LogOut, MessageSquare, Users } from "lucide-react"
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { ROUTES } from "@/routes"
import { logout, logoutAll } from "@/services/auth.service"
import { useAuthStore } from "@/store/auth.store"
import { cn } from "@/utils/cn"
import { roleLabel } from "@/utils/format"

export function AppShell() {
  const user = useAuthStore((state) => state.user)
  const navigate = useNavigate()

  async function sair() {
    try {
      await logout()
    } finally {
      useAuthStore.getState().clear()
      navigate(ROUTES.login, { replace: true })
    }
  }

  async function sairTodos() {
    try {
      await logoutAll()
    } finally {
      useAuthStore.getState().clear()
      navigate(ROUTES.login, { replace: true })
    }
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-border bg-card">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-4 px-4 py-3">
          <span className="font-semibold">Helper</span>
          <NavLink
            to={ROUTES.inbox}
            className={({ isActive }) =>
              cn("inline-flex items-center gap-2 text-sm", isActive ? "font-medium text-foreground" : "text-muted-foreground")
            }
          >
            <MessageSquare className="h-4 w-4" />
            Atendimentos
          </NavLink>
          {user?.role === "admin" ? (
            <NavLink
              to={ROUTES.agents}
              className={({ isActive }) =>
                cn("inline-flex items-center gap-2 text-sm", isActive ? "font-medium text-foreground" : "text-muted-foreground")
              }
            >
              <Users className="h-4 w-4" />
              Atendentes
            </NavLink>
          ) : null}
          <div className="ml-auto flex flex-wrap items-center gap-3 text-sm">
            <span className="text-muted-foreground">
              {user?.full_name}
              {user ? ` · ${roleLabel(user.role)}` : ""}
            </span>
            <Link to={ROUTES.changePassword} className="inline-flex items-center gap-1">
              <KeyRound className="h-4 w-4" />
              Senha
            </Link>
            <Button type="button" variant="ghost" size="sm" onClick={() => void sair()}>
              <LogOut className="h-4 w-4" />
              Sair
            </Button>
            <Button type="button" variant="ghost" size="sm" onClick={() => void sairTodos()}>
              Sair de todos
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-6">
        <Outlet />
      </main>
    </div>
  )
}
