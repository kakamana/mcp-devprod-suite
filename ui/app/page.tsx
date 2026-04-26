"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type ToolCallResponse = {
  tool: string;
  params: Record<string, unknown>;
  result: Record<string, unknown>[];
  audit_id: string;
  proba_dict: Record<string, number>;
  note?: string | null;
  decision_aid_disclaimer: string;
};

type AuditRow = {
  audit_id: string;
  ts: number;
  request: string;
  tool: string;
  proba: number;
  abstain: boolean;
  dry_run: boolean;
  result_hash?: string | null;
};

const DEMO_PROMPTS = [
  "Open a PR in api-core to bump deps",
  "Move ticket PLAT-1234 to in progress",
  "Find the runbook for incident response",
  "Cross-reference everything about secret rotation",
];

export default function Home() {
  const [text, setText] = useState(DEMO_PROMPTS[0]);
  const [dryRun, setDryRun] = useState(true);
  const [resp, setResp] = useState<ToolCallResponse | null>(null);
  const [audit, setAudit] = useState<AuditRow[]>([]);
  const [loading, setLoading] = useState(false);

  async function refreshAudit() {
    const r = await fetch(`${API}/audit?limit=20`);
    setAudit(await r.json());
  }

  useEffect(() => {
    refreshAudit().catch(() => undefined);
  }, []);

  async function run() {
    setLoading(true);
    try {
      const r = await fetch(`${API}/tool_call`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ natural_language_request: text, dry_run: dryRun }),
      });
      setResp(await r.json());
      await refreshAudit();
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen p-8 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold">MCP DevProd Console</h1>
      <p className="opacity-70 mb-6">
        Natural-language router across GitHub, Jira and Confluence — every call is audited.
      </p>

      <div className="flex gap-2 mb-3">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          className="flex-1 rounded-xl border px-3 py-2"
          placeholder="What do you want to do?"
        />
        <label className="flex items-center gap-1 text-sm">
          <input type="checkbox" checked={dryRun} onChange={(e) => setDryRun(e.target.checked)} />
          dry-run
        </label>
        <button
          onClick={run}
          disabled={loading}
          className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50"
        >
          {loading ? "Routing..." : "Call tool"}
        </button>
      </div>
      <div className="flex flex-wrap gap-2 text-xs opacity-70 mb-6">
        {DEMO_PROMPTS.map((p) => (
          <button key={p} onClick={() => setText(p)} className="rounded-full border px-2 py-1 hover:bg-gray-50">
            {p}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div className="rounded-2xl border p-4">
          <div className="text-xs uppercase opacity-60">Routed tool</div>
          {resp ? (
            <>
              <div className="text-2xl font-semibold mt-1">{resp.tool}</div>
              <div className="mt-3 text-xs">
                {Object.entries(resp.proba_dict).map(([k, v]) => (
                  <div key={k} className="flex justify-between">
                    <span>{k}</span>
                    <span className="font-mono">{(v * 100).toFixed(1)}%</span>
                  </div>
                ))}
              </div>
              {resp.note && <div className="mt-3 text-xs opacity-70 italic">{resp.note}</div>}
              <div className="mt-4">
                <div className="text-xs uppercase opacity-60">Result</div>
                <pre className="text-[11px] mt-1 max-h-64 overflow-auto bg-gray-50 rounded p-2">
                  {JSON.stringify(resp.result, null, 2)}
                </pre>
              </div>
              <p className="mt-3 text-[11px] opacity-60 italic">{resp.decision_aid_disclaimer}</p>
            </>
          ) : (
            <p className="opacity-50 text-sm mt-2">Run a request to see the routing breakdown.</p>
          )}
        </div>

        <div className="rounded-2xl border p-4">
          <div className="text-xs uppercase opacity-60">Audit log (last 20)</div>
          <ul className="mt-2 text-xs divide-y max-h-[28rem] overflow-auto">
            {audit.map((row) => (
              <li key={row.audit_id} className="py-1.5">
                <div className="flex items-center gap-2">
                  <span
                    className={
                      "text-[10px] uppercase px-2 py-0.5 rounded " +
                      (row.abstain
                        ? "bg-amber-100 text-amber-800"
                        : row.dry_run
                        ? "bg-slate-100 text-slate-800"
                        : "bg-emerald-100 text-emerald-800")
                    }
                  >
                    {row.tool}
                  </span>
                  <span className="font-mono">p={row.proba.toFixed(2)}</span>
                  {row.dry_run && <span className="text-amber-600">DRY</span>}
                </div>
                <div className="opacity-70">{row.request}</div>
              </li>
            ))}
            {audit.length === 0 && <li className="text-sm opacity-50">No calls yet.</li>}
          </ul>
        </div>
      </div>
    </main>
  );
}
