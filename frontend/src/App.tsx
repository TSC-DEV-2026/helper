import { Suspense, lazy, useEffect } from "react"
import { Navigate, Route, Routes, useLocation } from "react-router-dom"

import { AdminRoute, PrivateRoute } from "@/components/PrivateRoute"
import { AppShell } from "@/components/layouts/AppShell"
import { GlobalLoader } from "@/components/ui/global-loader"
import { Spinner } from "@/components/ui/spinner"
import { Toaster } from "@/components/ui/toaster"
import { useSessionBoot } from "@/hooks/useSession"
import { ROUTES } from "@/routes"
import { useLoaderStore } from "@/store/loader.store"

const LoginPage = lazy(() => import("@/pages/LoginPage").then((m) => ({ default: m.LoginPage })))
const InboxPage = lazy(() => import("@/pages/InboxPage").then((m) => ({ default: m.InboxPage })))
const ConversationPage = lazy(() => import("@/pages/ConversationPage").then((m) => ({ default: m.ConversationPage })))
const AgentsPage = lazy(() => import("@/pages/AgentsPage").then((m) => ({ default: m.AgentsPage })))

function PageFallback() {
  return (
    <div className="flex min-h-[40vh] items-center justify-center text-muted-foreground">
      <Spinner className="h-6 w-6" />
    </div>
  )
}

/** Navegação entre páginas aciona o loader global por um instante. */
function useNavigationLoader() {
  const location = useLocation()
  useEffect(() => {
    const { start, stop } = useLoaderStore.getState()
    let stopped = false
    const finish = () => {
      if (!stopped) {
        stopped = true
        stop()
      }
    }
    start()
    const timer = window.setTimeout(finish, 250)
    return () => {
      window.clearTimeout(timer)
      finish()
    }
  }, [location.pathname])
}

export default function App() {
  useSessionBoot()
  useNavigationLoader()

  return (
    <>
      <GlobalLoader />
      <Toaster />
      <Suspense fallback={<PageFallback />}>
        <Routes>
          <Route path={ROUTES.login} element={<LoginPage />} />
          <Route element={<PrivateRoute />}>
            <Route element={<AppShell />}>
              <Route path={ROUTES.inbox} element={<InboxPage />} />
              <Route path="/atendimentos/:id" element={<ConversationPage />} />
              <Route element={<AdminRoute />}>
                <Route path={ROUTES.agents} element={<AgentsPage />} />
              </Route>
            </Route>
          </Route>
          <Route path="*" element={<Navigate to={ROUTES.inbox} replace />} />
        </Routes>
      </Suspense>
    </>
  )
}
