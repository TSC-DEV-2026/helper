const dateTime = new Intl.DateTimeFormat("pt-BR", {
  day: "2-digit",
  month: "2-digit",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
})

const timeOnly = new Intl.DateTimeFormat("pt-BR", { hour: "2-digit", minute: "2-digit" })

export function formatDateTime(value: string): string {
  return dateTime.format(new Date(value))
}

/** Hoje → só a hora; antes → data e hora. */
export function formatLastActivity(value: string): string {
  const date = new Date(value)
  const now = new Date()
  const sameDay =
    date.getFullYear() === now.getFullYear() &&
    date.getMonth() === now.getMonth() &&
    date.getDate() === now.getDate()
  return sameDay ? `Hoje, ${timeOnly.format(date)}` : dateTime.format(date)
}

export function roleLabel(role: string): string {
  return role === "admin" ? "Administrador" : "Atendente"
}

export function statusLabel(status: string): string {
  if (status === "resolved") return "Resolvido"
  if (status === "closed") return "Encerrado"
  return "Aberto"
}
