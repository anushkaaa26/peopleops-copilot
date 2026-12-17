import { NextRequest, NextResponse } from "next/server";
import { handleServerlessApi } from "@/lib/serverlessEngine";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

async function dispatch(req: NextRequest, context: { params: { path: string[] } }) {
  const pathSegments = context.params?.path || [];
  const internalApi = (process.env.INTERNAL_API_URL || "").trim().replace(/\/$/, "");

  // When INTERNAL_API_URL is configured (local dev, Docker, or Render+Vercel), proxy directly to FastAPI
  if (internalApi) {
    const targetUrl = `${internalApi}/api/${pathSegments.join("/")}${req.nextUrl.search}`;
    const headers = new Headers();
    const roleHeader = req.headers.get("x-user-role");
    if (roleHeader) headers.set("x-user-role", roleHeader);
    const contentType = req.headers.get("content-type");
    if (contentType) headers.set("content-type", contentType);

    try {
      const hasBody = !["GET", "HEAD"].includes(req.method);
      const upstream = await fetch(targetUrl, {
        method: req.method,
        headers,
        body: hasBody ? await req.arrayBuffer() : undefined,
        cache: "no-store",
      });
      const respBytes = await upstream.arrayBuffer();
      return new NextResponse(respBytes, {
        status: upstream.status,
        headers: {
          "content-type": upstream.headers.get("content-type") || "application/json",
        },
      });
    } catch {
      // If upstream is temporarily unreachable, fall through cleanly to serverless engine
    }
  }

  // Standalone Vercel Serverless Mode (works out-of-the-box with zero external backend required)
  const rawRole = req.headers.get("x-user-role");
  const contentType = req.headers.get("content-type") || "";
  let bodyObj: Record<string, unknown> = {};
  let uploadedFileText: { filename: string; text: string } | undefined;

  if (!["GET", "HEAD"].includes(req.method)) {
    if (contentType.includes("multipart/form-data")) {
      const form = await req.formData();
      const file = form.get("file");
      if (file instanceof File) {
        const text = await file.text();
        uploadedFileText = { filename: file.name, text };
      }
      bodyObj = {
        jd_id: form.get("jd_id")?.toString() || "jd_ai_eng",
        blind_mode: form.get("blind_mode")?.toString() || "true",
      };
    } else {
      try {
        const raw = await req.text();
        if (raw) bodyObj = JSON.parse(raw);
      } catch {
        bodyObj = {};
      }
    }
  }

  const result = await handleServerlessApi(
    req.method,
    pathSegments,
    req.nextUrl.searchParams,
    rawRole,
    bodyObj,
    uploadedFileText
  );
  return NextResponse.json(result.data, { status: result.status });
}

export async function GET(req: NextRequest, context: { params: { path: string[] } }) {
  return dispatch(req, context);
}

export async function POST(req: NextRequest, context: { params: { path: string[] } }) {
  return dispatch(req, context);
}

export async function PUT(req: NextRequest, context: { params: { path: string[] } }) {
  return dispatch(req, context);
}

export async function DELETE(req: NextRequest, context: { params: { path: string[] } }) {
  return dispatch(req, context);
}
