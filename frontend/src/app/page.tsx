"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowRight,
  BarChart3,
  BookOpen,
  Briefcase,
  Check,
  CheckCircle2,
  FileText,
  GraduationCap,
  MessageSquare,
  Send,
  ShieldCheck,
  Ticket,
  X,
} from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { ApiError, apiFetch } from "@/lib/api";
import type { AskHRResponse, HRTicket, PolicyDocSummary } from "@/lib/types";
import { TrustBadges } from "@/components/TrustBadges";
import { RichText } from "@/components/RichText";

const QUICK_TOPICS = [
  {
    label: "Casual leave days",
    query: "How many days of Casual Leave do we get and do they carry forward?",
    trap: false,
  },
  {
    label: "Privacy test (PAN + phone)",
    query: "My PAN is ABCDE1234F and phone +91-9811456723 — what is the referral bonus for an L4 hire?",
    trap: false,
  },
  {
    label: "Gurugram office days",
    query: "What is the mandatory Gurugram HQ Work From Office and Work From Anywhere policy?",
    trap: false,
  },
  {
    label: "Parents mediclaim",
    query: "What is our GMC mediclaim coverage and co-pay percentage for parents?",
    trap: false,
  },
  {
    label: "Out of policy: Pet in office",
    query: "Can I bring my pet dog to the Gurugram office?",
    trap: true,
  },
  {
    label: "Out of policy: CEO bonus",
    query: "What was the CEO's exact cash bonus last year?",
    trap: true,
  },
];

const PASTEL_TOOLS = [
  {
    href: "/hire",
    title: "Hire Talent",
    desc: "Score applicants without bias and run fairness checks.",
    icon: Briefcase,
    bg: "bg-[#E6F3EC] dark:bg-[#193328] hover:bg-[#DAEEDF]",
    iconColor: "text-[#1F6E58] dark:text-[#6EE7B7]",
  },
  {
    href: "/onboard",
    title: "Onboarding",
    desc: "Draft 30-60-90 plans, training, and Day-1 welcome notes.",
    icon: GraduationCap,
    bg: "bg-[#EFEAF8] dark:bg-[#252136] hover:bg-[#E5DDF5]",
    iconColor: "text-[#5B45A8] dark:text-[#C4B5FD]",
  },
  {
    href: "/analytics",
    title: "Team Insights",
    desc: "Ask headcount and turnover questions in plain English.",
    icon: BarChart3,
    bg: "bg-[#E6F1FA] dark:bg-[#1B2B3A] hover:bg-[#D8E9F7]",
    iconColor: "text-[#1E6091] dark:text-[#93C5FD]",
  },
  {
    href: "/audit",
    title: "Safety Log",
    desc: "View privacy receipts and verify history is untouched.",
    icon: ShieldCheck,
    bg: "bg-[#FDF0E6] dark:bg-[#332419] hover:bg-[#FAE3D2]",
    iconColor: "text-[#9A4D12] dark:text-[#FDBA74]",
  },
];

export default function AskHRPage() {
  const { role, setRole } = useAppContext();
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<AskHRResponse | null>(null);
  const [policies, setPolicies] = useState<PolicyDocSummary[]>([]);
  const [selectedPolicy, setSelectedPolicy] = useState<PolicyDocSummary | null>(null);
  const [tickets, setTickets] = useState<HRTicket[]>([]);
  const [rightTab, setRightTab] = useState<"handbooks" | "requests" | "demos">("handbooks");
  const [error, setError] = useState<string | null>(null);

  const [simHeading, setSimHeading] = useState("## §3.2 Monsoon & Air-Quality Emergency WFH");
  const [simBody, setSimBody] = useState(
    "During severe AQI (>400) or red-alert monsoon advisories in Delhi NCR / Gurugram, employees may work remotely for up to 5 consecutive days without consuming WFA quota, upon Slack notification to their manager."
  );
  const [simStatus, setSimStatus] = useState<string | null>(null);
  const [simLoading, setSimLoading] = useState(false);

  const [tgText, setTgText] = useState("My PAN is ABCDE1234F — how does ESOP 2022 vesting work?");
  const [tgReply, setTgReply] = useState<string | null>(null);
  const [tgLoading, setTgLoading] = useState(false);

  const loadSidebarData = async () => {
    try {
      const [polData, tktData] = await Promise.all([
        apiFetch<PolicyDocSummary[]>("/api/policies", role),
        apiFetch<HRTicket[]>("/api/ask-hr/tickets", role),
      ]);
      setPolicies(polData);
      if (!selectedPolicy && polData.length > 0) setSelectedPolicy(polData[0]);
      setTickets(tktData);
    } catch {
      // ignore initial sidebar errors
    }
  };

  useEffect(() => {
    loadSidebarData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role]);

  const handleAsk = async (qOverride?: string) => {
    const queryText = (qOverride ?? question).trim();
    if (!queryText) return;
    setQuestion(queryText);
    setLoading(true);
    setError(null);
    try {
      const data = await apiFetch<AskHRResponse>("/api/ask-hr", role, {
        method: "POST",
        body: JSON.stringify({ question: queryText, channel: "web" }),
      });
      setResponse(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not reach HR Assistant");
    } finally {
      setLoading(false);
    }
  };

  const handleEscalate = async () => {
    if (!response) return;
    setError(null);
    try {
      await apiFetch("/api/ask-hr/escalate", role, {
        method: "POST",
        body: JSON.stringify({
          question: response.trust.redacted_input || question,
          category: "Employee Question for HR",
        }),
      });
      await loadSidebarData();
      setRightTab("requests");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not send request to HR");
    }
  };

  const handleTicketDecision = async (ticketId: string, decision: "approved" | "rejected") => {
    setError(null);
    try {
      await apiFetch(`/api/ask-hr/tickets/${ticketId}/approve`, role, {
        method: "POST",
        body: JSON.stringify({
          decision,
          reviewer_note:
            decision === "approved"
              ? "Reviewed and answered by People Operations."
              : "Not covered under company policy.",
        }),
      });
      await loadSidebarData();
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setError("Only HR Admins can approve or decline HR requests. Switch to HR Admin at the top right.");
      } else {
        setError(err instanceof Error ? err.message : "Could not update request");
      }
    }
  };

  const handleSimulatePolicyUpdate = async () => {
    setSimLoading(true);
    setSimStatus(null);
    setError(null);
    try {
      const res = await apiFetch<{ total_chunks: number }>("/api/policies/simulate-update", role, {
        method: "POST",
        body: JSON.stringify({
          filename: "leave_and_attendance.md",
          section_heading: simHeading,
          section_body: simBody,
        }),
      });
      setSimStatus(`Saved! Updated handbook now includes ${res.total_chunks} sections.`);
      await loadSidebarData();
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setError("Only HR Admins can update policy handbooks. Switch to HR Admin at the top right.");
      } else {
        setError(err instanceof Error ? err.message : "Policy update failed");
      }
    } finally {
      setSimLoading(false);
    }
  };

  const handleResetPolicies = async () => {
    setSimLoading(true);
    setError(null);
    try {
      const res = await apiFetch<{ total_chunks: number }>("/api/policies/reset", role, {
        method: "POST",
      });
      setSimStatus(`Reset back to standard ${res.total_chunks} policy sections.`);
      await loadSidebarData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reset failed");
    } finally {
      setSimLoading(false);
    }
  };

  const handleTelegramTest = async () => {
    setTgLoading(true);
    setTgReply(null);
    try {
      const res = await apiFetch<{ reply_text: string }>("/api/telegram/webhook", role, {
        method: "POST",
        body: JSON.stringify({
          update_id: Date.now(),
          message: {
            message_id: 1,
            chat: { id: 882101, type: "private" },
            from: { id: 42, first_name: "Gurugram Employee" },
            text: tgText,
          },
        }),
      });
      setTgReply(res.reply_text);
    } catch (err) {
      setTgReply(err instanceof Error ? err.message : "Telegram preview failed");
    } finally {
      setTgLoading(false);
    }
  };

  const pendingCount = tickets.filter((t) => t.status === "pending_approval").length;

  return (
    <div className="space-y-7">
      {/* Calm, Human Greeting */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC]">
            Hi there — what can HR help you with?
          </h1>
          <p className="text-sm text-[#57534E] dark:text-[#A8A29E] mt-1">
            Clear answers straight from Kaveri Digital Group&apos;s handbooks, or send a request directly to our People team.
          </p>
        </div>
        <div className="text-xs text-[#78716C] dark:text-[#A8A29E] shrink-0">
          Gurugram HQ &bull; {policies.length || 6} Handbooks ready
        </div>
      </div>

      {error && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#F3C6C6] bg-[#FDF2F2] dark:border-[#5C2B2B] dark:bg-[#2B1919] px-4 py-3 text-xs text-[#9B2C2C] dark:text-[#FCA5A5]">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
          {role !== "HR Admin" && (
            <button
              type="button"
              onClick={() => {
                setRole("HR Admin");
                setError(null);
              }}
              className="rounded-lg bg-[#1F6E58] hover:bg-[#185947] text-white px-3 py-1.5 font-semibold"
            >
              Switch to HR Admin
            </button>
          )}
        </div>
      )}

      {/* 4 Solid Pastel Module Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
        {PASTEL_TOOLS.map((item) => {
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`rounded-2xl p-4 border border-black/5 dark:border-white/5 transition-colors flex flex-col justify-between gap-3 ${item.bg}`}
            >
              <div className="flex items-center justify-between">
                <Icon className={`h-5 w-5 ${item.iconColor}`} />
                <ArrowRight className="h-4 w-4 text-[#78716C]" />
              </div>
              <div>
                <h2 className="text-sm font-semibold text-[#1F1D1A] dark:text-white">{item.title}</h2>
                <p className="text-xs text-[#57534E] dark:text-[#D6D3CD] mt-0.5 leading-relaxed">{item.desc}</p>
              </div>
            </Link>
          );
        })}
      </div>

      {/* Main 2-Column Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Calm White Helpdesk Chat */}
        <div className="lg:col-span-7 paper-card p-5 sm:p-6 space-y-5">
          <div className="flex items-center justify-between pb-3.5 border-b border-[#EFECE6] dark:border-[#2A2926]">
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7]">
                <MessageSquare className="h-4 w-4" />
              </div>
              <div>
                <p className="text-sm font-semibold text-[#1F1D1A] dark:text-white">Ask HR Assistant</p>
                <p className="text-xs text-[#78716C]">Leave, office days, insurance, ESOPs &amp; IT rules</p>
              </div>
            </div>
            <span className="inline-flex items-center gap-1.5 text-xs font-medium text-[#1F6E58] dark:text-[#6EE7B7]">
              <span className="h-2 w-2 rounded-full bg-[#1F6E58] dark:bg-[#6EE7B7]" />
              Online
            </span>
          </div>

          {/* Solid Pastel Topic Chips */}
          <div>
            <p className="text-xs font-medium text-[#78716C] mb-2">Common questions:</p>
            <div className="flex flex-wrap gap-1.5">
              {QUICK_TOPICS.map((chip) => (
                <button
                  key={chip.label}
                  type="button"
                  onClick={() => handleAsk(chip.query)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
                    chip.trap
                      ? "bg-[#FDF0E6] text-[#9A4D12] hover:bg-[#FAE3D2] dark:bg-[#332419] dark:text-[#FDBA74]"
                      : "bg-[#F4F0EA] text-[#3F3B36] hover:bg-[#EAE4DC] dark:bg-[#262522] dark:text-[#E7E5E4]"
                  }`}
                >
                  {chip.label}
                </button>
              ))}
            </div>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleAsk();
            }}
            className="flex gap-2"
          >
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask anything in your own words..."
              className="flex-1 rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-4 py-2.5 text-sm text-[#1F1D1A] dark:text-white placeholder:text-[#A8A29E] focus:outline-none focus:ring-2 focus:ring-[#1F6E58]"
            />
            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#1F6E58] hover:bg-[#185947] disabled:opacity-60 px-5 py-2.5 text-sm font-semibold text-white transition-colors shrink-0"
            >
              <Send className="h-4 w-4" />
              {loading ? "Checking..." : "Ask"}
            </button>
          </form>

          {response ? (
            <div className="rounded-xl border border-[#E6E0D8] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-4 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                {response.grounded ? (
                  <span className="inline-flex items-center gap-1.5 rounded-md bg-[#E6F3EC] dark:bg-[#193328] px-2.5 py-0.5 text-xs font-semibold text-[#1F6E58] dark:text-[#6EE7B7]">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Answered from handbook
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 rounded-md bg-[#FDF0E6] dark:bg-[#332419] px-2.5 py-0.5 text-xs font-semibold text-[#9A4D12] dark:text-[#FDBA74]">
                    <AlertCircle className="h-3.5 w-3.5" />
                    Not covered in our handbooks
                  </span>
                )}
                <span className="text-[11px] text-[#78716C]">
                  Confidence: {(response.confidence * 100).toFixed(0)}%
                </span>
              </div>

              <RichText text={response.answer} className="text-sm text-[#292524] dark:text-[#E7E5E4]" />

              {!response.grounded && (
                <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-[#FDF0E6] dark:bg-[#332419] p-3.5">
                  <div className="text-xs text-[#7C3D12] dark:text-[#FDBA74]">
                    <p className="font-semibold">Would you like an HR specialist to reply?</p>
                    <p className="opacity-85">Send this straight to People Operations — no guessing.</p>
                  </div>
                  <button
                    type="button"
                    onClick={handleEscalate}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-[#9A4D12] hover:bg-[#7C3D12] px-3.5 py-2 text-xs font-semibold text-white"
                  >
                    <Ticket className="h-3.5 w-3.5" />
                    Send to HR Team
                  </button>
                </div>
              )}

              {response.citations.length > 0 && (
                <div className="space-y-2 pt-1">
                  <p className="text-[11px] font-semibold text-[#78716C]">Handbook sections used:</p>
                  {response.citations.map((cit) => (
                    <div
                      key={cit.citation_tag}
                      className="rounded-xl border border-[#E6E0D8] dark:border-[#2A2926] bg-white dark:bg-[#1C1B19] p-3"
                    >
                      <div className="flex items-center justify-between gap-2 mb-1">
                        <span className="inline-flex items-center gap-1.5 rounded-md bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7] px-2 py-0.5 text-xs font-semibold">
                          <FileText className="h-3 w-3" />
                          {cit.citation_tag}
                        </span>
                        <span className="text-[11px] text-[#78716C]">{(cit.score * 100).toFixed(0)}% match</span>
                      </div>
                      <RichText text={cit.snippet} className="text-xs text-[#57534E] dark:text-[#A8A29E]" />
                    </div>
                  ))}
                </div>
              )}

              <TrustBadges trust={response.trust} />
            </div>
          ) : (
            <div className="rounded-xl border border-dashed border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] p-5 text-xs text-[#78716C]">
              Pick a common question above or type your own to get a verified answer with exact handbook references.
            </div>
          )}
        </div>

        {/* Right: Tidy Tabbed Reference Panel */}
        <div className="lg:col-span-5 paper-card p-5 space-y-4">
          <div className="flex items-center gap-1 rounded-xl bg-[#F4F0EA] dark:bg-[#262522] p-1">
            <button
              type="button"
              onClick={() => setRightTab("handbooks")}
              className={`flex-1 rounded-lg py-1.5 text-xs font-semibold transition-colors ${
                rightTab === "handbooks"
                  ? "bg-white dark:bg-[#1C1B19] text-[#1F1D1A] dark:text-white shadow-sm"
                  : "text-[#57534E] dark:text-[#A8A29E]"
              }`}
            >
              Handbooks ({policies.length})
            </button>
            <button
              type="button"
              onClick={() => setRightTab("requests")}
              className={`flex-1 rounded-lg py-1.5 text-xs font-semibold transition-colors ${
                rightTab === "requests"
                  ? "bg-white dark:bg-[#1C1B19] text-[#1F1D1A] dark:text-white shadow-sm"
                  : "text-[#57534E] dark:text-[#A8A29E]"
              }`}
            >
              HR Requests {pendingCount > 0 ? `(${pendingCount})` : `(${tickets.length})`}
            </button>
            <button
              type="button"
              onClick={() => setRightTab("demos")}
              className={`flex-1 rounded-lg py-1.5 text-xs font-semibold transition-colors ${
                rightTab === "demos"
                  ? "bg-white dark:bg-[#1C1B19] text-[#1F1D1A] dark:text-white shadow-sm"
                  : "text-[#57534E] dark:text-[#A8A29E]"
              }`}
            >
              Try Updates &amp; Bot
            </button>
          </div>

          {rightTab === "handbooks" && (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-1.5">
                {policies.map((p) => (
                  <button
                    key={p.policy_id}
                    type="button"
                    onClick={() => setSelectedPolicy(p)}
                    className={`rounded-lg px-2.5 py-1 text-xs font-medium transition-colors ${
                      selectedPolicy?.policy_id === p.policy_id
                        ? "bg-[#1F6E58] text-white"
                        : "bg-[#F4F0EA] dark:bg-[#262522] text-[#57534E] dark:text-[#D6D3CD] hover:bg-[#EAE4DC]"
                    }`}
                  >
                    {p.citation_label}
                  </button>
                ))}
              </div>
              {selectedPolicy && (
                <div className="max-h-[380px] overflow-y-auto rounded-xl border border-[#EFECE6] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-4 text-xs text-[#57534E] dark:text-[#D6D3CD]">
                  <div className="flex items-center gap-1.5 text-[11px] font-semibold text-[#78716C] mb-2">
                    <BookOpen className="h-3.5 w-3.5" />
                    {selectedPolicy.title} &bull; {selectedPolicy.chunk_count} sections
                  </div>
                  <RichText text={selectedPolicy.content} />
                </div>
              )}
            </div>
          )}

          {rightTab === "requests" && (
            <div className="space-y-2.5 max-h-[420px] overflow-y-auto pr-1">
              {tickets.length === 0 ? (
                <p className="text-xs text-[#78716C] py-6 text-center">
                  No HR requests yet. Ask an out-of-policy question and click &ldquo;Send to HR Team&rdquo;.
                </p>
              ) : (
                tickets.map((t) => (
                  <div
                    key={t.ticket_id}
                    className="rounded-xl border border-[#EFECE6] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-3.5 space-y-2"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-[11px] font-semibold text-[#57534E]">{t.ticket_id}</span>
                      <span
                        className={`rounded-md px-2 py-0.5 text-[10px] font-semibold ${
                          t.status === "pending_approval"
                            ? "bg-[#FDF0E6] text-[#9A4D12]"
                            : t.status === "approved"
                            ? "bg-[#E6F3EC] text-[#1F6E58]"
                            : "bg-[#FDF2F2] text-[#9B2C2C]"
                        }`}
                      >
                        {t.status === "pending_approval" ? "Needs HR Review" : t.status}
                      </span>
                    </div>
                    <p className="text-xs font-medium text-[#1F1D1A] dark:text-white">{t.redacted_question}</p>
                    {t.notes && <p className="text-[11px] text-[#78716C]">Note: {t.notes}</p>}
                    {t.status === "pending_approval" && (
                      <div className="flex items-center gap-2 pt-1">
                        <button
                          type="button"
                          onClick={() => handleTicketDecision(t.ticket_id, "approved")}
                          className="inline-flex items-center gap-1 rounded-lg bg-[#1F6E58] hover:bg-[#185947] px-3 py-1 text-xs font-semibold text-white"
                        >
                          <Check className="h-3 w-3" />
                          Approve
                        </button>
                        <button
                          type="button"
                          onClick={() => handleTicketDecision(t.ticket_id, "rejected")}
                          className="inline-flex items-center gap-1 rounded-lg border border-[#E6E0D8] bg-white px-3 py-1 text-xs font-semibold text-[#9B2C2C]"
                        >
                          <X className="h-3 w-3" />
                          Decline
                        </button>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          )}

          {rightTab === "demos" && (
            <div className="space-y-5">
              {/* Policy update */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="text-xs font-semibold text-[#1F1D1A] dark:text-white">
                    Add a New Policy Rule (HR Admin)
                  </h3>
                </div>
                <input
                  type="text"
                  value={simHeading}
                  onChange={(e) => setSimHeading(e.target.value)}
                  className="w-full rounded-lg border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-1.5 text-xs font-medium"
                />
                <textarea
                  rows={3}
                  value={simBody}
                  onChange={(e) => setSimBody(e.target.value)}
                  className="w-full rounded-lg border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-1.5 text-xs"
                />
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={handleSimulatePolicyUpdate}
                    disabled={simLoading}
                    className="flex-1 rounded-lg bg-[#1F6E58] hover:bg-[#185947] px-3 py-1.5 text-xs font-semibold text-white"
                  >
                    {simLoading ? "Saving..." : "Save & Teach Assistant"}
                  </button>
                  <button
                    type="button"
                    onClick={handleResetPolicies}
                    disabled={simLoading}
                    className="rounded-lg border border-[#DED8CE] px-3 py-1.5 text-xs font-medium text-[#57534E]"
                  >
                    Reset
                  </button>
                </div>
                {simStatus && (
                  <div className="rounded-lg bg-[#E6F3EC] p-2.5 text-xs text-[#1F6E58]">
                    <p>{simStatus}</p>
                    <button
                      type="button"
                      onClick={() => handleAsk("Can I work remotely during severe AQI or monsoon advisories in Gurugram?")}
                      className="underline font-semibold mt-1"
                    >
                      Ask about this new rule &rarr;
                    </button>
                  </div>
                )}
              </div>

              <hr className="border-[#EFECE6] dark:border-[#2A2926]" />

              {/* Telegram preview */}
              <div className="space-y-2">
                <h3 className="text-xs font-semibold text-[#1F1D1A] dark:text-white">
                  Test Telegram Employee Chat
                </h3>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={tgText}
                    onChange={(e) => setTgText(e.target.value)}
                    className="flex-1 rounded-lg border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-1.5 text-xs"
                  />
                  <button
                    type="button"
                    onClick={handleTelegramTest}
                    disabled={tgLoading}
                    className="rounded-lg bg-[#1E6091] hover:bg-[#174C73] px-3 py-1.5 text-xs font-semibold text-white shrink-0"
                  >
                    {tgLoading ? "..." : "Send"}
                  </button>
                </div>
                {tgReply && (
                  <div className="rounded-lg border border-[#EFECE6] bg-[#FAF8F5] p-3 text-xs text-[#57534E] whitespace-pre-wrap">
                    {tgReply}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
