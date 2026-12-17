"use client";

import React, { useState } from "react";
import { HelpCircle, X } from "lucide-react";
import { useAppContext } from "@/context/AppContext";

export function QuickHelpWidget() {
  const [open, setOpen] = useState(false);
  const { setRole } = useAppContext();

  return (
    <div className="fixed bottom-5 right-5 z-50">
      {open && (
        <div className="mb-3 w-80 sm:w-96 rounded-2xl border border-[#E6E0D8] dark:border-[#2A2926] bg-white dark:bg-[#1C1B19] shadow-lg p-5 space-y-4">
          <div className="flex items-start justify-between gap-2">
            <div>
              <h3 className="text-sm font-semibold text-[#1F1D1A] dark:text-white">
                Quick Guide
              </h3>
              <p className="text-xs text-[#78716C] mt-0.5">
                How to use Kaveri PeopleOps in under 30 seconds
              </p>
            </div>
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="rounded-lg p-1 text-[#78716C] hover:bg-[#F4F0EA]"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="space-y-2 text-xs text-[#57534E] dark:text-[#D6D3CD]">
            <div className="rounded-xl bg-[#E6F3EC] dark:bg-[#193328] p-3">
              <strong className="text-[#1F1D1A] dark:text-white block mb-0.5">1. Ask HR Questions</strong>
              Click any topic or ask in your own words. Answers always come from our 6 handbooks.
            </div>
            <div className="rounded-xl bg-[#EFEAF8] dark:bg-[#252136] p-3">
              <strong className="text-[#1F1D1A] dark:text-white block mb-0.5">2. Switch Roles Anytime</strong>
              Use the top-right switcher to preview as an Employee, Eng Manager, or HR Admin.
            </div>
            <div className="rounded-xl bg-[#FDF0E6] dark:bg-[#332419] p-3">
              <strong className="text-[#1F1D1A] dark:text-white block mb-0.5">3. Safe Approvals</strong>
              Important actions (sending emails, tickets, shortlists) always wait for human approval.
            </div>
          </div>

          <div className="pt-2 border-t border-[#EFECE6] dark:border-[#2A2926] flex items-center justify-between">
            <span className="text-[11px] text-[#78716C]">Need full admin access?</span>
            <button
              type="button"
              onClick={() => {
                setRole("HR Admin");
                setOpen(false);
              }}
              className="rounded-lg bg-[#1F6E58] hover:bg-[#185947] px-3 py-1.5 text-xs font-semibold text-white"
            >
              Switch to HR Admin
            </button>
          </div>
        </div>
      )}

      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="inline-flex items-center gap-1.5 rounded-full bg-[#1F6E58] hover:bg-[#185947] px-4 py-2 text-xs font-semibold text-white shadow-md transition-colors"
      >
        <HelpCircle className="h-4 w-4" />
        Help
      </button>
    </div>
  );
}
