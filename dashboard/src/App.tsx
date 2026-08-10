import { useEffect, useState } from "react";

import { healthUrl } from "@/config/env";

type BackendState =
  | { status: "checking" }
  | { status: "up"; version: string; environment: string }
  | { status: "down"; reason: string };

/**
 * M0 shell.
 *
 * Deliberately not a product page — it exists to prove the frontend builds and
 * can reach the backend. Real routing and pages begin at M1
 * (see documentation/ROADMAP.md).
 */
export default function App() {
  const [backend, setBackend] = useState<BackendState>({ status: "checking" });

  useEffect(() => {
    const controller = new AbortController();

    fetch(healthUrl, { signal: controller.signal })
      .then(async (res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const body = (await res.json()) as { version: string; environment: string };
        setBackend({
          status: "up",
          version: body.version,
          environment: body.environment,
        });
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setBackend({
          status: "down",
          reason: err instanceof Error ? err.message : "unreachable",
        });
      });

    return () => controller.abort();
  }, []);

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-6 p-8">
      <header>
        <h1 className="text-3xl text-blueprint-900">GeoVision</h1>
        <p className="mt-1 text-sm text-concrete-500">
          Construction site monitoring — foundation build (M0)
        </p>
      </header>

      <section
        className="rounded-lg border border-concrete-200 bg-white p-5"
        aria-live="polite"
      >
        <h2 className="text-sm font-semibold uppercase tracking-wide text-concrete-500">
          Backend
        </h2>

        {backend.status === "checking" && (
          <p className="mt-2 text-concrete-500">Checking…</p>
        )}

        {backend.status === "up" && (
          <p className="mt-2">
            <span className="font-medium text-blueprint-700">Connected</span>
            <span className="ml-2 font-mono text-sm text-concrete-500">
              v{backend.version} · {backend.environment}
            </span>
          </p>
        )}

        {backend.status === "down" && (
          <div className="mt-2">
            <p className="font-medium text-signal-700">Not reachable</p>
            <p className="mt-1 font-mono text-sm text-concrete-500">{backend.reason}</p>
            <p className="mt-2 text-sm text-concrete-500">
              Start it with{" "}
              <code className="font-mono">uvicorn app.main:app --reload</code> from{" "}
              <code className="font-mono">backend/</code>.
            </p>
          </div>
        )}
      </section>

      <p className="text-sm text-concrete-500">
        No product features yet. Milestone plan lives in{" "}
        <code className="font-mono">documentation/ROADMAP.md</code>.
      </p>
    </main>
  );
}
