import argparse
import json

from app.services.security_scanner import AutomadevGuardian, findings_to_dict, plans_to_dict


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Automadev Guardian security scan.")
    parser.add_argument("--workspace", default=".", help="Workspace to scan.")
    args = parser.parse_args()

    guardian = AutomadevGuardian()
    findings = guardian.scan_workspace(args.workspace)
    plans = guardian.create_plans(findings)

    print(
        json.dumps(
            {
                "finding_count": len(findings),
                "findings": findings_to_dict(findings),
                "mitigation_plans": plans_to_dict(plans),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
