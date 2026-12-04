export const ROUTES = {
  login: "/login",
  inbox: "/atendimentos",
  conversation: (id: number | string) => `/atendimentos/${id}`,
  agents: "/atendentes",
} as const
