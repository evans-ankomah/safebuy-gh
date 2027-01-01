import type { Metadata } from "next";
import { connection } from "next/server";
import { Suspense } from "react";

import { getApiStatus, type ServiceState } from "@/lib/api-status";

export const metadata: Metadata = { title: "Status" };

const NAMES: Record<string, string> = { database: "Database", queue: "Job queue" };

function Row({ name, state }: { name: string; state: ServiceState }) {
  return (
    <li>
      <span>{name}</span>
      <strong data-state={state}>{state === "ok" ? "Working" : "Not available"}</strong>
    </li>
  );
}

async function Services() {
  await connection();
  const status = await getApiStatus(process.env.SAFEBUY_API_URL ?? "http://localhost:8000");
  return (
    <ul className="services">
      <Row name="API" state={status.reachable ? "ok" : "unavailable"} />
      {status.reachable &&
        Object.entries(status.checks).map(([key, state]) => (
          <Row key={key} name={NAMES[key] ?? key} state={state} />
        ))}
    </ul>
  );
}

export default function StatusPage() {
  return (
    <>
      <h1>Status</h1>
      <Suspense fallback={<p>Checking services…</p>}>
        <Services />
      </Suspense>
    </>
  );
}
