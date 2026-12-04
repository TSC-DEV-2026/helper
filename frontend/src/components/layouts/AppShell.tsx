import { LogOut, MessageSquare, Users, type LucideIcon } from "lucide-react"
import { NavLink, Outlet } from "react-router-dom"

import { useLogout } from "@/hooks/useSession"
import { ROUTES } from "@/routes"
import { useAuthStore } from "@/store/auth.store"
import { cn } from "@/utils/cn"
import { roleLabel } from "@/utils/format"

type NavItem = {
  to: string
  label: string
  icon: LucideIcon
  adminOnly?: boolean
}

const NAV: NavItem[] = [
  { to: ROUTES.inbox, label: "Atendimentos", icon: MessageSquare },
  { to: ROUTES.agents, label: "Atendentes", icon: Users, adminOnly: true },
]

const itemClass =
  "flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors"

export function AppShell() {
  const user = useAuthStore((state) => state.user)
  const logout = useLogout()
  const items = NAV.filter((item) => !item.adminOnly || user?.role === "admin")

  return (
    <div className="flex min-h-dvh">
      <aside className="sticky top-0 flex h-dvh w-60 shrink-0 flex-col bg-brand-nav text-brand-nav-text">
        <div className="px-5 py-6">
          <p className="text-lg font-bold tracking-tight text-white">Helpr</p>
          <p className="text-xs text-brand-nav-text/70">Atendimento interno</p>
        </div>
        <nav className="flex-1 space-y-1 px-3" aria-label="Principal">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                cn(
                  itemClass,
                  isActive ? "bg-brand-nav-active text-white" : "hover:bg-brand-nav-active/60 hover:text-white",
                )
              }
            >
              <item.icon className="h-5 w-5" aria-hidden />
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="space-y-3 border-t border-white/10 p-3">
          <div className="px-3">
            <p className="truncate text-sm font-semibold text-white">{user?.full_name}</p>
            <p className="text-xs text-brand-nav-text/70">{user ? roleLabel(user.role) : ""}</p>
          </div>
          <button
            type="button"
            onClick={() => void logout()}
            className={cn(itemClass, "hover:bg-brand-nav-active/60 hover:text-white")}
          >
            <LogOut className="h-5 w-5" aria-hidden />
            Sair
          </button>
        </div>
      </aside>
      <main className="min-w-0 flex-1 px-8 py-8">
        <Outlet />
      </main>
    </div>
  )
}
