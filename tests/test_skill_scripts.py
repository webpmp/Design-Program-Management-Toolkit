#!/usr/bin/env python3
"""
End-to-end automated tests for all executable scripts across DPM Skills.
Uses only Python standard library modules (unittest, subprocess, tempfile, zipfile).

Usage:
    python3 -m unittest discover -s tests -v
"""

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "dpm-skills"


def run_cli(script_rel_path: str, *args: str) -> subprocess.CompletedProcess[str]:
    script_path = SKILLS_ROOT / script_rel_path
    return subprocess.run(
        [sys.executable, str(script_path), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def create_sample_xlsx(xlsx_path: Path) -> None:
    """Creates a minimal valid .xlsx OpenXML workbook for testing dpm_ingest.py."""
    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    wb_rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
          xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Q1 BRICE" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""
    sheet1 = """<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr"><is><t>initiative</t></is></c>
      <c r="B1" t="inlineStr"><is><t>owner</t></is></c>
      <c r="C1" t="inlineStr"><is><t>business_importance</t></is></c>
      <c r="D1" t="inlineStr"><is><t>reach</t></is></c>
      <c r="E1" t="inlineStr"><is><t>impact</t></is></c>
      <c r="F1" t="inlineStr"><is><t>confidence</t></is></c>
      <c r="G1" t="inlineStr"><is><t>effort</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>Design Review Automation</t></is></c>
      <c r="B2" t="inlineStr"><is><t>Maya Lin</t></is></c>
      <c r="C2"><v>5</v></c>
      <c r="D2"><v>5</v></c>
      <c r="E2"><v>2</v></c>
      <c r="F2"><v>0.9</v></c>
      <c r="G2"><v>2</v></c>
    </row>
  </sheetData>
</worksheet>"""
    with zipfile.ZipFile(xlsx_path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/worksheets/sheet1.xml", sheet1)


class TestDPMSkillsSuite(unittest.TestCase):
    def test_dpm_data_bridge_excel_and_chaining_to_brice(self) -> None:
        script = "dpm-data-bridge/scripts/dpm_ingest.py"
        if not (SKILLS_ROOT / script).exists():
            self.skipTest("dpm-data-bridge not installed")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            xlsx_file = tmp_dir / "roadmap.xlsx"
            out_csv = tmp_dir / "candidates.csv"
            create_sample_xlsx(xlsx_file)

            res = run_cli(
                script, "from-excel", str(xlsx_file), "--sheet", "Q1 BRICE", "--out", str(out_csv)
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(out_csv.exists())

            # Chain extracted CSV straight into brice-framework if present
            brice_script = "brice-framework/scripts/calculate_brice.py"
            if (SKILLS_ROOT / brice_script).exists():
                b_res = run_cli(brice_script, "score", str(out_csv), "--json")
                self.assertEqual(b_res.returncode, 0, b_res.stderr)
                data = json.loads(b_res.stdout)
                self.assertEqual(data["ranked_initiatives"][0]["brice_score"], 22.5)

    def test_retro_board_generation(self) -> None:
        script = "retro-board/scripts/generate_retro.py"
        if not (SKILLS_ROOT / script).exists():
            self.skipTest("retro-board not installed")

        with tempfile.TemporaryDirectory() as tmp:
            res = run_cli(
                script,
                "create",
                "--project",
                "Test Sprint",
                "--date",
                "2026-12-02",
                "--platform",
                "all",
                "--out-dir",
                tmp,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((Path(tmp) / "test-sprint-retro-2026-12-02-sheets.csv").exists())

    def test_five_whys_generation(self) -> None:
        script = "five-whys/scripts/generate_5whys.py"
        if not (SKILLS_ROOT / script).exists():
            self.skipTest("five-whys not installed")

        with tempfile.TemporaryDirectory() as tmp:
            res = run_cli(
                script,
                "create",
                "--topic",
                "Review Delays",
                "--date",
                "2026-12-02",
                "--platform",
                "all",
                "--out-dir",
                tmp,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((Path(tmp) / "review-delays-5whys-2026-12-02-sheets.csv").exists())

    def test_smart_goals_linter(self) -> None:
        script = "smart-framework/scripts/validate_smart.py"
        example = "smart-framework/examples/reduce-design-review-delays.md"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("smart-framework not installed")

        res = run_cli(script, str(SKILLS_ROOT / example), "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "PASS")

    def test_measure_results_evaluator(self) -> None:
        script = "measure-results/scripts/evaluate_results.py"
        example = "measure-results/examples/design-review-metrics.json"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("measure-results not installed")

        res = run_cli(script, "score", str(SKILLS_ROOT / example), "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["positive_outcomes"], 3)

    def test_critique_prep_validator(self) -> None:
        script = "critique-prep/scripts/validate_brief.py"
        example = "critique-prep/examples/brief-pass.md"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("critique-prep not installed")

        res = run_cli(script, str(SKILLS_ROOT / example), "--stage", "wireframe", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "READY")

    def test_handoff_qa(self) -> None:
        skill_dir = SKILLS_ROOT / "handoff-qa"
        if not skill_dir.exists():
            self.skipTest("handoff-qa not installed")
        for rel in (
            "SKILL.md",
            "README.md",
            "references/design-token-rules.md",
            "assets/handoff-manifest-template.md",
        ):
            self.assertTrue((skill_dir / rel).is_file(), f"Missing {rel} in handoff-qa")

    def test_a11y_audit_contrast(self) -> None:
        script = "a11y-audit/scripts/check_contrast.py"
        if not (SKILLS_ROOT / script).exists():
            self.skipTest("a11y-audit not installed")

        res = run_cli(script, "--fg", "#111827", "--bg", "#FFFFFF", "--type", "normal", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "PASS")

    def test_intake_triage_capacity(self) -> None:
        script = "intake-triage/scripts/capacity_calculator.py"
        example = "intake-triage/examples/roster-sprint-24.json"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("intake-triage not installed")

        res = run_cli(script, str(SKILLS_ROOT / example), "--size", "M", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "FITS_CAPACITY")

    def test_program_status_rollup_velocity(self) -> None:
        script = "program-status-rollup/scripts/parse_sprint_velocity.py"
        example = "program-status-rollup/examples/sprint-24-tasks.csv"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("program-status-rollup not installed")

        res = run_cli(script, str(SKILLS_ROOT / example), "--as-of", "2026-12-02", "--json")
        self.assertIn(res.returncode, (0, 1), res.stderr)
        data = json.loads(res.stdout)
        self.assertIsInstance(data, dict)

    def test_a11y_audit(self):
        script = "a11y-audit/scripts/audit_a11y.py"
        example = "a11y-audit/examples/sample-page.html"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("a11y-audit not installed")

        with tempfile.TemporaryDirectory() as tmpdir:
            res = run_cli(
                script,
                "web",
                str(SKILLS_ROOT / example),
                "--level",
                "AA",
                "--out-dir",
                tmpdir,
                "--json",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            data = json.loads(res.stdout)
            self.assertEqual(data["wcag_level"], "AA")
            self.assertGreater(len(data["alerts"]), 0)
            self.assertGreater(len(data["warnings"]), 0)

    def test_gantt_chart_generation(self):
        script = "gantt-chart/scripts/generate_gantt.py"
        example = "gantt-chart/examples/design-system-rollout.json"
        if not (SKILLS_ROOT / script).exists() or not (SKILLS_ROOT / example).exists():
            self.skipTest("gantt-chart not installed")

        with tempfile.TemporaryDirectory() as tmpdir:
            res = run_cli(
                script,
                "--platform",
                "all",
                "--scale",
                "weeks",
                "--input",
                str(SKILLS_ROOT / example),
                "--out-dir",
                tmpdir,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            out_files = {p.name for p in Path(tmpdir).iterdir()}
            self.assertIn("design-system-v2-0-token-component-rollout-timeline.svg", out_files)
            self.assertIn("design-system-v2-0-token-component-rollout-gantt.xlsx", out_files)
            self.assertIn("design-system-v2-0-token-component-rollout-gantt.docx", out_files)
            self.assertIn("design-system-v2-0-token-component-rollout-gantt.pptx", out_files)
            self.assertIn("design-system-v2-0-token-component-rollout-google-sheets.csv", out_files)
            self.assertIn("design-system-v2-0-token-component-rollout-google-docs.md", out_files)
            self.assertIn("design-system-v2-0-token-component-rollout-google-slides.pptx", out_files)

    def test_daily_digest_configure_schedule_render_and_payloads(self) -> None:
        script = "daily-digest/scripts/build_digest.py"
        sample = SKILLS_ROOT / "daily-digest/examples/sample-morning-data.json"
        if not (SKILLS_ROOT / script).exists():
            self.skipTest("daily-digest not installed")

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)

            # 1. configure
            res_cfg = run_cli(
                script,
                "configure",
                "--email",
                "gmail",
                "--tasks",
                "linear",
                "--calendar",
                "google-calendar",
                "--vcs",
                "github",
                "--repos",
                "acme/design-system,acme/checkout-web",
                "--delivery",
                "teams",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_cfg.returncode, 0, res_cfg.stderr)
            cfg_path = out_dir / "digest-config.json"
            self.assertTrue(cfg_path.exists())
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            self.assertEqual(cfg["email_platform"], "gmail")
            self.assertEqual(cfg["tasks_platform"], "linear")
            self.assertEqual(cfg["calendar_platform"], "google-calendar")
            self.assertEqual(cfg["vcs_platform"], "github")
            self.assertEqual(cfg["tracked_repos"], ["acme/design-system", "acme/checkout-web"])
            self.assertEqual(cfg["delivery_channel"], "teams")
            self.assertEqual(cfg["mode"], "read-only")

            # 2. enable-schedule (without --install)
            res_sched = run_cli(
                script,
                "enable-schedule",
                "--time",
                "07:30",
                "--days",
                "weekdays",
                "--agent-cmd",
                "claude",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_sched.returncode, 0, res_sched.stderr)
            self.assertTrue(
                ("crontab" in res_sched.stdout.lower())
                or ("launchagent" in res_sched.stdout.lower())
                or ("schtasks" in res_sched.stdout.lower()),
                res_sched.stdout,
            )

            # 3. render
            res_ren = run_cli(
                script,
                "render",
                "--input",
                str(sample),
                "--delivery",
                "local",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_ren.returncode, 0, res_ren.stderr)
            md_path = out_dir / "daily-digest-2026-12-08.md"
            self.assertTrue(md_path.exists())
            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("### `acme/design-system`", md_text)
            self.assertIn("### `acme/checkout-web`", md_text)

            # 4. format_for_platform for teams, slack, google-chat, discord
            sys.path.insert(0, str(SKILLS_ROOT / "daily-digest/scripts"))
            try:
                import build_digest  # type: ignore[import-not-found]

                for channel, expected_key in [
                    ("teams", "attachments"),
                    ("slack", "text"),
                    ("google-chat", "text"),
                    ("discord", "content"),
                ]:
                    _, payload = build_digest.format_for_platform(md_text, channel, "Morning Digest")
                    self.assertIn(expected_key, payload)
            finally:
                sys.path.pop(0)

    def test_project_knowledge_configure_query_and_incremental_refresh(self) -> None:
        script = "project-knowledge/scripts/project_kb.py"
        sample_dir = SKILLS_ROOT / "project-knowledge/examples/sample-project"
        self.assertTrue((SKILLS_ROOT / script).exists())
        self.assertTrue(sample_dir.exists())

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            kb_dir = tmp_dir / "kb"
            out_dir = tmp_dir / "outputs"
            kb_dir.mkdir(parents=True, exist_ok=True)
            for f in sample_dir.iterdir():
                if f.is_file():
                    (kb_dir / f.name).write_bytes(f.read_bytes())

            res_cfg = run_cli(
                script,
                "configure",
                "--folders",
                str(kb_dir),
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_cfg.returncode, 0, res_cfg.stderr)
            self.assertTrue((out_dir / "kb-config.json").exists())
            self.assertTrue((out_dir / "knowledge-index.json").exists())

            res_q1 = run_cli(
                script,
                "query",
                "February 15 target launch guest checkout",
                "--json",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_q1.returncode, 0, res_q1.stderr)
            data1 = json.loads(res_q1.stdout)
            self.assertGreater(data1["match_count"], 0)
            citations1 = [r["citation"] for r in data1["results"]]
            self.assertTrue(
                any(c.startswith("[q1-checkout-prd.md — Section:") for c in citations1),
                f"Expected pinpoint citation from q1-checkout-prd.md, got {citations1}",
            )

            # Incremental refresh: add a new .md file and query immediately
            new_note = kb_dir / "2026-12-10-design-sync.md"
            new_note.write_text(
                "# Design Sync\n\n## Payment Telemetry\n\nAdded telemetry event checkout_express_tap for Apple Pay.\n",
                encoding="utf-8",
            )
            res_q2 = run_cli(
                script,
                "query",
                "checkout_express_tap telemetry",
                "--json",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_q2.returncode, 0, res_q2.stderr)
            data2 = json.loads(res_q2.stdout)
            self.assertEqual(data2["index_refresh_stats"]["added"], 1)
            citations2 = [r["citation"] for r in data2["results"]]
            self.assertIn("[2026-12-10-design-sync.md — Section: Payment Telemetry]", citations2)

            # Incremental purge: delete the file and query again
            new_note.unlink()
            res_q3 = run_cli(
                script,
                "query",
                "checkout_express_tap telemetry",
                "--json",
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(res_q3.returncode, 0, res_q3.stderr)
            data3 = json.loads(res_q3.stdout)
            self.assertEqual(data3["index_refresh_stats"]["removed"], 1)
            self.assertEqual(data3["match_count"], 0)

    def test_ui_screenshot_auditor(self):
        script = SKILLS_ROOT / "ui-screenshot" / "scripts" / "audit_screenshots.py"
        manifest = SKILLS_ROOT / "ui-screenshot" / "assets" / "sample-manifest.json"
        screenshots_dir = SKILLS_ROOT / "ui-screenshot" / "assets" / "sample-screenshots"
        res = run_cli(
            script,
            "--manifest",
            str(manifest),
            "--dir",
            str(screenshots_dir),
            "--format",
            "json",
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "pass")
        self.assertEqual(data["total"], 3)
        self.assertEqual(data["passed"], 3)
        self.assertEqual(data["failed"], 0)

    def test_glossary_builder(self):
        script = "glossary/scripts/build_glossary.py"
        base = "glossary/assets/sample-glossary.json"
        updates = "glossary/assets/sample-updates.txt"
        if not (SKILLS_ROOT / script).exists():
            self.skipTest("glossary not installed")

        with tempfile.TemporaryDirectory() as tmpdir:
            res = run_cli(
                script,
                "--input",
                str(SKILLS_ROOT / base),
                "--merge",
                str(SKILLS_ROOT / updates),
                "--out-dir",
                tmpdir,
                "--formats",
                "md,json,txt",
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            out = Path(tmpdir)
            md_text = (out / "GLOSSARY.md").read_text(encoding="utf-8")
            self.assertIn("[A](#a)", md_text)
            self.assertIn("### RAG (Red/Amber/Green)", md_text)
            self.assertIn("### Handoff QA", md_text)

            json_data = json.loads((out / "glossary.json").read_text(encoding="utf-8"))
            self.assertEqual(json_data["term_count"], 6)
            slugs = {t["term"]: t for t in json_data["terms"]}
            self.assertEqual(slugs["RAG (Red/Amber/Green)"]["slug"], "rag-redambergreen")
            self.assertEqual(slugs["RAG (Red/Amber/Green)"]["anchor"], "#rag-redambergreen")

            txt_text = (out / "glossary.txt").read_text(encoding="utf-8")
            self.assertIn("=== A ===", txt_text)
            self.assertIn("Handoff QA — ", txt_text)

            check_res = run_cli(
                script,
                "--input",
                str(out / "glossary.json"),
                "--check",
            )
            self.assertEqual(check_res.returncode, 0, check_res.stderr)

    def test_figma_comment_triage_script(self):
        script = REPO_ROOT / "dpm-skills" / "figma-comment-triage" / "scripts" / "triage_comments.py"
        comments = REPO_ROOT / "dpm-skills" / "figma-comment-triage" / "examples" / "sample-comments.json"
        ledger = REPO_ROOT / "dpm-skills" / "figma-comment-triage" / "examples" / "previous-ledger.json"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_ledger = Path(tmpdir) / "updated-ledger.json"
            res = run_cli(
                script,
                str(comments),
                "--ledger",
                str(ledger),
                "--out-ledger",
                str(out_ledger),
                "--json",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            data = json.loads(res.stdout)

            self.assertEqual(data["skipped"]["noise"], 4)
            self.assertEqual(data["skipped"]["out_of_scope"], 0)
            self.assertEqual(len(data["conflicts"]), 1)
            self.assertEqual(data["conflicts"][0]["frame"], "Promo Code")
            self.assertEqual(len(data["reopened"]), 1)
            self.assertEqual(data["reopened"][0]["id"], "c-401")
            self.assertEqual(len(data["disappeared"]), 1)
            self.assertEqual(data["disappeared"][0]["id"], "c-999")
            self.assertIn("disappeared", data["disappeared"][0]["flag"])

            blocker_ids = {i["id"]: i for i in data["tiers"]["Blockers"]}
            self.assertIn("c-101", blocker_ids)
            self.assertTrue(blocker_ids["c-101"]["aging_flag"])
            self.assertNotIn("c-201-r1", blocker_ids)

            self.assertIn("4 items last run — 1 resolved, 1 still open, 3 new", data["closure_summary"])
            self.assertTrue(out_ledger.exists())


if __name__ == "__main__":
    unittest.main()
