import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { MetricsService, UsersService } from "@/client"
import { hasPermission } from "@/lib/permissions"
import type { UserRole } from "@/lib/permissions"

function metricsQueryOptions() {
  return {
    queryFn: () => MetricsService.getSummary(),
    queryKey: ["metrics"],
  }
}

export const Route = createFileRoute("/_layout/metrics")({
  component: Metrics,
  beforeLoad: async () => {
    const user = await UsersService.readUserMe()
    if (!hasPermission(user.role as UserRole, "view_metrics")) {
      throw redirect({ to: "/" })
    }
  },
  head: () => ({
    meta: [{ title: "Metrics - FastAPI Template" }],
  }),
})

function MetricCard({ title, value }: { title: string; value: number }) {
  return (
    <div className="rounded-lg border p-6">
      <p className="text-sm text-muted-foreground">{title}</p>
      <p className="mt-2 text-3xl font-bold">{value}</p>
    </div>
  )
}

function MetricsContent() {
  const { data } = useSuspenseQuery(metricsQueryOptions())

  return (
    <div className="grid gap-4 md:grid-cols-3">
      <MetricCard title="Total Users" value={data.total_users} />
      <MetricCard title="Active Users" value={data.active_users} />
      <MetricCard title="Total Items" value={data.total_items} />
    </div>
  )
}

function Metrics() {
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Metrics</h1>
        <p className="text-muted-foreground">Application usage overview</p>
      </div>
      <Suspense fallback={<div className="text-muted-foreground">Loading metrics...</div>}>
        <MetricsContent />
      </Suspense>
    </div>
  )
}
