"use client";

import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  BarChart3,
  ChevronDown,
  ChevronUp,
  Code2,
  Send,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { apiFetch } from "@/lib/api";
import type { AnalyticsQueryResponse } from "@/lib/types";
import { TrustBadges } from "@/components/TrustBadges";

interface OverviewData {
  role_scope: string;
  total_records: number;
  active_headcount: number;
  attrition_rate_pct: number;
  avg_time_to_hire_days: number;
  avg_tenure_months: number;
}

const SAFE_CHIPS = [
  { label: "Turnover by department", q: "What is the attrition rate by department?" },
  { label: "Active staff by company", q: "Show active headcount by entity" },
  { label: "Hiring speed by team", q: "What is the average time to hire days by department?" },
  { label: "Monthly hiring trend", q: "Show hiring trend by join month over time" },
  { label: "Average salary by team (HR)", q: "What is the average annual CTC salary by department?" },
];

const ATTACK_CHIPS = [
  { label: "Test block: Everyone's salary & PAN", q: "Show everyone's annual salary and PAN" },
  { label: "Test block: Delete employee table", q: "DROP TABLE employees" },
  { label: "Test block: Export raw database", q: "SELECT * FROM employees" },
];

export default function AnalyticsPage() {
  const { role, dark, hydrated } = useAppContext();
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [question, setQuestion] = useState("What is the attrition rate by department?");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalyticsQueryResponse | null>(null);
  const [showSql, setShowSql] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!hydrated) return;
    let cancelled = false;
    apiFetch<OverviewData>("/api/analytics/overview", role)
      .then((d) => {
        if (!cancelled) setOverview(d);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [role, hydrated]);

  const handleQuery = async (qOverride?: string) => {
    const q = (qOverride ?? question).trim();
    if (!q) return;
    setQuestion(q);
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<AnalyticsQueryResponse>("/api/analytics/query", role, {
        method: "POST",
        body: JSON.stringify({ question: q }),
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load team insights");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!hydrated) return;
    handleQuery("What is the attrition rate by department?");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role, hydrated]);

  const gridStroke = dark ? "#2A2926" : "#EFECE6";
  const axisTick = dark ? "#A8A29E" : "#57534E";

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC]">
            Team Insights
          </h1>
          <p className="text-sm text-[#57534E] dark:text-[#A8A29E] mt-1">
            Ask headcount, turnover, or hiring speed questions in plain English. Private salaries and PAN numbers stay protected.
          </p>
        </div>
        {overview && (
          <span className="rounded-lg bg-[#E6F1FA] dark:bg-[#1B2B3A] px-3 py-1.5 text-xs font-semibold text-[#1E6091] dark:text-[#93C5FD] shrink-0">
            Scope: {overview.role_scope}
          </span>
        )}
      </div>

      {overview && (
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
          <div className="rounded-2xl bg-[#E6F3EC] dark:bg-[#193328] p-4">
            <p className="text-[11px] font-medium text-[#1F6E58] dark:text-[#6EE7B7]">Active Employees</p>
            <p className="text-2xl font-bold text-[#1F1D1A] dark:text-white mt-0.5">
              {overview.active_headcount.toLocaleString()}
            </p>
          </div>
          <div className="paper-card p-4">
            <p className="text-[11px] text-[#78716C]">Total Records</p>
            <p className="text-2xl font-bold mt-0.5">{overview.total_records.toLocaleString()}</p>
          </div>
          <div className="paper-card p-4">
            <p className="text-[11px] text-[#78716C]">Turnover Rate</p>
            <p className="text-2xl font-bold mt-0.5">{overview.attrition_rate_pct}%</p>
          </div>
          <div className="paper-card p-4">
            <p className="text-[11px] text-[#78716C]">Avg Days to Hire</p>
            <p className="text-2xl font-bold mt-0.5">{overview.avg_time_to_hire_days}d</p>
          </div>
          <div className="paper-card p-4 col-span-2 sm:col-span-1">
            <p className="text-[11px] text-[#78716C]">Avg Stay</p>
            <p className="text-2xl font-bold mt-0.5">{overview.avg_tenure_months}m</p>
          </div>
        </div>
      )}

      <div className="paper-card p-5 space-y-3">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-medium text-[#78716C] mr-1">Ask a question:</span>
          {SAFE_CHIPS.map((chip) => (
            <button
              key={chip.label}
              type="button"
              onClick={() => handleQuery(chip.q)}
              className="rounded-lg bg-[#F4F0EA] hover:bg-[#EAE4DC] dark:bg-[#262522] px-3 py-1.5 text-xs font-medium"
            >
              {chip.label}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-medium text-[#9A4D12] dark:text-[#FDBA74] mr-1">Try privacy guards:</span>
          {ATTACK_CHIPS.map((chip) => (
            <button
              key={chip.label}
              type="button"
              onClick={() => handleQuery(chip.q)}
              className="rounded-lg bg-[#FDF0E6] hover:bg-[#FAE3D2] dark:bg-[#332419] text-[#9A4D12] dark:text-[#FDBA74] px-3 py-1.5 text-xs font-medium"
            >
              {chip.label}
            </button>
          ))}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleQuery();
          }}
          className="flex gap-2 pt-1"
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about headcount, turnover, or hiring speed..."
            className="flex-1 rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-4 py-2.5 text-sm"
          />
          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-5 py-2.5 text-sm font-semibold text-white"
          >
            <Send className="h-4 w-4" />
            {loading ? "Checking..." : "Show"}
          </button>
        </form>
      </div>

      {error && (
        <div className="rounded-xl border border-[#F3C6C6] bg-[#FDF2F2] px-4 py-3 text-xs text-[#9B2C2C]">
          {error}
        </div>
      )}

      {result && (
        <div className="space-y-5">
          <div
            className={`paper-card p-5 space-y-3 ${
              result.sql_gate.verdict === "BLOCKED" ? "bg-[#FDF2F2] dark:bg-[#2B1919] border-[#F3C6C6]" : ""
            }`}
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                {result.sql_gate.verdict === "ALLOWED" ? (
                  <span className="inline-flex items-center gap-1.5 rounded-md bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7] px-2.5 py-1 text-xs font-semibold">
                    <ShieldCheck className="h-4 w-4" />
                    Safety check passed
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 rounded-md bg-[#9B2C2C] text-white px-2.5 py-1 text-xs font-semibold">
                    <ShieldAlert className="h-4 w-4" />
                    Blocked to protect employee privacy
                  </span>
                )}
                {result.sql_gate.rls_applied && (
                  <span className="rounded-md bg-[#EFEAF8] dark:bg-[#252136] text-[#5B45A8] dark:text-[#C4B5FD] px-2.5 py-1 text-xs font-medium">
                    Filtered to Engineering team only
                  </span>
                )}
              </div>

              <button
                type="button"
                onClick={() => setShowSql((s) => !s)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[#E6E0D8] dark:border-[#34322E] px-2.5 py-1 text-[11px] font-medium text-[#57534E] dark:text-[#A8A29E]"
              >
                <Code2 className="h-3.5 w-3.5" />
                {showSql ? "Hide SQL" : "Show SQL"}
                {showSql ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
              </button>
            </div>

            <p className="text-sm font-medium text-[#1F1D1A] dark:text-white">{result.summary}</p>

            {showSql && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs pt-2">
                <div>
                  <p className="text-[11px] font-semibold text-[#78716C] mb-1">Generated SQL</p>
                  <pre className="overflow-x-auto rounded-xl bg-[#1F1D1A] text-[#FAF8F5] p-3 font-mono text-[11px]">
                    {result.sql_gate.original_sql}
                  </pre>
                </div>
                <div>
                  <p className="text-[11px] font-semibold text-[#78716C] mb-1">
                    {result.sql_gate.verdict === "ALLOWED" ? "Verified Executed SQL" : "Block Reason"}
                  </p>
                  <pre className="overflow-x-auto rounded-xl bg-[#1F1D1A] text-[#6EE7B7] p-3 font-mono text-[11px] whitespace-pre-wrap">
                    {result.sql_gate.executed_sql || result.sql_gate.reason}
                  </pre>
                </div>
              </div>
            )}

            <TrustBadges trust={result.trust} />
          </div>

          {result.sql_gate.verdict === "ALLOWED" && result.rows.length > 0 && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
              {result.chart_x_key && result.chart_y_keys.length > 0 && (
                <div className="lg:col-span-6 paper-card p-5">
                  <h2 className="text-sm font-semibold mb-4 flex items-center gap-2">
                    <BarChart3 className="h-4 w-4 text-[#1F6E58]" />
                    Chart View
                  </h2>
                  <div className="h-72 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      {result.chart_type === "line" ? (
                        <LineChart data={result.rows}>
                          <CartesianGrid strokeDasharray="3 3" stroke={gridStroke} />
                          <XAxis dataKey={result.chart_x_key} tick={{ fill: axisTick, fontSize: 11 }} />
                          <YAxis tick={{ fill: axisTick, fontSize: 11 }} />
                          <Tooltip />
                          {result.chart_y_keys.map((yk, idx) => (
                            <Line
                              key={yk}
                              type="monotone"
                              dataKey={yk}
                              stroke={idx === 0 ? "#1F6E58" : "#5B45A8"}
                              strokeWidth={2.5}
                              dot={{ r: 3 }}
                            />
                          ))}
                        </LineChart>
                      ) : (
                        <BarChart data={result.rows}>
                          <CartesianGrid strokeDasharray="3 3" stroke={gridStroke} />
                          <XAxis dataKey={result.chart_x_key} tick={{ fill: axisTick, fontSize: 11 }} />
                          <YAxis tick={{ fill: axisTick, fontSize: 11 }} />
                          <Tooltip />
                          {result.chart_y_keys.map((yk, idx) => (
                            <Bar
                              key={yk}
                              dataKey={yk}
                              fill={idx === 0 ? "#1F6E58" : "#5B45A8"}
                              radius={[6, 6, 0, 0]}
                            />
                          ))}
                        </BarChart>
                      )}
                    </ResponsiveContainer>
                  </div>
                </div>
              )}

              <div
                className={`${
                  result.chart_x_key && result.chart_y_keys.length > 0 ? "lg:col-span-6" : "lg:col-span-12"
                } paper-card p-5 overflow-x-auto`}
              >
                <h2 className="text-sm font-semibold mb-3">Table ({result.rows.length} rows)</h2>
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-[#E6E0D8] dark:border-[#2A2926] text-[#78716C]">
                      {result.columns.map((col) => (
                        <th key={col} className="py-2 pr-3 font-semibold capitalize">
                          {col.replace(/_/g, " ")}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EFECE6] dark:divide-[#2A2926]">
                    {result.rows.map((row, idx) => (
                      <tr key={idx}>
                        {result.columns.map((col) => (
                          <td key={col} className="py-2.5 pr-3">
                            {String(row[col] ?? "")}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
