import { LogOut, MessageSquare, Users } from "lucide-react"
import { NavLink, Outlet } from "react-router-dom"

import { Button } from "@/components/ui/button"
import { useLogout } from "@/hooks/useSession"
import { ROUTES } from "@/routes"
import { useAuthStore } from "@/store/auth.store"
import { cn } from "@/utils/cn"
import { roleLabel } from "@/utils/format"

export function AppShell() {
  const user = useAuthStore((state) => state.user)
  const logout = useLogout()

  return (
    <div className="min-h-screen">
      <header className="border-b border-border bg-card">
        <div className="mx-auto flex max-w-5xl items-center gap-4 px-4 py-3">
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
          <div className="ml-auto flex items-center gap-3 text-sm">
            <span className="text-muted-foreground">
              {user?.full_name}
              {user ? ` · ${roleLabel(user.role)}` : ""}
            </span>
            <Button type="button" variant="ghost" size="sm" onClick={() => void logout()}>
              <LogOut className="h-4 w-4" />
              Sair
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
