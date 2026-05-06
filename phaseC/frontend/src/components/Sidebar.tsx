"use client";

import {
  Activity,
  AlertOctagon,
  Brain,
  FileText,
  LayoutDashboard,
  Orbit,
  ScrollText,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/", label: "Dashboard", Icon: LayoutDashboard },
  { href: "/orbits", label: "Orbits", Icon: Orbit },
  { href: "/conjunctions", label: "Conjunctions", Icon: AlertOctagon },
  { href: "/policy", label: "Policy", Icon: ScrollText },
  { href: "/ai-triage", label: "AI Triage", Icon: Brain },
  { href: "/evidence", label: "Evidence", Icon: FileText },
] as const;

function isActive(pathname: string, href: string): boolean {
  if (href === "/") return pathname === "/";
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="hidden w-60 shrink-0 border-r border-space-border bg-space-850 lg:flex lg:flex-col">
      <div className="flex items-center gap-2 px-5 py-5">
        <Activity className="h-5 w-5 text-accent-cyan" aria-hidden="true" />
        <div className="flex flex-col leading-tight">
          <span className="text-sm font-semibold text-slate-100">AI-LEO</span>
          <span className="text-[11px] uppercase tracking-wider text-slate-400">
            Policy Simulator
          </span>
        </div>
      </div>
      <nav className="flex-1 px-3 pb-6 pt-2">
        <ul className="space-y-1">
          {NAV_ITEMS.map(({ href, label, Icon }) => {
            const active = isActive(pathname ?? "/", href);
            return (
              <li key={href}>
                <Link
                  href={href}
                  className={
                    "flex items-center gap-2 rounded-md px-3 py-2 text-sm transition-colors " +
                    (active
                      ? "bg-accent-cyan/15 text-accent-cyan"
                      : "text-slate-300 hover:bg-space-700/60 hover:text-slate-100")
                  }
                >
                  <Icon className="h-4 w-4" aria-hidden="true" />
                  <span>{label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
      <div className="border-t border-space-border px-5 py-4 text-[11px] leading-relaxed text-slate-500">
        Phase C8 dashboard prototype. Outputs are research-grade.
      </div>
    </aside>
  );
}
