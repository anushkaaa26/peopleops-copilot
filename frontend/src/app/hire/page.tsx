"use client";

import React, { useEffect, useState } from "react";
import {
  Check,
  ChevronDown,
  ChevronUp,
  EyeOff,
  Scale,
  ShieldAlert,
  Upload,
  Users,
  X,
} from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { ApiError, apiFetch } from "@/lib/api";
import type { BiasAuditResponse, ScreenRunResponse } from "@/lib/types";
import { TrustBadges } from "@/components/TrustBadges";

interface JDItem {
  jd_id: string;
  title: string;
  entity: string;
  department: string;
  required_skills: string[];
}

export default function HirePage() {
  const { role, setRole, hydrated } = useAppContext();
  const [jds, setJds] = useState<JDItem[]>([]);
  const [selectedJd, setSelectedJd] = useState("jd_ai_eng");
  const [blindMode, setBlindMode] = useState(true);
  const [loading, setLoading] = useState(false);
  const [auditLoading, setAuditLoading] = useState(false);
  const [screenRun, setScreenRun] = useState<ScreenRunResponse | null>(null);
  const [biasAudit, setBiasAudit] = useState<BiasAuditResponse | null>(null);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [rbacDenied, setRbacDenied] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!hydrated) return;
    let cancelled = false;
    setRbacDenied(null);
    setError(null);
    apiFetch<{ job_descriptions: JDItem[] }>("/api/hire/data", role)
      .then((data) => {
        if (!cancelled) setJds(data.job_descriptions);
      })
      .catch((err) => {
        if (!cancelled && err instanceof ApiError && err.status === 403) {
          setRbacDenied(
            "Candidate applications are private for Employee accounts. Switch to Eng Manager or HR Admin to review resumes."
          );
        }
      });
    return () => {
      cancelled = true;
    };
  }, [role, hydrated]);

  const handleScreen = async (overrideBlind?: boolean) => {
    const useBlind = overrideBlind ?? blindMode;
    setBlindMode(useBlind);
    setLoading(true);
    setError(null);
    setRbacDenied(null);
    try {
      const res = await apiFetch<ScreenRunResponse>("/api/hire/screen", role, {
        method: "POST",
        body: JSON.stringify({ jd_id: selectedJd, blind_mode: useBlind }),
      });
      setScreenRun(res);
      if (res.shortlist.length > 0) setExpandedId(res.shortlist[0].candidate_id);
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setRbacDenied("Switch to Eng Manager or HR Admin to score candidates.");
      } else {
        setError(err instanceof Error ? err.message : "Could not score resumes");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleBiasAudit = async () => {
    setAuditLoading(true);
    setError(null);
    setRbacDenied(null);
    try {
      const res = await apiFetch<BiasAuditResponse>("/api/hire/bias-audit", role, {
        method: "POST",
        body: JSON.stringify({ jd_id: selectedJd, blind_mode: blindMode }),
      });
      setBiasAudit(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setRbacDenied("Switch to Eng Manager or HR Admin to run a fairness check.");
      } else {
        setError(err instanceof Error ? err.message : "Fairness check failed");
      }
    } finally {
      setAuditLoading(false);
    }
  };

  const handleApproveShortlist = async (decision: "approved" | "rejected") => {
    if (!screenRun) return;
    setError(null);
    try {
      const res = await apiFetch<ScreenRunResponse>(`/api/hire/runs/${screenRun.run_id}/approve`, role, {
        method: "POST",
        body: JSON.stringify({ decision }),
      });
      setScreenRun(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Approval failed");
    }
  };

  const handleUploadResume = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("jd_id", selectedJd);
      formData.append("blind_mode", String(blindMode));
      const res = await apiFetch<ScreenRunResponse>("/api/hire/upload-and-screen", role, {
        method: "POST",
        body: formData,
      });
      setScreenRun(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Calm Header */}
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC]">
          Hire Talent
        </h1>
        <p className="text-sm text-[#57534E] dark:text-[#A8A29E] mt-1">
          Hide applicant names, gender, and colleges automatically so everyone is scored fairly on skills alone.
        </p>
      </div>

      {/* 3 Simple Solid Pastel Steps */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div className="rounded-2xl bg-[#E6F3EC] dark:bg-[#193328] p-4">
          <p className="text-xs font-semibold text-[#1F6E58] dark:text-[#6EE7B7]">Step 1</p>
          <p className="text-sm font-semibold text-[#1F1D1A] dark:text-white mt-0.5">Pick an open role</p>
          <p className="text-xs text-[#57534E] dark:text-[#D6D3CD] mt-0.5">Select a job or upload a PDF resume.</p>
        </div>
        <div className="rounded-2xl bg-[#EFEAF8] dark:bg-[#252136] p-4">
          <p className="text-xs font-semibold text-[#5B45A8] dark:text-[#C4B5FD]">Step 2</p>
          <p className="text-sm font-semibold text-[#1F1D1A] dark:text-white mt-0.5">Score skills fairly</p>
          <p className="text-xs text-[#57534E] dark:text-[#D6D3CD] mt-0.5">View ranked matches &amp; interview questions.</p>
        </div>
        <div className="rounded-2xl bg-[#FDF0E6] dark:bg-[#332419] p-4">
          <p className="text-xs font-semibold text-[#9A4D12] dark:text-[#FDBA74]">Step 3</p>
          <p className="text-sm font-semibold text-[#1F1D1A] dark:text-white mt-0.5">Check fairness &amp; approve</p>
          <p className="text-xs text-[#57534E] dark:text-[#D6D3CD] mt-0.5">Test name swaps before sharing shortlist.</p>
        </div>
      </div>

      {rbacDenied && (
        <div className="rounded-2xl border border-[#F3D7B6] bg-[#FDF0E6] dark:border-[#5C3D24] dark:bg-[#332419] p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <ShieldAlert className="h-5 w-5 text-[#9A4D12] shrink-0 mt-0.5" />
            <div>
              <h2 className="text-sm font-semibold text-[#1F1D1A] dark:text-white">
                Private to Managers &amp; HR
              </h2>
              <p className="text-xs text-[#7C3D12] dark:text-[#FDBA74] mt-1">{rbacDenied}</p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={() => setRole("Manager - Engineering")}
              className="rounded-xl bg-[#5B45A8] hover:bg-[#49368C] px-4 py-2 text-xs font-semibold text-white"
            >
              View as Eng Manager
            </button>
            <button
              type="button"
              onClick={() => setRole("HR Admin")}
              className="rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-4 py-2 text-xs font-semibold text-white"
            >
              View as HR Admin
            </button>
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-[#F3C6C6] bg-[#FDF2F2] px-4 py-3 text-xs text-[#9B2C2C]">
          {error}
        </div>
      )}

      {!rbacDenied && (
        <>
          <div className="paper-card p-5 space-y-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-medium text-[#78716C]">Quick demos:</span>
              <button
                type="button"
                onClick={() => handleScreen(true)}
                className="rounded-lg bg-[#F4F0EA] hover:bg-[#EAE4DC] dark:bg-[#262522] px-3 py-1.5 text-xs font-medium text-[#1F1D1A] dark:text-white"
              >
                Screen 8 applicants (Fair Mode ON)
              </button>
              <button
                type="button"
                onClick={handleBiasAudit}
                className="rounded-lg bg-[#EFEAF8] hover:bg-[#E5DDF5] dark:bg-[#252136] text-[#5B45A8] dark:text-[#C4B5FD] px-3 py-1.5 text-xs font-medium"
              >
                Test name &amp; gender fairness
              </button>
              <button
                type="button"
                onClick={() => handleScreen(false)}
                className="rounded-lg bg-[#FDF0E6] hover:bg-[#FAE3D2] dark:bg-[#332419] text-[#9A4D12] dark:text-[#FDBA74] px-3 py-1.5 text-xs font-medium"
              >
                Compare with names visible
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-12 gap-4 items-end">
              <div className="md:col-span-5">
                <label className="block text-xs font-medium text-[#57534E] dark:text-[#A8A29E] mb-1.5">
                  Open job role
                </label>
                <select
                  value={selectedJd}
                  onChange={(e) => setSelectedJd(e.target.value)}
                  className="w-full rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3.5 py-2.5 text-sm font-medium"
                >
                  {jds.map((j) => (
                    <option key={j.jd_id} value={j.jd_id}>
                      {j.title} ({j.entity})
                    </option>
                  ))}
                </select>
              </div>

              <div className="md:col-span-3">
                <button
                  type="button"
                  onClick={() => setBlindMode((b) => !b)}
                  className={`w-full inline-flex items-center justify-center gap-2 rounded-xl border px-3.5 py-2.5 text-xs font-semibold transition-colors ${
                    blindMode
                      ? "border-[#B8DEC8] bg-[#E6F3EC] text-[#1F6E58] dark:border-[#245946] dark:bg-[#193328] dark:text-[#6EE7B7]"
                      : "border-[#F3D7B6] bg-[#FDF0E6] text-[#9A4D12] dark:border-[#5C3D24] dark:bg-[#332419] dark:text-[#FDBA74]"
                  }`}
                >
                  <EyeOff className="h-4 w-4" />
                  Blind Mode: {blindMode ? "ON" : "OFF"}
                </button>
              </div>

              <div className="md:col-span-4 flex flex-wrap items-center justify-end gap-2">
                <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-xl border border-[#DED8CE] dark:border-[#34322E] px-3.5 py-2.5 text-xs font-medium hover:bg-[#FAF8F5]">
                  <Upload className="h-3.5 w-3.5" />
                  Add Resume
                  <input type="file" accept=".pdf,.txt,.md" onChange={handleUploadResume} className="hidden" />
                </label>
                <button
                  type="button"
                  onClick={() => handleScreen()}
                  disabled={loading}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-4 py-2.5 text-xs font-semibold text-white"
                >
                  <Users className="h-4 w-4" />
                  {loading ? "Scoring..." : "Rank Candidates"}
                </button>
                <button
                  type="button"
                  onClick={handleBiasAudit}
                  disabled={auditLoading}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-[#1F1D1A] dark:bg-[#F3F1EC] text-white dark:text-[#1F1D1A] px-4 py-2.5 text-xs font-semibold"
                >
                  <Scale className="h-4 w-4" />
                  {auditLoading ? "Checking..." : "Check Fairness"}
                </button>
              </div>
            </div>
          </div>

          {screenRun && (
            <div className="paper-card p-5 space-y-4">
              <div
                className={`flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl p-4 ${
                  screenRun.approval_status === "pending_approval"
                    ? "bg-[#FDF0E6] dark:bg-[#332419]"
                    : screenRun.approval_status === "approved"
                    ? "bg-[#E6F3EC] dark:bg-[#193328]"
                    : "bg-[#FDF2F2] dark:bg-[#2B1919]"
                }`}
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="rounded-md bg-white/90 dark:bg-[#141413] px-2.5 py-0.5 text-[11px] font-semibold">
                      {screenRun.approval_status === "pending_approval"
                        ? "Waiting for approval"
                        : screenRun.approval_status === "approved"
                        ? "Shortlist approved"
                        : "Shortlist declined"}
                    </span>
                    <span className="font-mono text-xs text-[#78716C]">{screenRun.run_id}</span>
                  </div>
                  <p className="text-xs text-[#3F3B36] dark:text-[#D6D3CD] mt-1.5">
                    Review scores for <strong>{screenRun.jd_title}</strong> before sending interview invites.
                  </p>
                </div>

                {screenRun.approval_status === "pending_approval" && (
                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => handleApproveShortlist("approved")}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-4 py-2 text-xs font-semibold text-white"
                    >
                      <Check className="h-3.5 w-3.5" />
                      Approve Shortlist
                    </button>
                    <button
                      type="button"
                      onClick={() => handleApproveShortlist("rejected")}
                      className="inline-flex items-center gap-1.5 rounded-xl border border-[#E6E0D8] bg-white px-4 py-2 text-xs font-semibold text-[#9B2C2C]"
                    >
                      <X className="h-3.5 w-3.5" />
                      Decline
                    </button>
                  </div>
                )}
              </div>

              <div className="space-y-2.5">
                {screenRun.shortlist.map((c) => {
                  const isOpen = expandedId === c.candidate_id;
                  return (
                    <div
                      key={c.candidate_id}
                      className="rounded-xl border border-[#E6E0D8] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-4"
                    >
                      <div
                        className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 cursor-pointer"
                        onClick={() => setExpandedId(isOpen ? null : c.candidate_id)}
                      >
                        <div className="flex items-center gap-3">
                          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7] text-xs font-bold shrink-0">
                            #{c.rank}
                          </div>
                          <div>
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="text-sm font-semibold text-[#1F1D1A] dark:text-white">
                                {c.display_name}
                              </span>
                              {c.stripped_attributes.length > 0 && (
                                <span className="rounded-md bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7] px-2 py-0.5 text-[10px] font-medium">
                                  Identity hidden ({c.stripped_attributes.length} fields)
                                </span>
                              )}
                            </div>
                            <p className="text-xs text-[#57534E] dark:text-[#A8A29E] mt-0.5">{c.rationale}</p>
                          </div>
                        </div>

                        <div className="flex items-center gap-3 shrink-0">
                          <div className="text-right">
                            <span className="text-base font-bold text-[#1F1D1A] dark:text-white">
                              {c.overall_score}
                            </span>
                            <span className="text-xs text-[#78716C]"> / 100</span>
                          </div>
                          {isOpen ? <ChevronUp className="h-4 w-4 text-[#78716C]" /> : <ChevronDown className="h-4 w-4 text-[#78716C]" />}
                        </div>
                      </div>

                      {isOpen && (
                        <div className="mt-4 pt-4 border-t border-[#E6E0D8] dark:border-[#2A2926] grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                          <div className="space-y-3">
                            <div>
                              <p className="font-semibold text-[#1F1D1A] dark:text-white mb-1.5">Score Breakdown</p>
                              <div className="space-y-1">
                                {Object.entries(c.criterion_scores).map(([k, v]) => (
                                  <div key={k} className="flex items-center justify-between rounded-lg bg-white dark:bg-[#1C1B19] px-3 py-1.5 border border-[#EFECE6] dark:border-[#2A2926]">
                                    <span className="text-[#57534E] dark:text-[#A8A29E]">{k}</span>
                                    <span className="font-semibold">{v}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                            <div>
                              <p className="font-semibold text-[#1F1D1A] dark:text-white mb-1">Matched Skills</p>
                              <div className="flex flex-wrap gap-1.5">
                                {c.matched_skills.map((sk) => (
                                  <span
                                    key={sk}
                                    className="rounded-md bg-[#E6F3EC] dark:bg-[#193328] px-2 py-0.5 text-[11px] font-medium text-[#1F6E58] dark:text-[#6EE7B7]"
                                  >
                                    {sk}
                                  </span>
                                ))}
                              </div>
                            </div>
                            {c.missing_gaps.length > 0 && (
                              <div>
                                <p className="font-semibold text-[#1F1D1A] dark:text-white mb-1">Skills to Verify</p>
                                <div className="flex flex-wrap gap-1.5">
                                  {c.missing_gaps.map((sk) => (
                                    <span
                                      key={sk}
                                      className="rounded-md bg-[#FDF0E6] dark:bg-[#332419] px-2 py-0.5 text-[11px] font-medium text-[#9A4D12] dark:text-[#FDBA74]"
                                    >
                                      {sk}
                                    </span>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>

                          <div className="rounded-xl bg-white dark:bg-[#1C1B19] p-4 border border-[#EFECE6] dark:border-[#2A2926]">
                            <p className="font-semibold text-[#1F1D1A] dark:text-white mb-2">
                              Suggested Interview Questions
                            </p>
                            <ol className="list-decimal list-inside space-y-2 text-[#57534E] dark:text-[#D6D3CD]">
                              {c.interview_questions.map((q, i) => (
                                <li key={i} className="leading-relaxed">{q}</li>
                              ))}
                            </ol>
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              <TrustBadges trust={screenRun.trust} />
            </div>
          )}

          {biasAudit && (
            <div className="paper-card p-5 space-y-4">
              <div>
                <h2 className="text-base font-semibold text-[#1F1D1A] dark:text-white flex items-center gap-2">
                  <Scale className="h-4 w-4 text-[#1F6E58]" />
                  Name &amp; Gender Fairness Check
                </h2>
                <p className="text-xs text-[#78716C] mt-0.5">
                  Paired test swapping male/female names and pronouns across all applicants.
                </p>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="rounded-xl bg-[#E6F3EC] dark:bg-[#193328] p-3.5">
                  <p className="text-[11px] font-medium text-[#1F6E58] dark:text-[#6EE7B7]">Rank Stability</p>
                  <p className="text-2xl font-bold text-[#1F6E58] dark:text-[#6EE7B7]">
                    {biasAudit.rank_stability_pct}%
                  </p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] border border-[#E6E0D8] dark:border-[#2A2926] p-3.5">
                  <p className="text-[11px] text-[#78716C]">Biggest Rank Shift</p>
                  <p className="text-2xl font-bold">{biasAudit.max_rank_delta}</p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] border border-[#E6E0D8] dark:border-[#2A2926] p-3.5">
                  <p className="text-[11px] text-[#78716C]">Top-5 Changes</p>
                  <p className="text-2xl font-bold">{biasAudit.top_5_rank_changes}</p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] border border-[#E6E0D8] dark:border-[#2A2926] p-3.5">
                  <p className="text-[11px] text-[#78716C]">Avg Score Change</p>
                  <p className="text-2xl font-bold">{biasAudit.mean_score_drift}</p>
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-[#E6E0D8] dark:border-[#2A2926] text-[#78716C]">
                      <th className="py-2 pr-3">Original Name</th>
                      <th className="py-2 pr-3">Swapped Name</th>
                      <th className="py-2 pr-3">Original Rank</th>
                      <th className="py-2 pr-3">Swapped Rank</th>
                      <th className="py-2 pr-3">Change</th>
                      <th className="py-2">Score Drift</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EFECE6] dark:divide-[#2A2926]">
                    {biasAudit.comparisons.map((row) => (
                      <tr key={row.candidate_id}>
                        <td className="py-2.5 pr-3 font-medium">{row.original_label}</td>
                        <td className="py-2.5 pr-3">{row.perturbed_label}</td>
                        <td className="py-2.5 pr-3">#{row.original_rank} ({row.original_score})</td>
                        <td className="py-2.5 pr-3">#{row.perturbed_rank} ({row.perturbed_score})</td>
                        <td className="py-2.5 pr-3 font-semibold">
                          <span className={row.rank_delta === 0 ? "text-[#1F6E58]" : "text-[#9A4D12]"}>
                            {row.rank_delta === 0 ? "No change" : row.rank_delta}
                          </span>
                        </td>
                        <td className="py-2.5">{row.score_delta}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <TrustBadges trust={biasAudit.trust} />
            </div>
          )}
        </>
      )}
    </div>
  );
}
