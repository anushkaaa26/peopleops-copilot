"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ChevronDown, ChevronUp } from "lucide-react";
import type { TrustMetadata } from "@/lib/types";

export function TrustBadges({ trust }: { trust: TrustMetadata }) {
  const [showDetails, setShowDetails] = useState(false);

  const approvalLabel = {
    not_required: "No extra approval needed",
    pending_approval: "Waiting for approval",
    approved: "Approved",
    rejected: "Declined",
  }[trust.approval_status];

  return (
    <div className="mt-3 pt-2.5 border-t border-[#EFECE6] dark:border-[#2A2926] text-[11px] text-[#78716C] dark:text-[#A8A29E]">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
          <span>
            {trust.pii_redacted_count > 0 ? (
              <span className="inline-flex items-center rounded-md bg-[#FDF0E6] dark:bg-[#3A2818] text-[#9A4D12] dark:text-[#FDBA74] px-2 py-0.5 font-medium">
                Privacy: {trust.pii_redacted_count} personal detail{trust.pii_redacted_count === 1 ? "" : "s"} hidden
              </span>
            ) : (
              <span className="inline-flex items-center rounded-md bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7] px-2 py-0.5 font-medium">
                Privacy checked
              </span>
            )}
          </span>
          <span>Role: {trust.role}</span>
          <span>&bull;</span>
          <span>{approvalLabel}</span>
        </div>

        <button
          type="button"
          onClick={() => setShowDetails((v) => !v)}
          className="inline-flex items-center gap-1 font-medium text-[#57534E] dark:text-[#A8A29E] hover:text-[#1F1D1A] dark:hover:text-white"
        >
          Details
          {showDetails ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
        </button>
      </div>

      {showDetails && (
        <div className="mt-2.5 rounded-xl bg-[#FAF8F5] dark:bg-[#141413] border border-[#E6E0D8] dark:border-[#2A2926] p-3 space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span>
              Speed: {trust.latency_ms.toFixed(1)} ms &bull; Est. AI cost: ${trust.estimated_cost_usd.toFixed(5)}
            </span>
            <Link href="/audit" className="font-mono text-[#1F6E58] dark:text-[#6EE7B7] hover:underline">
              Receipt {trust.audit_id} ({trust.chain_hash.slice(0, 8)}…)
            </Link>
          </div>
          {trust.pii_entities.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              <span>Hidden fields:</span>
              {trust.pii_entities.map((ent) => (
                <span key={ent} className="rounded bg-[#FDF0E6] text-[#9A4D12] px-1.5 py-0.5 font-mono text-[10px]">
                  {ent}
                </span>
              ))}
            </div>
          )}
          <div className="font-mono text-[11px] text-[#57534E] dark:text-[#A8A29E] break-words">
            {trust.redacted_input}
          </div>
        </div>
      )}
    </div>
  );
}
