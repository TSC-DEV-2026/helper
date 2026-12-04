export const ROUTES = {
  login: "/login",
  forgotPassword: "/forgot-password",
  resetPassword: "/reset-password",
  changePassword: "/change-password",
  inbox: "/atendimentos",
  conversation: (id: number | string) => `/atendimentos/${id}`,
  agents: "/atendentes",
} as const
