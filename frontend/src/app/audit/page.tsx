"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, RefreshCw, ShieldAlert, ShieldCheck } from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { apiFetch } from "@/lib/api";
import type { AuditEntry, AuditVerifyResponse } from "@/lib/types";

const MODULE_FILTERS = [
  { value: "", label: "All Activity" },
  { value: "ask_hr", label: "Ask HR" },
  { value: "hire", label: "Hire Talent" },
  { value: "onboard", label: "Onboarding" },
  { value: "analytics", label: "Team Insights" },
  { value: "telegram", label: "Telegram" },
];

export default function AuditPage() {
  const { role } = useAppContext();
  const [entries, setEntries] = useState<AuditEntry[]>([]);
  const [moduleFilter, setModuleFilter] = useState("");
  const [verifyRes, setVerifyRes] = useState<AuditVerifyResponse | null>(null);
  const [verifying, setVerifying] = useState(false);

  const loadEntries = async () => {
    try {
      const q = moduleFilter ? `?limit=100&module=${moduleFilter}` : "?limit=100";
      const data = await apiFetch<AuditEntry[]>(`/api/audit${q}`, role);
      setEntries(data);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadEntries();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [moduleFilter, role]);

  const handleVerify = async () => {
    setVerifying(true);
    try {
      const res = await apiFetch<AuditVerifyResponse>("/api/audit/verify", role);
      setVerifyRes(res);
    } finally {
      setVerifying(false);
    }
  };

  useEffect(() => {
    handleVerify();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC]">
            Safety Log
          </h1>
          <p className="text-sm text-[#57534E] dark:text-[#A8A29E] mt-1">
            A sealed history of every question, approval, and privacy mask so no record can ever be altered silently.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={loadEntries}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-white dark:bg-[#1C1B19] px-3.5 py-2 text-xs font-medium hover:bg-[#FAF8F5]"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Refresh
          </button>
          <button
            type="button"
            onClick={handleVerify}
            disabled={verifying}
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-4 py-2 text-xs font-semibold text-white"
          >
            <ShieldCheck className="h-4 w-4" />
            {verifying ? "Checking..." : "Verify Integrity"}
          </button>
        </div>
      </div>

      {verifyRes && (
        <div
          className={`rounded-2xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 ${
            verifyRes.valid
              ? "bg-[#E6F3EC] dark:bg-[#193328]"
              : "bg-[#FDF2F2] dark:bg-[#2B1919]"
          }`}
        >
          <div className="flex items-start gap-3">
            {verifyRes.valid ? (
              <CheckCircle2 className="h-5 w-5 text-[#1F6E58] shrink-0 mt-0.5" />
            ) : (
              <ShieldAlert className="h-5 w-5 text-[#9B2C2C] shrink-0 mt-0.5" />
            )}
            <div>
              <p className="text-sm font-semibold text-[#1F1D1A] dark:text-white">
                {verifyRes.valid
                  ? "History Lock Verified — Zero Tampering Found"
                  : "Warning: A Record Was Modified"}
              </p>
              <p className="text-xs text-[#57534E] dark:text-[#D6D3CD] mt-0.5">{verifyRes.message}</p>
            </div>
          </div>
          <div className="text-right font-mono text-[11px] text-[#57534E] dark:text-[#A8A29E]">
            <p>Verified Records: {verifyRes.total_entries}</p>
            <p>Latest Seal: {verifyRes.latest_hash.slice(0, 14)}…</p>
          </div>
        </div>
      )}

      <div className="flex flex-wrap gap-1.5">
        {MODULE_FILTERS.map((m) => (
          <button
            key={m.value}
            type="button"
            onClick={() => setModuleFilter(m.value)}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
              moduleFilter === m.value
                ? "bg-[#1F6E58] text-white"
                : "bg-[#F4F0EA] dark:bg-[#262522] text-[#57534E] dark:text-[#D6D3CD]"
            }`}
          >
            {m.label}
          </button>
        ))}
      </div>

      <div className="paper-card overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-[#E6E0D8] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] text-[#78716C]">
              <th className="py-3 px-4">Receipt ID</th>
              <th className="py-3 px-3">Tool &amp; Action</th>
              <th className="py-3 px-3">Role</th>
              <th className="py-3 px-3">Clean Question (No PII)</th>
              <th className="py-3 px-3">Privacy</th>
              <th className="py-3 px-3">Approval</th>
              <th className="py-3 px-3">Speed</th>
              <th className="py-3 px-4">Seal</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#EFECE6] dark:divide-[#2A2926]">
            {entries.map((e) => (
              <tr key={e.audit_id} className="hover:bg-[#FAF8F5] dark:hover:bg-[#262522]">
                <td className="py-2.5 px-4 font-mono font-semibold text-[#1F6E58] dark:text-[#6EE7B7] whitespace-nowrap">
                  {e.audit_id}
                  <div className="text-[10px] text-[#78716C] font-normal">
                    {new Date(e.timestamp).toLocaleTimeString()}
                  </div>
                </td>
                <td className="py-2.5 px-3 whitespace-nowrap">
                  <span className="rounded bg-[#F4F0EA] dark:bg-[#262522] px-1.5 py-0.5 text-[10px] font-semibold uppercase">
                    {e.module}
                  </span>
                  <div className="mt-1 font-medium">{e.action.replace(/_/g, " ")}</div>
                </td>
                <td className="py-2.5 px-3 whitespace-nowrap">{e.role}</td>
                <td className="py-2.5 px-3 max-w-xs truncate text-[11px]" title={e.redacted_input}>
                  {e.redacted_input}
                </td>
                <td className="py-2.5 px-3 whitespace-nowrap">
                  {e.pii_redacted_count > 0 ? (
                    <span className="rounded-md bg-[#FDF0E6] text-[#9A4D12] px-2 py-0.5 text-[11px] font-medium">
                      Hid {e.pii_redacted_count}
                    </span>
                  ) : (
                    <span className="text-[#78716C]">Clean</span>
                  )}
                </td>
                <td className="py-2.5 px-3 whitespace-nowrap">
                  <span className="rounded-md bg-[#F4F0EA] dark:bg-[#262522] px-2 py-0.5 text-[10px] font-medium">
                    {e.approval_status === "not_required" ? "Auto" : e.approval_status}
                  </span>
                </td>
                <td className="py-2.5 px-3 whitespace-nowrap font-mono">{e.latency_ms.toFixed(1)} ms</td>
                <td className="py-2.5 px-4 whitespace-nowrap font-mono text-[10px] text-[#1F6E58] dark:text-[#6EE7B7]">
                  {e.entry_hash.slice(0, 10)}…
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
