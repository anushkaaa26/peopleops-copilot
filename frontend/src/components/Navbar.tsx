"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Moon, Sun } from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import type { UserRole } from "@/lib/types";

const NAV_TABS = [
  { href: "/", label: "Ask HR" },
  { href: "/hire", label: "Hire Talent" },
  { href: "/onboard", label: "Onboarding" },
  { href: "/analytics", label: "Team Insights" },
  { href: "/audit", label: "Safety Log" },
  { href: "/evals", label: "Quality Checks" },
];

const ROLES: { value: UserRole; label: string; hint: string }[] = [
  {
    value: "Employee",
    label: "Employee",
    hint: "Everyday employee view: Ask HR, browse courses, see general team stats",
  },
  {
    value: "Manager - Engineering",
    label: "Eng Manager",
    hint: "Screen candidates, start onboarding, and view Engineering team insights",
  },
  {
    value: "HR Admin",
    label: "HR Admin",
    hint: "Full access: approve requests, update handbooks, view company insights",
  },
];

export function Navbar() {
  const pathname = usePathname();
  const { role, setRole, dark, toggleTheme } = useAppContext();

  return (
    <header className="sticky top-0 z-40 border-b border-[#E6E0D8] dark:border-[#2A2926] bg-white dark:bg-[#1C1B19]">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between gap-4">
          {/* Calm Editorial Brand */}
          <Link href="/" className="flex items-center gap-2.5 shrink-0">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#1F6E58] text-white font-bold text-sm">
              K
            </div>
            <div className="leading-tight">
              <span className="block text-[14px] font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC] whitespace-nowrap">
                Kaveri PeopleOps
              </span>
              <span className="block text-[11px] text-[#78716C] dark:text-[#A8A29E] whitespace-nowrap">
                BazaarX · LogiFlow · BrandCraft
              </span>
            </div>
          </Link>

          {/* Clean Underlined Navigation */}
          <nav className="hidden lg:flex items-center gap-1 h-full">
            {NAV_TABS.map((tab) => {
              const active = pathname === tab.href;
              return (
                <Link
                  key={tab.href}
                  href={tab.href}
                  className={`relative flex items-center h-full px-3 text-[13px] font-medium whitespace-nowrap transition-colors ${
                    active
                      ? "text-[#1F6E58] dark:text-[#6EE7B7] font-semibold"
                      : "text-[#57534E] dark:text-[#A8A29E] hover:text-[#1F1D1A] dark:hover:text-white"
                  }`}
                >
                  {tab.label}
                  {active && (
                    <span className="absolute bottom-0 left-3 right-3 h-[2px] rounded-full bg-[#1F6E58] dark:bg-[#6EE7B7]" />
                  )}
                </Link>
              );
            })}
          </nav>

          {/* Understated Role Switcher + Theme */}
          <div className="flex items-center gap-2 shrink-0">
            <div
              className="flex items-center rounded-lg bg-[#F4F0EA] dark:bg-[#262522] p-0.5 border border-[#E6E0D8] dark:border-[#34322E]"
              title="Switch who you are viewing as"
            >
              {ROLES.map((r) => (
                <button
                  key={r.value}
                  type="button"
                  title={r.hint}
                  onClick={() => setRole(r.value)}
                  className={`whitespace-nowrap rounded-md px-2.5 py-1 text-[11px] font-medium transition-colors ${
                    role === r.value
                      ? "bg-white dark:bg-[#141413] text-[#1F1D1A] dark:text-white shadow-sm font-semibold"
                      : "text-[#57534E] dark:text-[#A8A29E] hover:text-[#1F1D1A] dark:hover:text-white"
                  }`}
                >
                  {r.label}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle color mode"
              className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#E6E0D8] dark:border-[#34322E] text-[#57534E] dark:text-[#A8A29E] hover:bg-[#F4F0EA] dark:hover:bg-[#262522] transition-colors"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {/* Mobile Nav */}
        <div className="flex lg:hidden items-center gap-1.5 overflow-x-auto pb-2.5">
          {NAV_TABS.map((tab) => {
            const active = pathname === tab.href;
            return (
              <Link
                key={tab.href}
                href={tab.href}
                className={`whitespace-nowrap rounded-lg px-3 py-1.5 text-xs font-medium ${
                  active
                    ? "bg-[#E6F3EC] text-[#1F6E58] font-semibold"
                    : "text-[#57534E] bg-[#F4F0EA]"
                }`}
              >
                {tab.label}
              </Link>
            );
          })}
        </div>
      </div>
    </header>
  );
}
