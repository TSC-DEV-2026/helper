import { useLoaderStore } from "@/store/loader.store"
import { cn } from "@/utils/cn"

/** Barra fina fixa no topo. Overlay: não ocupa espaço no fluxo do layout. */
export function GlobalLoader() {
  const isLoading = useLoaderStore((state) => state.isLoading)
  return (
    <div
      aria-hidden
      className={cn(
        "pointer-events-none fixed inset-x-0 top-0 z-[100] h-[3px] overflow-hidden transition-opacity duration-150",
        isLoading ? "opacity-100" : "opacity-0",
      )}
    >
      <div className="animate-loader-slide h-full w-1/3 bg-brand-focus" />
    </div>
  )
}
