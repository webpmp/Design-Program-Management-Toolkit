(() => {
  const REPO_OWNER = "webpmp";
  const REPO_NAME = "Design-Program-Management-Toolkit";
  const DEFAULT_BRANCH = "main";
  const SKILLS_PREFIX = "dpm-skills/";

  const TREE_API_URL = `https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/git/trees/${DEFAULT_BRANCH}?recursive=1`;
  const RAW_BASE_URL = `https://raw.githubusercontent.com/${REPO_OWNER}/${REPO_NAME}/${DEFAULT_BRANCH}/`;
  const FEEDBACK_FORM_BASE = "https://docs.google.com/forms/d/e/1FAIpQLSf8DPw4hEWqtxCCC06EXLWGSH4f6EMXIFJwFKWLAg1Fjzk0qw/viewform?usp=pp_url&entry.1616309740=";

  const EXCLUDED_NAMES = new Set([".DS_Store", "Thumbs.db", ".gitkeep"]);
  const EXCLUDED_SEGMENTS = new Set([".git", "__pycache__"]);

  const PHASE_ORDER = [
    "Data Prep & Ingestion",
    "Planning",
    "Execution",
    "Monitoring and Controlling",
    "Closure",
  ];

  const SKILL_PHASES = {
    "dpm-data-bridge": "Data Prep & Ingestion",
    "intake-triage": "Planning",
    "smart-framework": "Planning",
    "brice-framework": "Planning",
    "gantt-chart": "Planning",
    "project-knowledge": "Execution",
    "glossary": "Execution",
    "critique-prep": "Execution",
    "handoff-qa": "Execution",
    "a11y-audit": "Execution",
    "ui-screenshot": "Execution",
    "figma-comment-triage": "Execution",
    "program-status-rollup": "Monitoring and Controlling",
    "five-whys": "Monitoring and Controlling",
    "measure-results": "Monitoring and Controlling",
    "daily-digest": "Monitoring and Controlling",
    "retro-board": "Closure",
  };

  const skillsGrid = document.getElementById("skills-grid");
  const selectAllBtn = document.getElementById("select-all-btn");
  const clearBtn = document.getElementById("clear-btn");
  const selectedCountEl = document.getElementById("selected-count");
  const downloadSelectedBtn = document.getElementById("download-selected-btn");
  const downloadAllBtn = document.getElementById("download-all-btn");
  const statusBanner = document.getElementById("status-banner");
  const errorBanner = document.getElementById("error-banner");
  const errorMessageEl = document.getElementById("error-message");
  const retryBtn = document.getElementById("retry-btn");
  const phasePillsEl = document.getElementById("phase-pills");
  const phaseCountEl = document.getElementById("phase-count");

  /** @type {Array<{ slug: string, name: string, description: string, files: string[], phase?: string }>} */
  let discoveredSkills = [];
  /** @type {Set<string>} */
  const selectedSlugs = new Set();
  let activePhase = "All";
  let isBusy = false;

  function showStatus(message) {
    statusBanner.textContent = message;
    statusBanner.classList.remove("hidden");
  }

  function hideStatus() {
    statusBanner.classList.add("hidden");
    statusBanner.textContent = "";
  }

  function showError(message) {
    errorMessageEl.textContent = message;
    errorBanner.classList.remove("hidden");
  }

  function hideError() {
    errorBanner.classList.add("hidden");
    errorMessageEl.textContent = "";
  }

  function isExcludedPath(path) {
    const parts = path.split("/");
    const fileName = parts[parts.length - 1];
    if (EXCLUDED_NAMES.has(fileName) || fileName.endsWith(".pyc")) {
      return true;
    }
    return parts.some((segment) => EXCLUDED_SEGMENTS.has(segment));
  }

  function parseFrontmatter(markdown) {
    const match = markdown.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!match) {
      return {};
    }

    const yamlBlock = match[1];
    const result = {};
    const lines = yamlBlock.split(/\r?\n/);

    for (let i = 0; i < lines.length; i += 1) {
      const line = lines[i];
      const kvMatch = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
      if (!kvMatch) continue;

      const key = kvMatch[1].trim();
      let value = kvMatch[2].trim();

      if (value === "|-" || value === "|" || value === ">-" || value === ">") {
        const blockLines = [];
        while (i + 1 < lines.length && /^\s+/.test(lines[i + 1])) {
          i += 1;
          blockLines.push(lines[i].trim());
        }
        value = blockLines.join(" ").trim();
      } else {
        value = value.replace(/^["']|["']$/g, "");
      }

      if (key === "name" || key === "description") {
        result[key] = value;
      }
    }

    return result;
  }

  function formatSlugAsTitle(slug) {
    return slug
      .split("-")
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");
  }

  function splitSentences(text) {
    const sentences = [];
    let current = "";
    let depth = 0;

    for (let i = 0; i < text.length; i += 1) {
      const ch = text[i];
      if (ch === "(") depth += 1;
      if (ch === ")" && depth > 0) depth -= 1;
      current += ch;

      if (depth === 0 && (ch === "." || ch === "!" || ch === "?")) {
        const next = text[i + 1];
        const isPathDot = next === "/";
        const isEnd = i === text.length - 1 || next === " ";
        if (!isPathDot && isEnd) {
          const trimmed = current.trim();
          if (trimmed) sentences.push(trimmed);
          current = "";
        }
      }
    }

    const tail = current.trim();
    if (tail) sentences.push(tail);
    return sentences;
  }

  function splitTopLevelList(text) {
    const items = [];
    let current = "";
    let depth = 0;

    for (let i = 0; i < text.length; i += 1) {
      const ch = text[i];
      if (ch === "(") depth += 1;
      if (ch === ")" && depth > 0) depth -= 1;

      if (depth === 0 && ch === ",") {
        const trimmed = current.trim().replace(/^and\s+/i, "");
        if (trimmed) items.push(trimmed);
        current = "";
      } else {
        current += ch;
      }
    }

    const tail = current.trim().replace(/^and\s+/i, "").replace(/\.$/, "");
    if (tail) items.push(tail);
    return items;
  }

  function parseDescriptionSections(description) {
    const clean = (description || "").replace(/\s+/g, " ").trim();
    const sentences = splitSentences(clean);

    if (sentences.length <= 1) {
      return { isSimple: true, overview: clean, details: [], detailsTitle: "What it does", outputs: "", whenToUse: "" };
    }

    let whenToUse = "";
    const remaining = [];
    for (const sentence of sentences) {
      if (!whenToUse && /^use when(?:ever)?\b/i.test(sentence)) {
        whenToUse = sentence;
      } else {
        remaining.push(sentence);
      }
    }

    const overview = remaining.shift() || "";
    let outputs = "";
    const detailSentences = [];

    for (const sentence of remaining) {
      if (!outputs && /^(outputs?|produces?|saves?)\b/i.test(sentence)) {
        outputs = sentence;
      } else {
        detailSentences.push(sentence);
      }
    }

    const details = [];
    for (const sentence of detailSentences) {
      details.push(sentence);
    }

    if (details.length === 0 && !outputs && !whenToUse) {
      return { isSimple: true, overview: clean, details: [], detailsTitle: "What it does", outputs: "", whenToUse: "" };
    }

    return {
      isSimple: false,
      overview,
      details,
      detailsTitle: "What it does",
      outputs,
      whenToUse
    };
  }

  async function fetchSkillMetadata(slug) {
    const url = `${RAW_BASE_URL}${SKILLS_PREFIX}${slug}/SKILL.md`;
    try {
      const response = await fetch(url);
      if (!response.ok) {
        return {
          name: formatSlugAsTitle(slug),
          description: "Design Program Management skill (metadata unavailable)."
        };
      }
      const text = await response.text();
      const meta = parseFrontmatter(text);
      return {
        name: meta.name || formatSlugAsTitle(slug),
        description: meta.description || "Design Program Management skill."
      };
    } catch {
      return {
        name: formatSlugAsTitle(slug),
        description: "Design Program Management skill (metadata unavailable)."
      };
    }
  }

  function updateControls() {
    const total = discoveredSkills.length;
    const count = selectedSlugs.size;

    selectedCountEl.textContent = total === 0
      ? "No skills available"
      : `${count} of ${total} selected`;

    selectAllBtn.disabled = isBusy || total === 0 || count === total;
    clearBtn.disabled = isBusy || count === 0;
    downloadSelectedBtn.disabled = isBusy || count === 0;
    downloadAllBtn.disabled = isBusy || total === 0;
  }

  function renderPhaseFilter(visibleCount, totalCount) {
    if (!phasePillsEl || !phaseCountEl) return;
    phasePillsEl.innerHTML = "";

    const phases = ["All", ...PHASE_ORDER];
    for (const phase of phases) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `phase-pill${activePhase === phase ? " active" : ""}`;
      btn.textContent = phase;
      btn.setAttribute("aria-pressed", String(activePhase === phase));
      btn.addEventListener("click", () => {
        activePhase = phase;
        renderSkills();
      });
      phasePillsEl.appendChild(btn);
    }

    phaseCountEl.textContent = totalCount > 0
      ? `Showing ${visibleCount} of ${totalCount} skills`
      : "";
  }

  function renderSkills() {
    skillsGrid.innerHTML = "";

    const filteredSkills = activePhase === "All"
      ? discoveredSkills
      : discoveredSkills.filter((skill) => (SKILL_PHASES[skill.slug] || skill.phase) === activePhase);

    renderPhaseFilter(filteredSkills.length, discoveredSkills.length);

    for (const skill of filteredSkills) {
      const skillPhase = SKILL_PHASES[skill.slug] || skill.phase;
      const isSelected = selectedSlugs.has(skill.slug);

      const label = document.createElement("label");
      label.className = `skill-card${isSelected ? " selected" : ""}`;
      label.htmlFor = `skill-${skill.slug}`;

      const rateLink = document.createElement("a");
      rateLink.className = "skill-rate-link";
      rateLink.href = `${FEEDBACK_FORM_BASE}${encodeURIComponent(skill.slug)}`;
      rateLink.target = "_blank";
      rateLink.rel = "noopener noreferrer";
      rateLink.textContent = "★ Rate";
      rateLink.title = "Rate this skill";
      rateLink.setAttribute("aria-label", `Rate ${skill.name}`);
      rateLink.addEventListener("click", (e) => {
        e.stopPropagation();
      });
      label.appendChild(rateLink);

      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.id = `skill-${skill.slug}`;
      checkbox.className = "skill-checkbox";
      checkbox.checked = isSelected;
      checkbox.disabled = isBusy;
      checkbox.addEventListener("change", () => {
        if (checkbox.checked) {
          selectedSlugs.add(skill.slug);
        } else {
          selectedSlugs.delete(skill.slug);
        }
        label.classList.toggle("selected", checkbox.checked);
        updateControls();
      });

      const header = document.createElement("div");
      header.className = "skill-card-header";

      const badgeLink = document.createElement("a");
      badgeLink.className = "skill-badge-link";
      badgeLink.href = `https://github.com/webpmp/Design-Program-Management-Toolkit/blob/main/dpm-skills/${skill.slug}/README.md`;
      badgeLink.target = "_blank";
      badgeLink.rel = "noopener noreferrer";
      badgeLink.setAttribute("aria-label", `View ${skill.name} README on GitHub`);
      badgeLink.addEventListener("click", (e) => {
        e.stopPropagation();
      });

      const badge = document.createElement("img");
      badge.className = "skill-badge";
      badge.src = `assets/badge-${skill.slug}.png`;
      badge.alt = "";
      badge.setAttribute("aria-hidden", "true");
      badgeLink.appendChild(badge);
      header.appendChild(badgeLink);

      const heading = document.createElement("div");
      heading.className = "skill-heading";

      const nameEl = document.createElement("span");
      nameEl.className = "skill-name";
      nameEl.textContent = skill.name;
      heading.appendChild(nameEl);

      if (skill.slug && skill.slug !== skill.name) {
        const slugEl = document.createElement("span");
        slugEl.className = "skill-slug";
        slugEl.textContent = skill.slug;
        heading.appendChild(slugEl);
      }

      if (skillPhase) {
        const phaseEl = document.createElement("span");
        phaseEl.className = "skill-phase-badge";
        phaseEl.textContent = skillPhase;
        heading.appendChild(phaseEl);
      }

      const sections = parseDescriptionSections(skill.description);

      header.appendChild(heading);
      header.appendChild(checkbox);
      label.appendChild(header);

      const bodyEl = document.createElement("div");
      bodyEl.className = "skill-description";

      if (sections.overview) {
        const overviewSection = document.createElement("div");
        overviewSection.className = "skill-section";
        const overviewHeading = document.createElement("span");
        overviewHeading.className = "skill-section-title";
        overviewHeading.textContent = "Overview";
        overviewSection.appendChild(overviewHeading);

        const p = document.createElement("p");
        p.className = "skill-overview";
        p.textContent = sections.overview;
        overviewSection.appendChild(p);
        bodyEl.appendChild(overviewSection);
      }

      if (!sections.isSimple) {

        if (sections.details.length > 0) {
          const section = document.createElement("div");
          section.className = "skill-section";
          const heading = document.createElement("span");
          heading.className = "skill-section-title";
          heading.textContent = sections.detailsTitle;
          section.appendChild(heading);

          if (sections.details.length === 1) {
            const p = document.createElement("p");
            p.className = "skill-section-text";
            p.textContent = sections.details[0];
            section.appendChild(p);
          } else {
            const ul = document.createElement("ul");
            ul.className = "skill-bullets";
            for (const item of sections.details) {
              const li = document.createElement("li");
              li.textContent = item;
              ul.appendChild(li);
            }
            section.appendChild(ul);
          }
          bodyEl.appendChild(section);
        }

        if (sections.outputs) {
          const section = document.createElement("div");
          section.className = "skill-section";
          const heading = document.createElement("span");
          heading.className = "skill-section-title";
          heading.textContent = "Outputs";
          section.appendChild(heading);

          const p = document.createElement("p");
          p.className = "skill-section-text";
          p.textContent = sections.outputs;
          section.appendChild(p);
          bodyEl.appendChild(section);
        }

        if (sections.whenToUse) {
          const section = document.createElement("div");
          section.className = "skill-section skill-when-to-use";
          const heading = document.createElement("span");
          heading.className = "skill-section-title";
          heading.textContent = "When to use";
          section.appendChild(heading);

          const p = document.createElement("p");
          p.className = "skill-section-text";
          p.textContent = sections.whenToUse;
          section.appendChild(p);
          bodyEl.appendChild(section);
        }

        const justAskPrompts = {
          "a11y-audit": "Run a WCAG 2.2 AA accessibility audit (color contrast, live URL ARIA tags, ALERTS vs. WARNINGS) on this Figma frame or URL [paste URL].",
          "brice-framework": "Score and rank these 8 design requests using BRICE and show me the top 3 quick wins.",
          "critique-prep": "Prepare a 45-minute design critique agenda for our Checkout v2 prototype using these research notes.",
          "daily-digest": "Set up my daily morning digest with Gmail, Linear, Google Calendar, and my GitHub repos at 7:30 AM.",
          "dpm-data-bridge": "Clean up this Jira export [drag CSV/XLSX here] and standardize the dates, owners, and statuses.",
          "figma-comment-triage": "Triage the comments on this Figma file against our last ledger and flag any Blockers open for 3+ runs.",
          "five-whys": "Run a 5 Whys root cause analysis on why our mobile checkout handoff slipped by two weeks.",
          "gantt-chart": "Turn this project schedule [drag file here] into an interactive Gantt chart and highlight the critical path.",
          "glossary": "Build a project glossary from these notes and export Markdown, JSON, and plain text.",
          "handoff-qa": "Run a Figma developer-readiness & file hygiene check (layer naming, Auto Layout/constraints, detached components, tokens, UI states, redlines, exportable assets) before we hand off to engineering.",
          "intake-triage": "Evaluate this incoming design request [paste request] against our Q1 OKRs and current team bandwidth.",
          "measure-results": "Compare our post-launch checkout metrics [drag CSV here] against our Q1 PRD targets.",
          "program-status-rollup": "Roll up this week's Jira updates and Figma threads [drag file or paste notes] into an executive RAG report.",
          "project-knowledge": "Search my Q1 Checkout project folder [drag folder here] for mobile usability findings and flag PRD conflicts.",
          "retro-board": "Organize these raw retro notes [paste notes] into themes with concrete action items and owners.",
          "smart-framework": "Turn these rough Q2 DesignOps goals [paste notes] into measurable SMART objectives with baselines and KPIs.",
          "ui-screenshot": "Capture landscape, portrait, and mobile screenshots of the dashboard and settings modal, then check them for visual issues.",
        };

        const justAsk = justAskPrompts[skill.name];
        if (justAsk) {
          const section = document.createElement("div");
          section.className = "skill-section skill-just-ask";
          const heading = document.createElement("span");
          heading.className = "skill-section-title";
          heading.textContent = "Just Ask";
          section.appendChild(heading);

          const p = document.createElement("p");
          p.className = "skill-section-text";
          p.textContent = `\u201C${justAsk}\u201D`;
          section.appendChild(p);
          bodyEl.appendChild(section);
        }
      }

      if (bodyEl.childNodes.length > 0) {
        label.appendChild(bodyEl);
      }

      skillsGrid.appendChild(label);
    }

    updateControls();
  }

  async function discoverSkills() {
    isBusy = true;
    hideError();
    showStatus("Discovering available DPM skills from GitHub…");
    updateControls();

    try {
      const response = await fetch(TREE_API_URL);
      if (!response.ok) {
        if (response.status === 403 || response.status === 429) {
          throw new Error("GitHub API rate limit reached. Please wait a few minutes and click Retry.");
        }
        throw new Error(`Failed to load repository structure (HTTP ${response.status}).`);
      }

      const data = await response.json();
      if (!data || !Array.isArray(data.tree)) {
        throw new Error("Unexpected response format from GitHub API.");
      }
      if (data.truncated) {
        throw new Error("GitHub API returned a truncated repository tree. Please retry or download the full repository.");
      }

      const validSlugs = new Set();
      const filesBySlug = new Map();

      for (const item of data.tree) {
        if (item.type !== "blob" || !item.path.startsWith(SKILLS_PREFIX)) {
          continue;
        }
        if (isExcludedPath(item.path)) {
          continue;
        }

        const relativePath = item.path.slice(SKILLS_PREFIX.length);
        const parts = relativePath.split("/");
        if (parts.length < 2) {
          continue;
        }

        const slug = parts[0];
        if (relativePath === `${slug}/SKILL.md`) {
          validSlugs.add(slug);
        }

        if (!filesBySlug.has(slug)) {
          filesBySlug.set(slug, []);
        }
        filesBySlug.get(slug).push(item.path);
      }

      const sortedSlugs = Array.from(validSlugs).sort((a, b) => a.localeCompare(b));
      if (sortedSlugs.length === 0) {
        throw new Error("No valid skills with SKILL.md were found under dpm-skills/.");
      }

      const metadataList = await Promise.all(sortedSlugs.map((slug) => fetchSkillMetadata(slug)));

      discoveredSkills = sortedSlugs.map((slug, index) => ({
        slug,
        name: metadataList[index].name,
        description: metadataList[index].description,
        files: filesBySlug.get(slug) || []
      }));

      hideStatus();
    } catch (err) {
      discoveredSkills = [];
      hideStatus();
      showError(err instanceof Error ? err.message : "Unable to load skills. Please try again.");
    } finally {
      isBusy = false;
      renderSkills();
    }
  }

  async function downloadSkillsZip(skillsToInclude, zipFilename) {
    if (typeof JSZip === "undefined") {
      showError("ZIP library failed to load. Please refresh the page and try again.");
      return;
    }

    if (skillsToInclude.length === 0) {
      showError("Please select at least one skill before downloading.");
      return;
    }

    isBusy = true;
    hideError();
    renderSkills();

    const allFiles = skillsToInclude.flatMap((skill) => skill.files);
    const totalFiles = allFiles.length;
    let fetchedCount = 0;

    try {
      const zip = new JSZip();
      showStatus(`Fetching skill files (0/${totalFiles})…`);

      const BATCH_SIZE = 8;
      for (let i = 0; i < allFiles.length; i += BATCH_SIZE) {
        const batch = allFiles.slice(i, i + BATCH_SIZE);
        await Promise.all(
          batch.map(async (repoPath) => {
            const encodedPath = repoPath.split("/").map(encodeURIComponent).join("/");
            const response = await fetch(`${RAW_BASE_URL}${encodedPath}`);
            if (!response.ok) {
              throw new Error(`Failed to fetch ${repoPath} (HTTP ${response.status}).`);
            }
            const buffer = await response.arrayBuffer();
            const zipEntryPath = repoPath.slice(SKILLS_PREFIX.length);
            zip.file(zipEntryPath, buffer);
            fetchedCount += 1;
            showStatus(`Fetching skill files (${fetchedCount}/${totalFiles})…`);
          })
        );
      }

      showStatus("Generating ZIP archive…");
      const blob = await zip.generateAsync({ type: "blob" });

      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = zipFilename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);

      showStatus(`Downloaded ${zipFilename} (${skillsToInclude.length} skills, ${totalFiles} files).`);
    } catch (err) {
      hideStatus();
      showError(
        err instanceof Error
          ? `Download failed: ${err.message}`
          : "Download failed due to a network or ZIP generation error."
      );
    } finally {
      isBusy = false;
      renderSkills();
    }
  }

  selectAllBtn.addEventListener("click", () => {
    for (const skill of discoveredSkills) {
      selectedSlugs.add(skill.slug);
    }
    renderSkills();
  });

  clearBtn.addEventListener("click", () => {
    selectedSlugs.clear();
    renderSkills();
  });

  downloadSelectedBtn.addEventListener("click", () => {
    const selected = discoveredSkills.filter((skill) => selectedSlugs.has(skill.slug));
    downloadSkillsZip(selected, "DPM-Skills-Selected.zip");
  });

  downloadAllBtn.addEventListener("click", () => {
    downloadSkillsZip(discoveredSkills, "DPM-Skills-Complete.zip");
  });

  retryBtn.addEventListener("click", () => {
    discoverSkills();
  });

  discoverSkills();
})();
