from __future__ import annotations

import io
import json
import tempfile
from pathlib import Path

import streamlit as st

from repo_audit.audit import audit_zip
from repo_audit.fixer import apply_fix_safe
from repo_audit.report import render_report_json, render_report_md
from repo_audit.report_html import render_report_html

st.set_page_config(page_title="repo-audit-zip", layout="wide")
st.title("repo-audit-zip")
st.caption("Upload a ZIP → report (MD/JSON/HTML) + optional safe improved ZIP.")

uploaded = st.file_uploader("Upload .zip", type=["zip"])

c1, c2, c3, c4 = st.columns(4)
with c1:
    fmt = st.selectbox("Format", ["md", "json", "html"], index=2)
with c2:
    deep = st.checkbox("Deep scan (monorepo)", value=False)
with c3:
    profile = st.selectbox("Profile", ["default", "strict"], index=0)
with c4:
    fix_safe = st.checkbox("Safe improved ZIP", value=False)

extras = st.checkbox("Extras (.editorconfig, SECURITY.md, CODEOWNERS)", value=True)

cfg = st.file_uploader("Optional config (repo-audit.yml)", type=["yml", "yaml"])

if uploaded:
    with tempfile.TemporaryDirectory(prefix="repo_audit_ui_") as td:
        zip_path = Path(td) / "uploaded.zip"
        zip_path.write_bytes(uploaded.getvalue())

        cfg_path = None
        if cfg:
            cfg_path = Path(td) / "repo-audit.yml"
            cfg_path.write_bytes(cfg.getvalue())

        result = audit_zip(zip_path, deep=deep, profile=profile, config_path=cfg_path)

        st.subheader("Summary")
        st.write(
            {
                "projects_detected": len(result.projects),
                "overall_score": result.score,
                "has_high": result.has_high,
            }
        )

        st.subheader("Report")
        if fmt == "json":
            data = render_report_json(result)
            st.json(data)
            st.download_button(
                "Download report.json",
                io.BytesIO(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")),
                file_name="report.json",
                mime="application/json",
            )
        elif fmt == "html":
            html = render_report_html(result)
            st.components.v1.html(html, height=720, scrolling=True)
            st.download_button(
                "Download report.html",
                html.encode("utf-8"),
                file_name="report.html",
                mime="text/html",
            )
        else:
            md = render_report_md(result)
            st.markdown(md)
            st.download_button(
                "Download report.md",
                md.encode("utf-8"),
                file_name="report.md",
                mime="text/markdown",
            )

        if fix_safe:
            out_zip = Path(td) / "improved.zip"
            apply_fix_safe(zip_path, out_zip, result, extras=extras)
            st.subheader("Improved ZIP")
            st.download_button(
                "Download improved.zip",
                out_zip.read_bytes(),
                file_name="improved.zip",
                mime="application/zip",
            )
