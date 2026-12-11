import { ReactNode } from "react";

export interface Widget {
  title: string;
  description: string;
  phase: number;
}

export default function DashboardShell({
  title, subtitle, widgets, children,
}: { title: string; subtitle: string; widgets: Widget[]; children?: ReactNode }) {
  return (
    <div className="mx-auto max-w-6xl">
      <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
      <p className="mt-1 text-slate-500">{subtitle}</p>
      <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {widgets.map((w) => (
          <div key={w.title} className="card">
            <div className="text-sm font-medium text-slate-500">{w.title}</div>
            <div className="mt-2 text-3xl font-semibold text-slate-300">—</div>
            <p className="mt-2 text-xs text-slate-400">{w.description}</p>
            <span className="mt-3 inline-block rounded bg-brand-50 px-2 py-0.5 text-[11px] font-medium text-brand-700">
              Arrives in Phase {w.phase}
            </span>
          </div>
        ))}
      </div>
      {children}
    </div>
  );
}
