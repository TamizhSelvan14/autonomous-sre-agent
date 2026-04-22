import argparse
import json
from pathlib import Path

from src.autonomous_sre_agent.audit import AuditStore
from src.autonomous_sre_agent.runtime import run_triage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Autonomous SRE Agent")
    sub = parser.add_subparsers(dest="command", required=True)

    seed = sub.add_parser("seed-demo", help="Initialize the SQLite database")
    seed.add_argument("--db", default="sre_agent.db")

    triage = sub.add_parser("triage", help="Run incident triage on sample data")
    triage.add_argument("--data-dir", default="sample_data")
    triage.add_argument("--db", default="sre_agent.db")
    triage.add_argument("--pretty", action="store_true")

    listing = sub.add_parser("list-events", help="List stored triage runs")
    listing.add_argument("--db", default="sre_agent.db")

    approve = sub.add_parser("approve", help="Approve or reject a triage run")
    approve.add_argument("--db", default="sre_agent.db")
    approve.add_argument("--run-id", type=int, required=True)
    approve.add_argument("--actor", required=True)
    approve.add_argument("--decision", choices=["approve", "reject"], required=True)
    approve.add_argument("--notes", default="")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    store = AuditStore(args.db)

    if args.command == "seed-demo":
        store.initialize()
        print(f"Initialized audit database at {args.db}")
        return

    if args.command == "triage":
        result = run_triage(Path(args.data_dir), store)
        payload = result.to_dict()
        if args.pretty:
            print(json.dumps(payload, indent=2))
        else:
            print(json.dumps(payload))
        return

    if args.command == "list-events":
        rows = store.list_runs()
        print(json.dumps(rows, indent=2))
        return

    if args.command == "approve":
        store.record_approval(args.run_id, args.actor, args.decision, args.notes)
        print(f"Recorded {args.decision} for run {args.run_id}")
        return


if __name__ == "__main__":
    main()
