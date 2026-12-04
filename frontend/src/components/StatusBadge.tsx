import { Badge } from "@/components/ui/badge"
import type { ConversationStatus } from "@/types/api"
import { statusLabel } from "@/utils/format"

export function StatusBadge({ status }: { status: ConversationStatus }) {
  const tone = status === "resolved" ? "resolved" : status === "closed" ? "danger" : "open"
  return <Badge tone={tone}>{statusLabel(status)}</Badge>
}
