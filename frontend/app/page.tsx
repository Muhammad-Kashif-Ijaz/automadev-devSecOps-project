"use client";

import {
  Activity,
  Bot,
  Boxes,
  CircleDollarSign,
  CloudCog,
  GitBranch,
  Play,
  RefreshCcw,
  Rocket,
  Scale,
  ShieldCheck,
  Terminal
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { MetricPanel } from "@/components/MetricPanel";
import { StatusPill } from "@/components/StatusPill";
import { automadevFetch } from "@/lib/api";

type BootstrapPlan = {
  windows_launcher: string;
  linux_macos_command: string;
  make_target: string;
  steps: string[];
  safety_model: {
    live_actions_enabled: boolean;
    default_behavior: string;
    approval_command_format: string;
  };
};

type SecurityScan = {
  finding_count: number;
  findings: Array<{ id: string; severity: string; title: string; path: string; line: number }>;
  mitigation_plans: Array<{ id: string; risk: string; approval_command: string; summary: string }>;
};

type ObservabilitySummary = {
  signals: Array<{ name: string; value: string; status: string }>;
};

type CostEstimate = {
  monthly_estimate: number;
  breakdown: Record<string, number>;
};

export default function Home() {
  const [role, setRole] = useState("devops_admin");
  const [plan, setPlan] = useState<BootstrapPlan | null>(null);
  const [scan, setScan] = useState<SecurityScan | null>(null);
  const [observability, setObservability] = useState<ObservabilitySummary | null>(null);
  const [cost, setCost] = useState<CostEstimate | null>(null);
  const [manifest, setManifest] = useState("");
  const [projectLog, setProjectLog] = useState("No project generated yet.");
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const readiness = useMemo(() => {
    if (!observability) return 84;
    const healthy = observability.signals.filter((signal) => signal.status === "healthy").length;
    return Math.round((healthy / observability.signals.length) * 100);
  }, [observability]);

  async function run<T>(label: string, action: () => Promise<T>) {
    setBusy(label);
    setError(null);
    try {
      return await action();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setBusy(null);
    }
  }

  async function loadAutopilot() {
    await run("autopilot", async () => {
      const [bootstrap, obs, estimate] = await Promise.all([
        automadevFetch<BootstrapPlan>("/api/autopilot/bootstrap-plan", {}, role),
        automadevFetch<ObservabilitySummary>("/api/observability/summary", {}, role),
        automadevFetch<CostEstimate>(
          "/api/cost/estimate",
          {
            method: "POST",
            body: JSON.stringify({
              project_name: "payments",
              replicas: 3,
              cpu_millicores: 500,
              memory_mib: 512,
              storage_gib: 50,
              database_size: "medium"
            })
          },
          role
        )
      ]);
      setPlan(bootstrap);
      setObservability(obs);
      setCost(estimate);
      return bootstrap;
    });
  }

  async function generateProject() {
    await run("project", async () => {
      const result = await automadevFetch<{
        name: string;
        namespace: string;
        repository: string;
        generated_tasks: string[];
      }>(
        "/api/projects",
        {
          method: "POST",
          body: JSON.stringify({
            name: "payments-api",
            owner: "platform-team",
            environment: "dev",
            database: "postgres",
            domain: "payments.dev.example.com"
          })
        },
        role
      );
      setProjectLog(
        [
          `Project: ${result.name}`,
          `Namespace: ${result.namespace}`,
          `Repository: ${result.repository}`,
          "",
          ...result.generated_tasks.map((task) => `- ${task}`)
        ].join("\n")
      );
    });
  }

  async function generateDeployment() {
    await run("deployment", async () => {
      const result = await automadevFetch<{ manifest: string }>(
        "/api/deployments",
        {
          method: "POST",
          body: JSON.stringify({
            application_name: "payments-api",
            docker_image: "ghcr.io/acme/payments-api:v1.4.2",
            cpu: "500m",
            memory: "512Mi",
            replicas: 3,
            port: 8080,
            environment: "prod"
          })
        },
        role
      );
      setManifest(result.manifest);
    });
  }

  async function runSecurityScan() {
    await run("security", async () => {
      const result = await automadevFetch<SecurityScan>(
        "/api/security/scan",
        {
          method: "POST",
          body: JSON.stringify({ path: "." })
        },
        role
      );
      setScan(result);
    });
  }

  useEffect(() => {
    loadAutopilot();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">AD</div>
          <span>Automadev</span>
        </div>
        <nav className="nav">
          <div className="nav-item active">
            <CloudCog size={18} /> Platform
          </div>
          <div className="nav-item">
            <Rocket size={18} /> Deployments
          </div>
          <div className="nav-item">
            <ShieldCheck size={18} /> Security
          </div>
          <div className="nav-item">
            <Activity size={18} /> Observability
          </div>
          <div className="nav-item">
            <CircleDollarSign size={18} /> Cost
          </div>
        </nav>
      </aside>

      <section className="main">
        <header className="topbar">
          <div>
            <h1 className="title">Developer Platform Control Plane</h1>
            <p className="subtitle">Autopilot, GitOps, security, observability, and cost controls.</p>
          </div>
          <div className="toolbar">
            <select className="input" value={role} onChange={(event) => setRole(event.target.value)}>
              <option value="developer">Developer</option>
              <option value="team_lead">Team Lead</option>
              <option value="devops_admin">DevOps Admin</option>
            </select>
            <button className="button success" onClick={loadAutopilot} disabled={busy !== null} title="Refresh platform readiness">
              <Play size={17} />
              Autopilot
            </button>
          </div>
        </header>

        {error && (
          <section className="panel span-12">
            <StatusPill tone="red" label="Action failed" />
            <p className="tiny">{error}</p>
          </section>
        )}

        <section className="grid">
          <MetricPanel label="Readiness" value={`${readiness}%`} icon={<Activity color="#12805c" />} />
          <MetricPanel label="Security Findings" value={scan ? String(scan.finding_count) : "0"} icon={<ShieldCheck color="#b45309" />} />
          <MetricPanel label="Monthly Estimate" value={cost ? `$${cost.monthly_estimate}` : "$0"} icon={<CircleDollarSign color="#2563eb" />} />
          <MetricPanel label="Live Actions" value={plan?.safety_model.live_actions_enabled ? "On" : "Plan"} icon={<Bot color="#0f766e" />} />

          <section className="panel span-7">
            <div className="panel-head">
              <h2 className="panel-title">Autopilot Launch</h2>
              <StatusPill tone="green" label="Local ready" />
            </div>
            <div className="progress">
              <span style={{ width: `${readiness}%` }} />
            </div>
            <div className="list" style={{ marginTop: 14 }}>
              {(plan?.steps || []).map((step) => (
                <div className="row" key={step}>
                  <span>{step}</span>
                  <StatusPill tone="green" label="automated" />
                </div>
              ))}
            </div>
          </section>

          <section className="panel span-5">
            <div className="panel-head">
              <h2 className="panel-title">One Button Setup</h2>
              <Terminal size={19} />
            </div>
            <div className="codebox">{`Windows:
START-AUTOMADEV.bat

Linux/macOS:
${plan?.linux_macos_command || "./scripts/automadev-up.sh"}

Make:
${plan?.make_target || "make launch"}`}</div>
          </section>

          <section className="panel span-6">
            <div className="panel-head">
              <h2 className="panel-title">Project Factory</h2>
              <button className="button" onClick={generateProject} disabled={busy !== null} title="Generate project resources">
                <Boxes size={17} />
                Create
              </button>
            </div>
            <pre className="codebox">{projectLog}</pre>
          </section>

          <section className="panel span-6">
            <div className="panel-head">
              <h2 className="panel-title">Deployment Generator</h2>
              <button className="button" onClick={generateDeployment} disabled={busy !== null} title="Generate Kubernetes deployment">
                <GitBranch size={17} />
                Generate
              </button>
            </div>
            <pre className="codebox">{manifest || "No manifest generated yet."}</pre>
          </section>

          <section className="panel span-7">
            <div className="panel-head">
              <h2 className="panel-title">AI DevSecOps Guardian</h2>
              <button className="button warning" onClick={runSecurityScan} disabled={busy !== null} title="Scan repository security posture">
                <RefreshCcw size={17} />
                Scan
              </button>
            </div>
            <div className="list">
              {(scan?.findings || []).slice(0, 5).map((finding) => (
                <div className="row" key={finding.id}>
                  <div>
                    <strong>{finding.title}</strong>
                    <div className="tiny">
                      {finding.path}:{finding.line}
                    </div>
                  </div>
                  <StatusPill tone={finding.severity === "critical" ? "red" : finding.severity === "high" ? "amber" : "green"} label={finding.severity} />
                </div>
              ))}
              {!scan && <p className="tiny">No scan run yet.</p>}
            </div>
          </section>

          <section className="panel span-5">
            <div className="panel-head">
              <h2 className="panel-title">Mitigation Queue</h2>
              <Scale size={19} />
            </div>
            <div className="list">
              {(scan?.mitigation_plans || []).slice(0, 4).map((item) => (
                <div className="row" key={item.id}>
                  <div>
                    <strong>{item.id}</strong>
                    <div className="tiny">{item.approval_command}</div>
                  </div>
                  <StatusPill tone="amber" label={item.risk} />
                </div>
              ))}
              {!scan && <p className="tiny">Approval-gated remediations appear after scan.</p>}
            </div>
          </section>
        </section>
      </section>
    </main>
  );
}
