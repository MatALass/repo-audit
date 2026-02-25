import argparse
import json
from pathlib import Path

from . import __version__
from .audit import audit_zip
from .fixer import apply_fix_safe
from .logging_utils import configure_logging, get_logger
from .report import render_report_json, render_report_md
from .report_html import render_report_html


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="repo-audit",
        description="Audit a repository ZIP and suggest improvements. Optionally create a safe-improved ZIP.",
    )
    p.add_argument("zip_path", type=Path, help="Path to the .zip file to audit")
    p.add_argument("-o", "--output", type=Path, default=None, help="Write report to this path")
    p.add_argument("--format", choices=["md", "json", "html"], default="md", help="Report format.")
    p.add_argument("--deep", action="store_true", help="Deep monorepo scan (discover multiple project roots).")
    p.add_argument("--profile", choices=["default", "strict"], default="default", help="Rule profile.")
    p.add_argument("--config", type=Path, default=None, help="Path to repo-audit.yml (optional).")
    p.add_argument("--strict", action="store_true", help="Exit with code 2 if any HIGH findings exist.")
    p.add_argument("--fix-safe", action="store_true", help="Create an improved ZIP adding only safe missing files.")
    p.add_argument("--extras", action="store_true", help="With --fix-safe: add extras (editorconfig, SECURITY, CODEOWNERS).")
    p.add_argument("--out-zip", type=Path, default=None, help="Output path for improved zip (with --fix-safe).")
    p.add_argument("--verbose", action="store_true", help="Verbose logs.")
    p.add_argument("--quiet", action="store_true", help="Less output.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging(verbose=args.verbose, quiet=args.quiet)
    log = get_logger()

    if not args.zip_path.exists():
        raise SystemExit(f"ZIP not found: {args.zip_path}")

    result = audit_zip(args.zip_path, deep=args.deep, profile=args.profile, config_path=args.config)

    if args.format == "json":
        payload = json.dumps(render_report_json(result), ensure_ascii=False, indent=2)
    elif args.format == "html":
        payload = render_report_html(result)
    else:
        payload = render_report_md(result)

    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        log.info(f"Wrote report: {args.output}")
    else:
        print(payload)

    if args.fix_safe:
        out_zip = args.out_zip or args.zip_path.with_name(args.zip_path.stem + "_improved.zip")
        apply_fix_safe(args.zip_path, out_zip, result, extras=args.extras)
        log.info(f"Created improved zip: {out_zip}")

    if args.strict and result.has_high:
        log.warning("Strict mode: HIGH findings detected.")
        return 2

    return 0
