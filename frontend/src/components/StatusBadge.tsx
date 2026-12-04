import { Badge } from "@/components/ui/badge"
import type { ConversationStatus } from "@/types/api"
import { statusLabel } from "@/utils/format"

export function StatusBadge({ status }: { status: ConversationStatus }) {
  return <Badge tone={status === "resolved" ? "resolved" : "open"}>{statusLabel(status)}</Badge>
}
