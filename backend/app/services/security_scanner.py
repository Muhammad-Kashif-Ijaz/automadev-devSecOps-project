from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path


SCAN_SUFFIXES = {
    ".yaml",
    ".yml",
    ".tf",
    ".dockerfile",
    ".json",
    ".toml",
}


@dataclass(frozen=True)
class PatchAction:
    path: str
    search: str
    replace: str
    description: str


@dataclass(frozen=True)
class Finding:
    id: str
    rule_id: str
    severity: str
    title: str
    path: str
    line: int
    evidence: str
    recommendation: str
    confidence: float


@dataclass
class MitigationPlan:
    id: str
    finding_id: str
    title: str
    risk: str
    approval_command: str
    summary: str
    patch_actions: list[PatchAction] = field(default_factory=list)
    manual_steps: list[str] = field(default_factory=list)


class AutomadevGuardian:
    """Defensive scanner and approval-gated mitigation planner."""

    def scan_workspace(self, workspace: str | Path) -> list[Finding]:
        root = Path(workspace).resolve()
        findings: list[Finding] = []

        for path in self._iter_files(root):
            text = self._read_text(path)
            if text is None:
                continue

            relative = str(path.relative_to(root)).replace("\\", "/")
            lower_name = path.name.lower()

            if lower_name == "dockerfile" or lower_name.endswith(".dockerfile"):
                findings.extend(self._scan_dockerfile(relative, text))
            if path.suffix in {".yaml", ".yml"}:
                findings.extend(self._scan_kubernetes(relative, text))
                findings.extend(self._scan_github_actions(relative, text))
            if path.suffix == ".tf":
                findings.extend(self._scan_terraform(relative, text))

        return findings

    def create_plans(self, findings: list[Finding]) -> list[MitigationPlan]:
        return [self._plan_for_finding(finding) for finding in findings]

    def apply_plan(self, workspace: str | Path, plan: MitigationPlan, approval_command: str) -> dict:
        if approval_command != plan.approval_command:
            return {
                "status": "rejected",
                "reason": "Approval command did not match the mitigation plan.",
                "expected": plan.approval_command,
            }

        root = Path(workspace).resolve()
        applied: list[str] = []
        skipped: list[str] = []

        for action in plan.patch_actions:
            target = (root / action.path).resolve()
            if not str(target).startswith(str(root)):
                skipped.append(f"{action.path}: blocked path escape")
                continue

            text = self._read_text(target)
            if text is None:
                skipped.append(f"{action.path}: unreadable")
                continue
            if action.search not in text:
                skipped.append(f"{action.path}: search text not found")
                continue

            target.write_text(text.replace(action.search, action.replace, 1), encoding="utf-8")
            applied.append(action.path)

        audit_dir = root / "generated" / "security" / "mitigations"
        audit_dir.mkdir(parents=True, exist_ok=True)
        audit_file = audit_dir / f"{plan.id}.json"
        audit_file.write_text(
            json.dumps(
                {
                    "plan": _plan_to_dict(plan),
                    "approval_command": approval_command,
                    "applied": applied,
                    "skipped": skipped,
                    "timestamp": int(time.time()),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        return {
            "status": "applied" if applied else "recorded",
            "applied": applied,
            "skipped": skipped,
            "audit_file": str(audit_file),
        }

    def _iter_files(self, root: Path):
        ignored = {".git", "node_modules", ".venv", ".terraform", "__pycache__", ".next"}
        for path in root.rglob("*"):
            if any(part in ignored for part in path.parts):
                continue
            if not path.is_file():
                continue
            if path.name.lower() == "dockerfile" or path.suffix.lower() in SCAN_SUFFIXES:
                yield path

    def _read_text(self, path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return None
        except OSError:
            return None

    def _finding(
        self,
        rule_id: str,
        severity: str,
        title: str,
        path: str,
        line: int,
        evidence: str,
        recommendation: str,
        confidence: float,
    ) -> Finding:
        raw = f"{rule_id}:{path}:{line}:{evidence}"
        finding_id = "finding_" + hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]
        return Finding(
            id=finding_id,
            rule_id=rule_id,
            severity=severity,
            title=title,
            path=path,
            line=line,
            evidence=evidence.strip(),
            recommendation=recommendation,
            confidence=confidence,
        )

    def _line_for(self, text: str, needle: str) -> int:
        index = text.find(needle)
        if index < 0:
            return 1
        return text[:index].count("\n") + 1

    def _scan_dockerfile(self, path: str, text: str) -> list[Finding]:
        findings: list[Finding] = []
        from_match = re.search(r"^FROM\s+(.+)$", text, flags=re.MULTILINE)
        if from_match and ":latest" in from_match.group(1):
            findings.append(
                self._finding(
                    "docker.no_latest_tag",
                    "high",
                    "Docker image uses a floating latest tag",
                    path,
                    self._line_for(text, from_match.group(0)),
                    from_match.group(0),
                    "Pin the base image to an explicit version or digest.",
                    0.9,
                )
            )
        if not re.search(r"^USER\s+\S+", text, flags=re.MULTILINE):
            findings.append(
                self._finding(
                    "docker.no_non_root_user",
                    "high",
                    "Dockerfile does not switch to a non-root user",
                    path,
                    1,
                    "No USER instruction found",
                    "Create a dedicated user and switch to it before runtime.",
                    0.86,
                )
            )
        return findings

    def _scan_kubernetes(self, path: str, text: str) -> list[Finding]:
        findings: list[Finding] = []
        if re.search(r"(?m)^kind:\s+Deployment$", text) and "containers:" in text and "resources:" not in text:
            findings.append(
                self._finding(
                    "k8s.missing_resources",
                    "medium",
                    "Deployment is missing CPU and memory requests or limits",
                    path,
                    self._line_for(text, "kind: Deployment"),
                    "kind: Deployment",
                    "Add resource requests and limits so autoscaling and scheduling work safely.",
                    0.82,
                )
            )
        for pattern, rule_id, title, rec in [
            ("privileged: true", "k8s.privileged_container", "Privileged container is enabled", "Disable privileged mode."),
            (
                "allowPrivilegeEscalation: true",
                "k8s.privilege_escalation",
                "Privilege escalation is enabled",
                "Set allowPrivilegeEscalation to false.",
            ),
            ("runAsNonRoot: false", "k8s.run_as_root", "Pod allows root execution", "Set runAsNonRoot to true."),
        ]:
            if pattern in text:
                findings.append(
                    self._finding(rule_id, "critical", title, path, self._line_for(text, pattern), pattern, rec, 0.94)
                )
        if "image:" in text and ":latest" in text:
            findings.append(
                self._finding(
                    "k8s.latest_image",
                    "medium",
                    "Kubernetes workload uses a floating latest tag",
                    path,
                    self._line_for(text, ":latest"),
                    ":latest",
                    "Use immutable image tags or digests for reproducible rollouts.",
                    0.78,
                )
            )
        return findings

    def _scan_terraform(self, path: str, text: str) -> list[Finding]:
        findings: list[Finding] = []
        if re.search(r'acl\s*=\s*"public-read"', text):
            findings.append(
                self._finding(
                    "tf.s3_public_acl",
                    "critical",
                    "S3 bucket ACL allows public read",
                    path,
                    self._line_for(text, 'acl = "public-read"'),
                    'acl = "public-read"',
                    "Use private ACLs and explicit CloudFront or IAM access instead.",
                    0.92,
                )
            )
        if 'cidr_blocks = ["0.0.0.0/0"]' in text and re.search(r"from_port\s*=\s*(22|5432|3306|6379)", text):
            findings.append(
                self._finding(
                    "tf.open_sensitive_port",
                    "critical",
                    "Sensitive port is open to the internet",
                    path,
                    self._line_for(text, 'cidr_blocks = ["0.0.0.0/0"]'),
                    'cidr_blocks = ["0.0.0.0/0"]',
                    "Restrict ingress to trusted CIDR ranges or private networking.",
                    0.88,
                )
            )
        if re.search(r'actions\s*=\s*\[\s*"\*"\s*\]', text):
            findings.append(
                self._finding(
                    "tf.iam_wildcard_actions",
                    "high",
                    "IAM policy grants wildcard actions",
                    path,
                    self._line_for(text, 'actions = ["*"]'),
                    'actions = ["*"]',
                    "Replace wildcard actions with least-privilege permissions.",
                    0.8,
                )
            )
        return findings

    def _scan_github_actions(self, path: str, text: str) -> list[Finding]:
        findings: list[Finding] = []
        if ".github/workflows/" not in path:
            return findings
        if "pull_request_target:" in text:
            findings.append(
                self._finding(
                    "gha.pull_request_target",
                    "high",
                    "Workflow uses pull_request_target",
                    path,
                    self._line_for(text, "pull_request_target:"),
                    "pull_request_target:",
                    "Use pull_request unless the workflow is explicitly hardened.",
                    0.77,
                )
            )
        if "permissions:" not in text:
            findings.append(
                self._finding(
                    "gha.missing_permissions",
                    "medium",
                    "Workflow does not declare token permissions",
                    path,
                    1,
                    "No permissions block found",
                    "Declare the minimum GITHUB_TOKEN permissions needed by the workflow.",
                    0.82,
                )
            )
        return findings

    def _plan_for_finding(self, finding: Finding) -> MitigationPlan:
        seed = f"{finding.id}:{finding.rule_id}"
        plan_id = "plan_" + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:10]
        patches: list[PatchAction] = []
        manual_steps: list[str] = []

        if finding.rule_id == "k8s.privileged_container":
            patches.append(PatchAction(finding.path, "privileged: true", "privileged: false", "Disable privileged mode."))
        elif finding.rule_id == "k8s.privilege_escalation":
            patches.append(
                PatchAction(
                    finding.path,
                    "allowPrivilegeEscalation: true",
                    "allowPrivilegeEscalation: false",
                    "Block privilege escalation.",
                )
            )
        elif finding.rule_id == "k8s.run_as_root":
            patches.append(PatchAction(finding.path, "runAsNonRoot: false", "runAsNonRoot: true", "Require non-root pods."))
        elif finding.rule_id == "tf.s3_public_acl":
            patches.append(PatchAction(finding.path, 'acl = "public-read"', 'acl = "private"', "Make the bucket private."))
        elif finding.rule_id == "docker.no_non_root_user":
            manual_steps.extend(
                [
                    "Add a dedicated application user in the Dockerfile.",
                    "Switch to that user before CMD or ENTRYPOINT.",
                    "Rebuild the image and run the container smoke test.",
                ]
            )
        elif finding.rule_id in {"docker.no_latest_tag", "k8s.latest_image"}:
            manual_steps.append("Replace the floating latest tag with a versioned tag or digest selected by the release owner.")
        elif finding.rule_id == "tf.open_sensitive_port":
            manual_steps.append("Replace 0.0.0.0/0 with approved office, VPN, or private network CIDR ranges.")
        elif finding.rule_id == "tf.iam_wildcard_actions":
            manual_steps.append("Replace wildcard IAM actions with explicit actions required by the workload.")
        elif finding.rule_id == "gha.missing_permissions":
            manual_steps.append("Add a top-level permissions block with contents: read, then grant job-specific write scopes only where needed.")
        else:
            manual_steps.append(finding.recommendation)

        return MitigationPlan(
            id=plan_id,
            finding_id=finding.id,
            title=f"Mitigate {finding.rule_id}",
            risk=finding.severity,
            approval_command=f"APPROVE-MITIGATION {plan_id}",
            summary=f"Automadev Guardian recommends: {finding.recommendation}",
            patch_actions=patches,
            manual_steps=manual_steps,
        )


def _plan_to_dict(plan: MitigationPlan) -> dict:
    data = asdict(plan)
    data["patch_actions"] = [asdict(action) for action in plan.patch_actions]
    return data


def findings_to_dict(findings: list[Finding]) -> list[dict]:
    return [asdict(finding) for finding in findings]


def plans_to_dict(plans: list[MitigationPlan]) -> list[dict]:
    return [_plan_to_dict(plan) for plan in plans]
