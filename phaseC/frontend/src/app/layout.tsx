import type { Metadata } from "next";
import type { ReactNode } from "react";

import "@/styles/globals.css";

import { AppShell } from "@/components/AppShell";

export const metadata: Metadata = {
  title: "AI-LEO Policy Simulator — Phase C8 Dashboard",
  description:
    "Research-grade dashboard for the AI-LEO Policy Simulator (SGP4 + conjunction screening + policy regimes + AI triage). Non-operational.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-space-900 text-slate-100">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
