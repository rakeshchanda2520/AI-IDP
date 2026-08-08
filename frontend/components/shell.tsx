"use client";

import {
  BarChart3,
  Inbox,
  LogOut,
  MessageSquareText,
  ShieldCheck,
  Upload
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearToken } from "@/lib/auth";

const navItems = [
  { href: "/", label: "Dashboard", icon: BarChart3 },
  { href: "/documents", label: "Documents", icon: Upload },
  { href: "/review", label: "Review", icon: Inbox },
  { href: "/chat", label: "Chat", icon: MessageSquareText }
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();

  return (
    <div className="min-h-screen">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-line bg-white lg:block">
        <div className="flex h-16 items-center gap-3 border-b border-line px-5">
          <div className="flex h-9 w-9 items-center justify-center rounded bg-brand text-white">
            <ShieldCheck size={20} aria-hidden />
          </div>
          <div>
            <div className="text-sm font-semibold">AI IDP</div>
            <div className="text-xs text-slate-500">POC Console</div>
          </div>
        </div>
        <nav className="space-y-1 px-3 py-4">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 rounded px-3 py-2 text-sm transition ${
                  active ? "bg-teal-50 text-brand" : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                <Icon size={18} aria-hidden />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <button
          className="focus-ring absolute bottom-4 left-3 right-3 flex items-center gap-3 rounded px-3 py-2 text-sm text-slate-600 hover:bg-slate-100"
          onClick={() => {
            clearToken();
            router.push("/login");
          }}
          type="button"
        >
          <LogOut size={18} aria-hidden />
          Sign out
        </button>
      </aside>
      <main className="lg:pl-64">
        <div className="min-h-screen px-4 py-5 sm:px-6 lg:px-8">{children}</div>
      </main>
    </div>
  );
}
