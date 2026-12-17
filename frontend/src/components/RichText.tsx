"use client";

import React from "react";

function renderInline(rawText: string): React.ReactNode {
  let text = rawText;
  const boldMatches = text.match(/\*\*/g);
  if (boldMatches && boldMatches.length % 2 === 1) {
    const lastIdx = text.lastIndexOf("**");
    text = text.slice(0, lastIdx) + text.slice(lastIdx + 2);
  }
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={idx} className="font-semibold text-[#1F1D1A] dark:text-white">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code
          key={idx}
          className="rounded bg-[#F4F0EA] dark:bg-[#2A2926] px-1.5 py-0.5 text-[0.85em] font-mono text-[#1F6E58] dark:text-[#6EE7B7]"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

export function RichText({ text, className = "" }: { text: string; className?: string }) {
  const lines = text.split("\n");
  return (
    <div className={`space-y-2 leading-relaxed ${className}`}>
      {lines.map((rawLine, idx) => {
        const line = rawLine.trim();
        if (!line) return null;
        if (line.startsWith("# ")) {
          return (
            <h3 key={idx} className="text-base font-semibold text-[#1F1D1A] dark:text-white pt-1">
              {renderInline(line.slice(2))}
            </h3>
          );
        }
        if (line.startsWith("## ")) {
          return (
            <h4
              key={idx}
              className="text-xs font-semibold uppercase tracking-wide text-[#1F6E58] dark:text-[#6EE7B7] pt-2 border-t border-[#EFECE6] dark:border-[#2A2926] first:border-t-0 first:pt-0"
            >
              {renderInline(line.slice(3))}
            </h4>
          );
        }
        if (line.startsWith("- ") || line.startsWith("• ")) {
          return (
            <div key={idx} className="flex items-start gap-2 pl-1">
              <span className="mt-2 h-1.5 w-1.5 rounded-full bg-[#1F6E58] shrink-0" />
              <span>{renderInline(line.slice(2))}</span>
            </div>
          );
        }
        return <p key={idx}>{renderInline(line)}</p>;
      })}
    </div>
  );
}
