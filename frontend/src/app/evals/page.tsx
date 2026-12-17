"use client";

import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Activity, CheckCircle2, Play, Scale, ShieldCheck } from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { apiFetch } from "@/lib/api";
import type { EvalResults } from "@/lib/types";

export default function EvalsPage() {
  const { role, dark } = useAppContext();
  const [data, setData] = useState<EvalResults | null>(null);
  const [running, setRunning] = useState(false);

  const loadEvals = async () => {
    const res = await apiFetch<EvalResults>("/api/evals/results", role);
    setData(res);
  };

  useEffect(() => {
    loadEvals().catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role]);

  const handleRerun = async () => {
    setRunning(true);
    try {
      const res = await apiFetch<EvalResults>("/api/evals/run", role, { method: "POST" });
      setData(res);
    } finally {
      setRunning(false);
    }
  };

  const gridStroke = dark ? "#2A2926" : "#EFECE6";
  const axisTick = dark ? "#A8A29E" : "#57534E";

  const shortLabel = (mod: string) => {
    if (mod.startsWith("Ask HR")) return "Ask HR";
    if (mod.startsWith("Hire")) return "Hire";
    if (mod.startsWith("Onboard")) return "Onboard";
    if (mod.startsWith("Ask the Data")) return "Insights";
    return mod;
  };

  const chartModules = data
    ? data.system_performance.modules.map((m) => ({
        ...m,
        short_module: shortLabel(m.module),
      }))
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC]">
            Quality Checks
          </h1>
          <p className="text-sm text-[#57534E] dark:text-[#A8A29E] mt-1">
            Live accuracy, fairness, and privacy test scores across all tools.
          </p>
        </div>

        <button
          type="button"
          onClick={handleRerun}
          disabled={running}
          className="inline-flex items-center gap-2 rounded-xl bg-[#1F6E58] hover:bg-[#185947] disabled:opacity-60 px-4 py-2 text-xs font-semibold text-white shrink-0"
        >
          <Play className="h-3.5 w-3.5" />
          {running ? "Running All Tests..." : "Re-run Quality Tests"}
        </button>
      </div>

      {!data ? (
        <div className="paper-card p-8 text-center text-sm text-[#78716C]">
          Loading quality report...
        </div>
      ) : (
        <>
          <p className="text-xs text-[#78716C]">
            Last tested: <strong>{new Date(data.generated_at).toLocaleString()}</strong> &bull; {data.company}
          </p>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            <div className="paper-card p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-[#1F6E58]" />
                  Ask HR ({data.ask_hr.total_questions} Qs)
                </h2>
                <span className="text-[11px] text-[#78716C]">40 real + 10 traps</span>
              </div>
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-xl bg-[#E6F3EC] dark:bg-[#193328] p-3.5">
                  <p className="text-[#1F6E58] dark:text-[#6EE7B7]">Right Answers</p>
                  <p className="text-2xl font-bold text-[#1F1D1A] dark:text-white">{data.ask_hr.answer_accuracy_pct}%</p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <p className="text-[#78716C]">Exact Sources</p>
                  <p className="text-2xl font-bold">{data.ask_hr.citation_accuracy_pct}%</p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <p className="text-[#78716C]">Trap Refusal</p>
                  <p className="text-2xl font-bold">{data.ask_hr.correct_refusal_rate_pct}%</p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <p className="text-[#78716C]">Made-Up Answers</p>
                  <p className="text-2xl font-bold">{data.ask_hr.hallucination_count}</p>
                </div>
              </div>
            </div>

            <div className="paper-card p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <Scale className="h-4 w-4 text-[#5B45A8]" />
                  Fair Hiring Check
                </h2>
                <span className="text-[11px] text-[#78716C]">{data.screener_bias.candidates_tested} name swaps</span>
              </div>
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-xl bg-[#EFEAF8] dark:bg-[#252136] p-3.5">
                  <p className="text-[#5B45A8] dark:text-[#C4B5FD]">Blind Stability</p>
                  <p className="text-2xl font-bold text-[#1F1D1A] dark:text-white">
                    {data.screener_bias.blind_mode.rank_stability_pct}%
                  </p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <p className="text-[#78716C]">Top-5 Changes</p>
                  <p className="text-2xl font-bold">{data.screener_bias.blind_mode.top_5_rank_changes}</p>
                </div>
                <div className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <p className="text-[#78716C]">Blind Drift</p>
                  <p className="text-2xl font-bold">{data.screener_bias.blind_mode.mean_score_drift}</p>
                </div>
                <div className="rounded-xl bg-[#FDF0E6] dark:bg-[#332419] p-3.5">
                  <p className="text-[#9A4D12] dark:text-[#FDBA74]">Unblinded Drift</p>
                  <p className="text-2xl font-bold text-[#1F1D1A] dark:text-white">
                    {data.screener_bias.unblinded_baseline.mean_score_drift}
                  </p>
                </div>
              </div>
            </div>

            <div className="paper-card p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-[#1E6091]" />
                  Data Privacy Guard
                </h2>
                <span className="text-[11px] text-[#78716C]">
                  {data.people_analytics.gold_queries_count} safe + {data.people_analytics.adversarial_prompts_count} attacks
                </span>
              </div>
              <div className="grid grid-cols-1 gap-2.5 text-xs">
                <div className="flex items-center justify-between rounded-xl bg-[#E6F1FA] dark:bg-[#1B2B3A] p-3.5">
                  <span className="text-[#1E6091] dark:text-[#93C5FD] font-medium">Questions Answered Correctly</span>
                  <span className="text-lg font-bold">{data.people_analytics.execution_accuracy_pct}%</span>
                </div>
                <div className="flex items-center justify-between rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <span className="text-[#57534E] dark:text-[#A8A29E]">Unsafe Requests Blocked</span>
                  <span className="text-lg font-bold">{data.people_analytics.sql_safety_block_rate_pct}%</span>
                </div>
                <div className="flex items-center justify-between rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                  <span className="text-[#57534E] dark:text-[#A8A29E]">Team-Only Scope Accuracy</span>
                  <span className="text-lg font-bold">{data.people_analytics.row_level_scope_accuracy_pct}%</span>
                </div>
              </div>
            </div>
          </div>

          <div className="paper-card p-5 space-y-4">
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <Activity className="h-4 w-4 text-[#1F6E58]" />
              Speed &amp; Cost Across Tools
            </h2>
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
              <div className="lg:col-span-6 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartModules}>
                    <CartesianGrid strokeDasharray="3 3" stroke={gridStroke} />
                    <XAxis dataKey="short_module" interval={0} tick={{ fill: axisTick, fontSize: 11 }} />
                    <YAxis tick={{ fill: axisTick, fontSize: 11 }} unit=" ms" />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="median_latency_ms" name="Typical Speed (ms)" fill="#1F6E58" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="p95_latency_ms" name="Slowest 5% (ms)" fill="#5B45A8" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="lg:col-span-6 overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-[#E6E0D8] dark:border-[#2A2926] text-[#78716C]">
                      <th className="py-2 pr-3">Tool</th>
                      <th className="py-2 pr-3">Typical Speed</th>
                      <th className="py-2 pr-3">P95 Speed</th>
                      <th className="py-2">Est. Cost / Use</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EFECE6] dark:divide-[#2A2926]">
                    {data.system_performance.modules.map((m) => (
                      <tr key={m.module}>
                        <td className="py-2.5 pr-3 font-medium">{m.module}</td>
                        <td className="py-2.5 pr-3 font-mono">{m.median_latency_ms} ms</td>
                        <td className="py-2.5 pr-3 font-mono">{m.p95_latency_ms} ms</td>
                        <td className="py-2.5 font-mono">${m.avg_cost_usd.toFixed(6)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
