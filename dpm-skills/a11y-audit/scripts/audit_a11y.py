#!/usr/bin/env python3
"""
WCAG 2.2 Accessibility Auditor for Figma File/Frame URLs and Live Web Pages.
Uses only Python standard library modules for zero-dependency portability.

Usage:
    python3 scripts/audit_a11y.py web https://example.com --level AA --out-dir ./outputs
    python3 scripts/audit_a11y.py web examples/sample-page.html --level AAA --out-dir ./outputs
    FIGMA_ACCESS_TOKEN=... python3 scripts/audit_a11y.py figma "https://www.figma.com/design/KEY/Name?node-id=1-2" --level AA
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

NAMED_COLORS: dict[str, tuple[int, int, int]] = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
    "red": (255, 0, 0),
    "green": (0, 128, 0),
    "blue": (0, 0, 255),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
    "silver": (192, 192, 192),
    "navy": (0, 0, 128),
    "yellow": (255, 255, 0),
    "orange": (255, 165, 0),
    "purple": (128, 0, 128),
}

DECORATIVE_FONT_KEYWORDS = (
    "script",
    "handwriting",
    "cursive",
    "brush",
    "display",
    "comic",
    "condensed",
    "pixel",
    "gothic",
)

GENERIC_LINK_TEXT = {"click here", "here", "read more", "learn more", "more", "link"}


def parse_css_color(raw: str) -> tuple[int, int, int] | None:
    val = raw.strip().lower()
    if val in NAMED_COLORS:
        return NAMED_COLORS[val]
    hex_match = re.match(r"^#([0-9a-f]{3}|[0-9a-f]{6})$", val)
    if hex_match:
        h = hex_match.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    rgb_match = re.match(r"^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", val)
    if rgb_match:
        return (int(rgb_match.group(1)), int(rgb_match.group(2)), int(rgb_match.group(3)))
    return None


def figma_color_to_rgb(color_dict: dict[str, float]) -> tuple[int, int, int]:
    return (
        round(color_dict.get("r", 0.0) * 255),
        round(color_dict.get("g", 0.0) * 255),
        round(color_dict.get("b", 0.0) * 255),
    )


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = channel(rgb[0]), channel(rgb[1]), channel(rgb[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def evaluate_contrast_finding(
    level: str,
    ratio: float,
    is_large_text: bool,
    location: str,
    fg_hex: str,
    bg_hex: str,
    font_desc: str,
    alerts: list[dict[str, str]],
    warnings: list[dict[str, str]],
) -> None:
    if level == "A":
        if ratio < 4.5:
            warnings.append(
                {
                    "wcag": "1.4.3 Contrast (Minimum - AA Reference)",
                    "location": location,
                    "detail": f"Contrast {ratio}:1 ({fg_hex} on {bg_hex}, {font_desc}) passes Level A (no numeric minimum) but falls below Level AA (4.5:1).",
                    "remediation": "Increase contrast to at least 4.5:1 to meet modern Level AA expectations.",
                }
            )
        return

    if level == "AA":
        req = 3.0 if is_large_text else 4.5
        aaa_req = 4.5 if is_large_text else 7.0
        if ratio < req:
            alerts.append(
                {
                    "wcag": "1.4.3 Contrast (Minimum - Level AA)",
                    "location": location,
                    "detail": f"Contrast is {ratio}:1 ({fg_hex} on {bg_hex}, {font_desc}), below the required {req}:1 minimum.",
                    "remediation": f"Darken foreground or lighten background to reach >= {req}:1.",
                }
            )
        elif ratio < aaa_req:
            warnings.append(
                {
                    "wcag": "1.4.6 Contrast (Enhanced - Level AAA)",
                    "location": location,
                    "detail": f"Contrast is {ratio}:1 ({fg_hex} on {bg_hex}), which passes AA ({req}:1) but misses AAA ({aaa_req}:1).",
                    "remediation": f"Consider boosting contrast to >= {aaa_req}:1 for enhanced readability.",
                }
            )
    elif level == "AAA":
        req = 4.5 if is_large_text else 7.0
        if ratio < req:
            alerts.append(
                {
                    "wcag": "1.4.6 Contrast (Enhanced - Level AAA)",
                    "location": location,
                    "detail": f"Contrast is {ratio}:1 ({fg_hex} on {bg_hex}, {font_desc}), below the required {req}:1 AAA threshold.",
                    "remediation": f"Adjust foreground/background colors to achieve >= {req}:1.",
                }
            )


class WebA11yHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.has_title = False
        self.title_text = ""
        self.in_title = False
        self.has_main = False
        self.headings: list[tuple[int, str]] = []
        self.current_heading: int | None = None
        self.heading_buf: list[str] = []
        self.images: list[dict[str, Any]] = []
        self.labels_for: set[str] = set()
        self.all_ids: set[str] = set()
        self.inputs: list[dict[str, Any]] = []
        self.interactive: list[dict[str, Any]] = []
        self.current_interactive: dict[str, Any] | None = None
        self.aria_refs: list[tuple[str, str, str]] = []
        self.positive_tabindex: list[tuple[str, str]] = []
        self.style_nodes: list[dict[str, str]] = []
        self.current_style_node: dict[str, str] | None = None

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {k.lower(): (v if v is not None else "") for k, v in attrs_list}
        if "id" in attrs and attrs["id"]:
            self.all_ids.add(attrs["id"])

        if tag == "html":
            self.html_lang = attrs.get("lang", "").strip()
        elif tag == "title":
            self.has_title = True
            self.in_title = True
        elif tag == "main" or attrs.get("role") == "main":
            self.has_main = True
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.current_heading = int(tag[1])
            self.heading_buf = []
        elif tag == "img":
            self.images.append(
                {
                    "src": attrs.get("src", "(inline/no src)"),
                    "has_alt": "alt" in attrs,
                    "alt": attrs.get("alt", ""),
                    "role": attrs.get("role", ""),
                }
            )
        elif tag == "label" and attrs.get("for"):
            self.labels_for.add(attrs["for"])
        elif tag in {"input", "select", "textarea"}:
            if attrs.get("type", "").lower() not in {"hidden", "submit", "button", "reset"}:
                self.inputs.append(
                    {
                        "tag": tag,
                        "type": attrs.get("type", "text"),
                        "id": attrs.get("id", ""),
                        "name": attrs.get("name", ""),
                        "aria_label": attrs.get("aria-label", "").strip(),
                        "aria_labelledby": attrs.get("aria-labelledby", "").strip(),
                        "title": attrs.get("title", "").strip(),
                    }
                )
        elif tag in {"a", "button"}:
            self.current_interactive = {
                "tag": tag,
                "href": attrs.get("href", ""),
                "aria_label": attrs.get("aria-label", "").strip(),
                "aria_labelledby": attrs.get("aria-labelledby", "").strip(),
                "text": "",
            }

        for ref_attr in ("aria-labelledby", "aria-describedby"):
            if attrs.get(ref_attr):
                for target_id in attrs[ref_attr].split():
                    self.aria_refs.append((tag, ref_attr, target_id))

        if attrs.get("tabindex"):
            try:
                if int(attrs["tabindex"]) > 0:
                    self.positive_tabindex.append((tag, attrs["tabindex"]))
            except ValueError:
                pass

        if attrs.get("style"):
            self.current_style_node = {"tag": tag, "style": attrs["style"], "text": ""}

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data
        if self.current_heading is not None:
            self.heading_buf.append(data)
        if self.current_interactive is not None:
            self.current_interactive["text"] += data
        if self.current_style_node is not None:
            self.current_style_node["text"] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"} and self.current_heading is not None:
            self.headings.append((self.current_heading, "".join(self.heading_buf).strip()))
            self.current_heading = None
        elif tag in {"a", "button"} and self.current_interactive is not None:
            self.interactive.append(self.current_interactive)
            self.current_interactive = None
        if self.current_style_node is not None and self.current_style_node["tag"] == tag:
            self.style_nodes.append(self.current_style_node)
            self.current_style_node = None


def parse_inline_css(style_str: str) -> dict[str, str]:
    props: dict[str, str] = {}
    for decl in style_str.split(";"):
        if ":" in decl:
            k, v = decl.split(":", 1)
            props[k.strip().lower()] = v.strip()
    return props


def audit_web_source(target: str, level: str) -> dict[str, Any]:
    path_candidate = Path(target)
    if path_candidate.exists() and path_candidate.is_file():
        html_content = path_candidate.read_text(encoding="utf-8", errors="replace")
    else:
        req = urllib.request.Request(
            target, headers={"User-Agent": "DPM-A11y-Audit/1.0 (+WCAG-2.2)"}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html_content = resp.read().decode("utf-8", errors="replace")

    parser = WebA11yHTMLParser()
    parser.feed(html_content)

    alerts: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    # 1. Document metadata checks (Level A)
    if not parser.html_lang:
        alerts.append(
            {
                "wcag": "3.1.1 Language of Page (Level A)",
                "location": "<html>",
                "detail": "Missing or empty 'lang' attribute on the root <html> element.",
                "remediation": 'Add a valid BCP 47 language code, e.g., <html lang="en">.',
            }
        )

    if not parser.has_title or not parser.title_text.strip():
        alerts.append(
            {
                "wcag": "2.4.2 Page Titled (Level A)",
                "location": "<head><title>",
                "detail": "Document is missing a descriptive <title> element.",
                "remediation": "Add a concise, descriptive <title> describing the page purpose.",
            }
        )

    if not parser.has_main:
        warnings.append(
            {
                "wcag": "1.3.1 Info and Relationships (Best Practice)",
                "location": "<body>",
                "detail": 'No <main> landmark or role="main" container detected.',
                "remediation": "Wrap primary page content in a <main> landmark for screen reader navigation.",
            }
        )

    # 2. Image alt text checks (Level A)
    for img in parser.images:
        if not img["has_alt"] and img["role"] != "presentation":
            alerts.append(
                {
                    "wcag": "1.1.1 Non-text Content (Level A)",
                    "location": f'<img src="{img["src"]}">',
                    "detail": "Image element is missing an 'alt' attribute.",
                    "remediation": 'Add descriptive alt="..." text, or alt="" if purely decorative.',
                }
            )

    # 3. Form input labeling (Level A)
    for inp in parser.inputs:
        has_label = bool(
            (inp["id"] and inp["id"] in parser.labels_for)
            or inp["aria_label"]
            or inp["aria_labelledby"]
            or inp["title"]
        )
        if not has_label:
            ident = inp["id"] or inp["name"] or inp["type"]
            alerts.append(
                {
                    "wcag": "1.3.1 / 4.1.2 Form Control Labeling (Level A)",
                    "location": f'<{inp["tag"]} ({ident})>',
                    "detail": "Form input has no associated <label>, aria-label, or aria-labelledby.",
                    "remediation": "Associate a visible <label for='...'> or add an explicit aria-label.",
                }
            )

    # 4. Interactive links & buttons (Level A)
    for el in parser.interactive:
        visible_text = " ".join(el["text"].split())
        acc_name = el["aria_label"] or visible_text
        if not acc_name and not el["aria_labelledby"]:
            alerts.append(
                {
                    "wcag": "4.1.2 Name, Role, Value (Level A)",
                    "location": f'<{el["tag"]}>',
                    "detail": f'Interactive <{el["tag"]}> element has no accessible text or aria-label.',
                    "remediation": "Add visible button/link text or a descriptive aria-label attribute.",
                }
            )
        elif el["tag"] == "a" and visible_text.lower() in GENERIC_LINK_TEXT and not el["aria_label"]:
            warnings.append(
                {
                    "wcag": "2.4.4 Link Purpose (In Context)",
                    "location": f'<a href="{el["href"]}">{visible_text}</a>',
                    "detail": f'Generic link text "{visible_text}" lacks standalone context for screen reader link lists.',
                    "remediation": "Use descriptive link text explaining the destination.",
                }
            )

    # 5. Broken ARIA ID references
    for tag, ref_attr, target_id in parser.aria_refs:
        if target_id not in parser.all_ids:
            alerts.append(
                {
                    "wcag": "4.1.2 Name, Role, Value (Level A)",
                    "location": f'<{tag} {ref_attr}="{target_id}">',
                    "detail": f'{ref_attr} references missing DOM id "{target_id}".',
                    "remediation": f'Ensure an element with id="{target_id}" exists in the DOM.',
                }
            )

    # 6. Heading order & positive tabindex warnings
    h1_count = sum(1 for lvl, _ in parser.headings if lvl == 1)
    if h1_count == 0:
        warnings.append(
            {
                "wcag": "1.3.1 / 2.4.6 Heading Structure",
                "location": "Document Headings",
                "detail": "No <h1> heading found on the page.",
                "remediation": "Include a single primary <h1> heading introducing the page topic.",
            }
        )

    prev_lvl = 0
    for lvl, text in parser.headings:
        if prev_lvl and lvl > prev_lvl + 1:
            warnings.append(
                {
                    "wcag": "1.3.1 Heading Hierarchy",
                    "location": f"<h{lvl}>{text[:40]}</h{lvl}>",
                    "detail": f"Heading level skipped from <h{prev_lvl}> to <h{lvl}>.",
                    "remediation": f"Use sequential heading levels (<h{prev_lvl + 1}>) to preserve outline structure.",
                }
            )
        prev_lvl = lvl

    for tag, idx_val in parser.positive_tabindex:
        warnings.append(
            {
                "wcag": "2.4.3 Focus Order",
                "location": f'<{tag} tabindex="{idx_val}">',
                "detail": f'Positive tabindex="{idx_val}" overrides natural DOM tab order.',
                "remediation": 'Use tabindex="0" or native semantic controls instead of positive tabindex values.',
            }
        )

    # 7. Inline CSS color contrast & font size checks
    for node in parser.style_nodes:
        css = parse_inline_css(node["style"])
        fg = parse_css_color(css["color"]) if "color" in css else None
        bg = parse_css_color(css["background-color"]) if "background-color" in css else None
        font_px = 16.0
        if "font-size" in css:
            m = re.match(r"^(\d+(?:\.\d+)?)px$", css["font-size"].lower())
            if m:
                font_px = float(m.group(1))
        if font_px < 10.0:
            alerts.append(
                {
                    "wcag": "1.4.4 Resize Text / Legibility",
                    "location": f'<{node["tag"]}> ({node["text"][:30].strip()})',
                    "detail": f"Font size is {font_px}px (below 10px minimum legibility threshold).",
                    "remediation": "Increase font size to at least 14px–16px for readable UI/body text.",
                }
            )
        elif font_px < 14.0:
            warnings.append(
                {
                    "wcag": "Typography Best Practice",
                    "location": f'<{node["tag"]}> ({node["text"][:30].strip()})',
                    "detail": f"Font size is {font_px}px (smaller than recommended 14px–16px body size).",
                    "remediation": "Consider increasing font size to 16px for primary body copy.",
                }
            )

        if fg and bg:
            is_bold = css.get("font-weight", "") in {"bold", "700", "800", "900"}
            is_large = font_px >= 24.0 or (font_px >= 18.66 and is_bold)
            ratio = contrast_ratio(fg, bg)
            evaluate_contrast_finding(
                level,
                ratio,
                is_large,
                f'<{node["tag"]}> "{node["text"][:30].strip()}"',
                rgb_to_hex(fg),
                rgb_to_hex(bg),
                f"{font_px}px",
                alerts,
                warnings,
            )

    return {
        "source_type": "web",
        "target": target,
        "wcag_level": level,
        "alerts": alerts,
        "warnings": warnings,
    }


def extract_figma_file_and_node(figma_url: str) -> tuple[str, str | None]:
    parsed = urllib.parse.urlparse(figma_url)
    parts = [p for p in parsed.path.split("/") if p]
    file_key = ""
    for idx, seg in enumerate(parts):
        if seg in {"file", "design"} and idx + 1 < len(parts):
            file_key = parts[idx + 1]
            break
    if not file_key:
        raise ValueError("Could not extract Figma file key from URL (expected /file/<KEY>/ or /design/<KEY>/).")
    qs = urllib.parse.parse_qs(parsed.query)
    node_id = qs.get("node-id", [None])[0]
    if node_id:
        node_id = node_id.replace("-", ":")
    return file_key, node_id


def get_solid_fill_rgb(node: dict[str, Any]) -> tuple[int, int, int] | None:
    for fill in node.get("fills", []):
        if fill.get("visible", True) and fill.get("type") == "SOLID" and "color" in fill:
            opacity = fill.get("opacity", 1.0)
            if opacity >= 0.85:
                return figma_color_to_rgb(fill["color"])
    return None


def has_image_or_gradient_fill(node: dict[str, Any]) -> bool:
    for fill in node.get("fills", []):
        if fill.get("visible", True) and fill.get("type") in {
            "IMAGE",
            "GRADIENT_LINEAR",
            "GRADIENT_RADIAL",
        }:
            return True
    return False


def walk_figma_tree(
    node: dict[str, Any],
    inherited_bg: tuple[int, int, int],
    uncertain_bg: bool,
    level: str,
    alerts: list[dict[str, str]],
    warnings: list[dict[str, str]],
) -> None:
    solid_bg = get_solid_fill_rgb(node)
    current_bg = solid_bg if solid_bg is not None else inherited_bg
    current_uncertain = True if has_image_or_gradient_fill(node) else (False if solid_bg else uncertain_bg)

    if node.get("type") == "TEXT":
        layer_name = node.get("name", "Text Layer")
        chars = node.get("characters", "").strip()
        style = node.get("style", {})
        font_size = float(style.get("fontSize", 16))
        font_weight = int(style.get("fontWeight", 400))
        font_family = style.get("fontFamily", "Unknown")
        line_height_px = style.get("lineHeightPx")

        # 1. Font size checks
        if font_size < 10.0:
            alerts.append(
                {
                    "wcag": "1.4.4 Resize Text / Minimum Legibility",
                    "location": f'Figma Text "{layer_name}"',
                    "detail": f"Font size is {font_size}px ({font_family}), below 10px minimum legibility threshold.",
                    "remediation": "Increase font size to at least 14px–16px for UI/body text.",
                }
            )
        elif font_size < 14.0:
            warnings.append(
                {
                    "wcag": "Typography Best Practice",
                    "location": f'Figma Text "{layer_name}"',
                    "detail": f"Font size is {font_size}px ({font_family}), smaller than recommended 14px–16px body size.",
                    "remediation": "Consider increasing to 16px for primary body copy.",
                }
            )

        # 2. Font family legibility checks
        if any(kw in font_family.lower() for kw in DECORATIVE_FONT_KEYWORDS) and len(chars) > 40:
            warnings.append(
                {
                    "wcag": "1.4.8 Visual Presentation (Font Family Legibility)",
                    "location": f'Figma Text "{layer_name}"',
                    "detail": f'Display/script/condensed font "{font_family}" used on {len(chars)}-character block.',
                    "remediation": "Switch long-form text to a clean sans-serif or serif UI typeface.",
                }
            )

        # 3. Line height check
        if line_height_px and font_size > 0 and (line_height_px / font_size) < 1.35 and len(chars) > 60:
            warnings.append(
                {
                    "wcag": "1.4.8 Visual Presentation (Line Spacing)",
                    "location": f'Figma Text "{layer_name}"',
                    "detail": f"Line height ratio is {round(line_height_px / font_size, 2)}x (below 1.35x–1.5x recommended for multi-line copy).",
                    "remediation": "Increase line height to at least 1.5x font size for paragraph text.",
                }
            )

        # 4. Foreground vs. Background Contrast check
        fg_rgb = get_solid_fill_rgb(node)
        if fg_rgb:
            if current_uncertain:
                warnings.append(
                    {
                        "wcag": "1.4.3 / 1.4.6 Contrast Over Non-Solid Background",
                        "location": f'Figma Text "{layer_name}"',
                        "detail": f"Text ({rgb_to_hex(fg_rgb)}, {font_size}px) sits over an image or gradient fill; exact worst-case contrast cannot be computed statically.",
                        "remediation": "Add a solid/scrim backdrop or manually verify contrast at the lightest/darkest point.",
                    }
                )
            else:
                is_large = font_size >= 24.0 or (font_size >= 18.66 and font_weight >= 700)
                ratio = contrast_ratio(fg_rgb, current_bg)
                evaluate_contrast_finding(
                    level,
                    ratio,
                    is_large,
                    f'Figma Text "{layer_name}"',
                    rgb_to_hex(fg_rgb),
                    rgb_to_hex(current_bg),
                    f"{font_size}px {font_family}",
                    alerts,
                    warnings,
                )

    for child in node.get("children", []):
        if child.get("visible", True):
            walk_figma_tree(child, current_bg, current_uncertain, level, alerts, warnings)


def audit_figma_url(figma_url: str, level: str) -> dict[str, Any]:
    token = os.environ.get("FIGMA_ACCESS_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "FIGMA_ACCESS_TOKEN is not set. Export your Figma personal access token or use Figma MCP."
        )

    file_key, node_id = extract_figma_file_and_node(figma_url)
    if node_id:
        api_url = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={urllib.parse.quote(node_id)}"
    else:
        api_url = f"https://api.figma.com/v1/files/{file_key}"

    req = urllib.request.Request(api_url, headers={"X-Figma-Token": token})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    alerts: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    if node_id and "nodes" in payload:
        for node_entry in payload["nodes"].values():
            doc = node_entry.get("document")
            if doc:
                walk_figma_tree(doc, (255, 255, 255), False, level, alerts, warnings)
    elif "document" in payload:
        walk_figma_tree(payload["document"], (255, 255, 255), False, level, alerts, warnings)

    return {
        "source_type": "figma",
        "target": figma_url,
        "wcag_level": level,
        "alerts": alerts,
        "warnings": warnings,
    }


def render_markdown_report(result: dict[str, Any]) -> str:
    alerts = result["alerts"]
    warnings = result["warnings"]
    status = "PASS (0 Mandatory Alerts)" if not alerts else f"ACTION REQUIRED ({len(alerts)} Alerts)"

    lines = [
        f"# WCAG 2.2 Accessibility Audit Report (Level {result['wcag_level']})",
        "",
        f"* **Target ({result['source_type'].upper()}):** `{result['target']}`",
        f"* **Target Conformance Level:** **WCAG 2.2 Level {result['wcag_level']}**",
        f"* **Overall Status:** **{status}**",
        f"* **Summary Counts:** **{len(alerts)} Alerts** (Must Fix) | **{len(warnings)} Warnings** (Recommended)",
        "",
        f"## ALERTS — Must Address to Meet WCAG 2.2 Level {result['wcag_level']}",
    ]

    if not alerts:
        lines.append(f"* No mandatory WCAG Level {result['wcag_level']} violations detected.")
    else:
        for idx, item in enumerate(alerts, start=1):
            lines.extend(
                [
                    f"{idx}. **[ALERT] {item['wcag']}** — `{item['location']}`",
                    f"   * **Issue:** {item['detail']}",
                    f"   * **Required Fix:** {item['remediation']}",
                ]
            )

    lines.extend(
        [
            "",
            "## WARNINGS — Recommended Improvements (Not Required for Conformance)",
        ]
    )

    if not warnings:
        lines.append("* No additional best-practice warnings.")
    else:
        for idx, item in enumerate(warnings, start=1):
            lines.extend(
                [
                    f"{idx}. **[WARNING] {item['wcag']}** — `{item['location']}`",
                    f"   * **Observation:** {item['detail']}",
                    f"   * **Recommendation:** {item['remediation']}",
                ]
            )

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run WCAG 2.2 accessibility audit on Figma or Web URL.")
    parser.add_argument("mode", choices=["figma", "web"], help="Audit target type")
    parser.add_argument("target", help="Figma URL, Web URL, or local HTML file path")
    parser.add_argument(
        "--level",
        choices=["A", "AA", "AAA"],
        default="AA",
        help="Target WCAG 2.2 conformance level (default: AA)",
    )
    parser.add_argument("--out-dir", type=Path, default=Path("./outputs"), help="Report output directory")
    parser.add_argument("--json", action="store_true", help="Output JSON to stdout")
    args = parser.parse_args()

    try:
        if args.mode == "figma":
            result = audit_figma_url(args.target, args.level)
        else:
            result = audit_web_source(args.target, args.level)
    except Exception as exc:
        print(f"Audit Error: {exc}", file=sys.stderr)
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    report_path = args.out_dir / f"a11y-audit-{args.mode}-wcag-{args.level.lower()}-{date.today().isoformat()}.md"
    md_report = render_markdown_report(result)
    report_path.write_text(md_report, encoding="utf-8")

    if args.json:
        result["report_path"] = str(report_path.resolve())
        print(json.dumps(result, indent=2))
    else:
        print(md_report)
        print(f"Saved full audit report to: {report_path.resolve()}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
