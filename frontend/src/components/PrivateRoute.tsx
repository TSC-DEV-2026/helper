import { Navigate, Outlet, useLocation } from "react-router-dom"

import { Spinner } from "@/components/ui/spinner"
import { ROUTES } from "@/routes"
import { useAuthStore } from "@/store/auth.store"

export function PrivateRoute() {
  const ready = useAuthStore((state) => state.ready)
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const location = useLocation()

  if (!ready) {
    return (
      <div className="flex min-h-dvh items-center justify-center text-muted-foreground">
        <Spinner className="h-6 w-6" />
      </div>
    )
  }
  if (!isAuthenticated) {
    return <Navigate to={ROUTES.login} replace state={{ from: location.pathname }} />
  }
  return <Outlet />
}

export function AdminRoute() {
  const role = useAuthStore((state) => state.user?.role)
  if (role !== "admin") {
    return <Navigate to={ROUTES.inbox} replace />
  }
  return <Outlet />
}
