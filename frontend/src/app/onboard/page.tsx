"use client";

import React, { useEffect, useState } from "react";
import {
  AlertCircle,
  BookOpen,
  Check,
  CheckCheck,
  ClipboardList,
  GraduationCap,
  Mail,
  X,
} from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { ApiError, apiFetch } from "@/lib/api";
import type { OnboardArtifactsResponse } from "@/lib/types";
import { TrustBadges } from "@/components/TrustBadges";

interface CourseItem {
  course_id: string;
  title: string;
  provider: string;
  category: string;
  roles: string[];
  duration_hours: number;
  mandatory: boolean;
  day_target: number;
  description: string;
}

const PRESETS = [
  {
    label: "Aarav Sharma · AI Engineer (BazaarX)",
    hire_name: "Aarav Sharma",
    role_title: "AI Engineer",
    entity: "BazaarX" as const,
    department: "Data & AI",
    start_date: "2027-01-05",
  },
  {
    label: "Diya Patel · Growth Analyst (BrandCraft)",
    hire_name: "Diya Patel",
    role_title: "Growth Analyst",
    entity: "BrandCraft" as const,
    department: "Growth & Marketing",
    start_date: "2027-01-12",
  },
  {
    label: "Kabir Nair · Product Manager (LogiFlow)",
    hire_name: "Kabir Nair",
    role_title: "Product Manager",
    entity: "LogiFlow" as const,
    department: "Product",
    start_date: "2027-01-19",
  },
];

export default function OnboardPage() {
  const { role, setRole } = useAppContext();
  const [hireName, setHireName] = useState("Aarav Sharma");
  const [roleTitle, setRoleTitle] = useState("AI Engineer");
  const [entity, setEntity] = useState<"BazaarX" | "LogiFlow" | "BrandCraft">("BazaarX");
  const [department, setDepartment] = useState("Data & AI");
  const [startDate, setStartDate] = useState("2027-01-05");
  const [loading, setLoading] = useState(false);
  const [bundle, setBundle] = useState<OnboardArtifactsResponse | null>(null);
  const [courses, setCourses] = useState<CourseItem[]>([]);
  const [courseSearch, setCourseSearch] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<CourseItem[]>("/api/onboard/courses", role)
      .then(setCourses)
      .catch(() => {});
  }, [role]);

  const handleGenerate = async (preset?: (typeof PRESETS)[number]) => {
    const payload = preset
      ? {
          hire_name: preset.hire_name,
          role_title: preset.role_title,
          entity: preset.entity,
          department: preset.department,
          start_date: preset.start_date,
        }
      : {
          hire_name: hireName,
          role_title: roleTitle,
          entity,
          department,
          start_date: startDate,
        };

    if (preset) {
      setHireName(preset.hire_name);
      setRoleTitle(preset.role_title);
      setEntity(preset.entity);
      setDepartment(preset.department);
      setStartDate(preset.start_date);
    }

    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch<OnboardArtifactsResponse>("/api/onboard/generate", role, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setBundle(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setError("Only Managers or HR Admins can create new-hire welcome packs. Switch role at the top right.");
      } else {
        setError(err instanceof Error ? err.message : "Could not generate welcome pack");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (itemKey: string, decision: "approved" | "rejected") => {
    if (!bundle) return;
    setError(null);
    try {
      const res = await apiFetch<OnboardArtifactsResponse>(`/api/onboard/runs/${bundle.run_id}/approve`, role, {
        method: "POST",
        body: JSON.stringify({ decision, item_key: itemKey }),
      });
      setBundle(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 403) {
        setError("Only HR Admins can approve sending emails and booking laptops. Click Switch to HR Admin.");
      } else {
        setError(err instanceof Error ? err.message : "Approval failed");
      }
    }
  };

  const filteredCourses = courses.filter(
    (c) =>
      c.title.toLowerCase().includes(courseSearch.toLowerCase()) ||
      c.category.toLowerCase().includes(courseSearch.toLowerCase()) ||
      c.roles.join(" ").toLowerCase().includes(courseSearch.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#1F1D1A] dark:text-[#F3F1EC]">
          Onboarding &amp; Learning
        </h1>
        <p className="text-sm text-[#57534E] dark:text-[#A8A29E] mt-1">
          Draft a 30-60-90 day plan, training courses, welcome email, and Day-1 setup tasks — held safely until HR approves.
        </p>
      </div>

      {error && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#F3C6C6] bg-[#FDF2F2] px-4 py-3 text-xs text-[#9B2C2C]">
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
              className="rounded-lg bg-[#1F6E58] text-white px-3 py-1.5 font-semibold"
            >
              Switch to HR Admin
            </button>
          )}
        </div>
      )}

      <div className="paper-card p-5 space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-medium text-[#78716C]">Try an example:</span>
          {PRESETS.map((p) => (
            <button
              key={p.label}
              type="button"
              onClick={() => handleGenerate(p)}
              className="rounded-lg bg-[#EFEAF8] hover:bg-[#E5DDF5] dark:bg-[#252136] text-[#5B45A8] dark:text-[#C4B5FD] px-3 py-1.5 text-xs font-medium"
            >
              {p.label}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 items-end">
          <div>
            <label className="block text-xs font-medium text-[#57534E] dark:text-[#A8A29E] mb-1">New Hire Name</label>
            <input
              type="text"
              value={hireName}
              onChange={(e) => setHireName(e.target.value)}
              className="w-full rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-2 text-xs font-medium"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[#57534E] dark:text-[#A8A29E] mb-1">Job Title</label>
            <input
              type="text"
              value={roleTitle}
              onChange={(e) => setRoleTitle(e.target.value)}
              className="w-full rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-2 text-xs font-medium"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[#57534E] dark:text-[#A8A29E] mb-1">Company</label>
            <select
              value={entity}
              onChange={(e) => setEntity(e.target.value as "BazaarX" | "LogiFlow" | "BrandCraft")}
              className="w-full rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-2 text-xs font-medium"
            >
              <option value="BazaarX">BazaarX</option>
              <option value="LogiFlow">LogiFlow</option>
              <option value="BrandCraft">BrandCraft</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-[#57534E] dark:text-[#A8A29E] mb-1">Department</label>
            <input
              type="text"
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              className="w-full rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-2 text-xs font-medium"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[#57534E] dark:text-[#A8A29E] mb-1">Start Date</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3 py-2 text-xs font-medium"
            />
          </div>
          <button
            type="button"
            onClick={() => handleGenerate()}
            disabled={loading}
            className="rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-4 py-2.5 text-xs font-semibold text-white"
          >
            {loading ? "Preparing..." : "Create Welcome Pack"}
          </button>
        </div>
      </div>

      {bundle && (
        <div className="space-y-5">
          <div
            className={`flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-2xl p-4 ${
              bundle.approval_status === "pending_approval"
                ? "bg-[#FDF0E6] dark:bg-[#332419]"
                : bundle.approval_status === "approved"
                ? "bg-[#E6F3EC] dark:bg-[#193328]"
                : "bg-[#FDF2F2] dark:bg-[#2B1919]"
            }`}
          >
            <div>
              <div className="flex items-center gap-2">
                <span className="rounded-md bg-white/90 dark:bg-[#141413] px-2.5 py-0.5 text-[11px] font-semibold">
                  {bundle.approval_status === "pending_approval"
                    ? "Waiting for HR approval"
                    : bundle.approval_status === "approved"
                    ? "Approved & sent"
                    : "Declined"}
                </span>
                <span className="font-mono text-xs text-[#78716C]">{bundle.run_id}</span>
              </div>
              <p className="text-xs text-[#3F3B36] dark:text-[#D6D3CD] mt-1.5">
                Staged for <strong>{bundle.hire_name}</strong> ({bundle.role_title}, {bundle.entity}). Nothing is sent or booked until approved.
              </p>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() => handleApprove("all", "approved")}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#1F6E58] hover:bg-[#185947] px-4 py-2 text-xs font-semibold text-white"
              >
                <CheckCheck className="h-4 w-4" />
                Approve All
              </button>
              <button
                type="button"
                onClick={() => handleApprove("all", "rejected")}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#E6E0D8] bg-white px-4 py-2 text-xs font-semibold text-[#9B2C2C]"
              >
                Decline All
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <div className="paper-card p-5">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <ClipboardList className="h-4 w-4 text-[#1F6E58]" />
                  30-60-90 Day Plan
                </h2>
                <div className="flex items-center gap-1.5">
                  <span className="text-[11px] font-medium px-2 py-0.5 rounded-md bg-[#F4F0EA] dark:bg-[#262522]">
                    {bundle.item_approvals.plan === "approved" ? "Approved" : bundle.item_approvals.plan === "rejected" ? "Declined" : "Pending"}
                  </span>
                  {bundle.item_approvals.plan === "pending_approval" && (
                    <>
                      <button type="button" onClick={() => handleApprove("plan", "approved")} className="p-1.5 rounded-lg bg-[#1F6E58] text-white"><Check className="h-3 w-3" /></button>
                      <button type="button" onClick={() => handleApprove("plan", "rejected")} className="p-1.5 rounded-lg bg-[#9B2C2C] text-white"><X className="h-3 w-3" /></button>
                    </>
                  )}
                </div>
              </div>
              <div className="space-y-3 text-xs">
                {[
                  { key: "day_30", label: "First 30 Days — Getting Set Up" },
                  { key: "day_60", label: "Days 31–60 — Taking Ownership" },
                  { key: "day_90", label: "Days 61–90 — Full Impact" },
                ].map((phase) => (
                  <div key={phase.key} className="rounded-xl bg-[#FAF8F5] dark:bg-[#141413] p-3.5 border border-[#EFECE6] dark:border-[#2A2926]">
                    <p className="font-semibold text-[#1F6E58] dark:text-[#6EE7B7] mb-1.5">{phase.label}</p>
                    <ul className="list-disc list-inside space-y-1 text-[#57534E] dark:text-[#D6D3CD]">
                      {(bundle.plan_30_60_90[phase.key] || []).map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>

            <div className="paper-card p-5">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <Mail className="h-4 w-4 text-[#5B45A8]" />
                  Welcome Email ({bundle.item_approvals.email === "approved" ? "Sent" : "Draft"})
                </h2>
                <div className="flex items-center gap-1.5">
                  {bundle.item_approvals.email === "pending_approval" && (
                    <>
                      <button type="button" onClick={() => handleApprove("email", "approved")} className="p-1.5 rounded-lg bg-[#1F6E58] text-white"><Check className="h-3 w-3" /></button>
                      <button type="button" onClick={() => handleApprove("email", "rejected")} className="p-1.5 rounded-lg bg-[#9B2C2C] text-white"><X className="h-3 w-3" /></button>
                    </>
                  )}
                </div>
              </div>
              <div className="rounded-xl border border-[#EFECE6] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-4 text-xs space-y-2">
                <p><span className="text-[#78716C]">To:</span> <span className="font-mono">{bundle.welcome_email.to}</span></p>
                <p><span className="text-[#78716C]">Subject:</span> <strong>{bundle.welcome_email.subject}</strong></p>
                <hr className="border-[#E6E0D8] dark:border-[#2A2926]" />
                <pre className="whitespace-pre-wrap font-sans text-[#3F3B36] dark:text-[#D6D3CD] leading-relaxed">
                  {bundle.welcome_email.body}
                </pre>
              </div>
            </div>

            <div className="paper-card p-5">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <GraduationCap className="h-4 w-4 text-[#1F6E58]" />
                  Picked Courses ({bundle.recommended_courses.length})
                </h2>
                <div className="flex items-center gap-1.5">
                  {bundle.item_approvals.courses === "pending_approval" && (
                    <>
                      <button type="button" onClick={() => handleApprove("courses", "approved")} className="p-1.5 rounded-lg bg-[#1F6E58] text-white"><Check className="h-3 w-3" /></button>
                      <button type="button" onClick={() => handleApprove("courses", "rejected")} className="p-1.5 rounded-lg bg-[#9B2C2C] text-white"><X className="h-3 w-3" /></button>
                    </>
                  )}
                </div>
              </div>
              <div className="space-y-2">
                {bundle.recommended_courses.map((c) => (
                  <div key={c.course_id} className="rounded-xl border border-[#EFECE6] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-3 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-[#1F1D1A] dark:text-white">{c.title}</span>
                      <span className={`shrink-0 rounded-md px-2 py-0.5 text-[10px] font-semibold ${c.mandatory ? "bg-[#FDF0E6] text-[#9A4D12]" : "bg-[#E6F3EC] text-[#1F6E58]"}`}>
                        {c.mandatory ? "Required" : `Day ${c.day_target}`}
                      </span>
                    </div>
                    <p className="text-[#78716C] mt-1">{c.provider} &bull; {c.duration_hours} hrs &mdash; {c.reason}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="paper-card p-5">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-sm font-semibold flex items-center gap-2">
                  <CheckCheck className="h-4 w-4 text-[#1F6E58]" />
                  Day-1 Setup Tasks ({bundle.item_approvals.tasks === "approved" ? "Sent to Teams" : "Waiting"})
                </h2>
                <div className="flex items-center gap-1.5">
                  {bundle.item_approvals.tasks === "pending_approval" && (
                    <>
                      <button type="button" onClick={() => handleApprove("tasks", "approved")} className="p-1.5 rounded-lg bg-[#1F6E58] text-white"><Check className="h-3 w-3" /></button>
                      <button type="button" onClick={() => handleApprove("tasks", "rejected")} className="p-1.5 rounded-lg bg-[#9B2C2C] text-white"><X className="h-3 w-3" /></button>
                    </>
                  )}
                </div>
              </div>
              <div className="space-y-2">
                {bundle.checklist_tasks.map((t) => (
                  <div key={t.task_id} className="flex items-center justify-between gap-3 rounded-xl border border-[#EFECE6] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-3 text-xs">
                    <div>
                      <p className="font-medium text-[#1F1D1A] dark:text-white">{t.title}</p>
                      <p className="text-[11px] text-[#78716C] mt-0.5">Assigned to {t.owner_team} &bull; Due Day {t.due_day}</p>
                    </div>
                    <span className={`shrink-0 rounded-md px-2 py-0.5 text-[10px] font-semibold ${
                      t.status === "approved"
                        ? "bg-[#E6F3EC] text-[#1F6E58]"
                        : t.status === "rejected"
                        ? "bg-[#FDF2F2] text-[#9B2C2C]"
                        : "bg-[#FDF0E6] text-[#9A4D12]"
                    }`}>
                      {t.status === "approved" ? "Created" : t.status === "pending_approval" ? "Pending" : "Declined"}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <TrustBadges trust={bundle.trust} />
        </div>
      )}

      <div className="paper-card p-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
          <h2 className="text-sm font-semibold flex items-center gap-2">
            <BookOpen className="h-4 w-4 text-[#1F6E58]" />
            Training Library ({courses.length} Courses)
          </h2>
          <input
            type="text"
            value={courseSearch}
            onChange={(e) => setCourseSearch(e.target.value)}
            placeholder="Search courses by topic or job role..."
            className="sm:w-72 rounded-xl border border-[#DED8CE] dark:border-[#34322E] bg-[#FAF8F5] dark:bg-[#141413] px-3.5 py-1.5 text-xs"
          />
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {filteredCourses.map((c) => (
            <div key={c.course_id} className="rounded-xl border border-[#EFECE6] dark:border-[#2A2926] bg-[#FAF8F5] dark:bg-[#141413] p-3.5 text-xs space-y-1.5">
              <div className="flex items-start justify-between gap-2">
                <span className="font-semibold text-[#1F1D1A] dark:text-white">{c.title}</span>
                <span className="rounded-md bg-[#E6F3EC] dark:bg-[#193328] text-[#1F6E58] dark:text-[#6EE7B7] px-2 py-0.5 text-[10px] font-semibold shrink-0">
                  {c.duration_hours}h
                </span>
              </div>
              <p className="text-[11px] text-[#5B45A8] dark:text-[#C4B5FD] font-medium">{c.category}</p>
              <p className="text-[11px] text-[#78716C] line-clamp-2">{c.description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
