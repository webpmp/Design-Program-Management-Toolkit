(() => {
  const REPO_OWNER = "webpmp";
  const REPO_NAME = "Design-Program-Management-Toolkit";
  const DEFAULT_BRANCH = "main";
  const SKILLS_PREFIX = "dpm-skills/";

  const TREE_API_URL = `https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/git/trees/${DEFAULT_BRANCH}?recursive=1`;
  const RAW_BASE_URL = `https://raw.githubusercontent.com/${REPO_OWNER}/${REPO_NAME}/${DEFAULT_BRANCH}/`;

  const EXCLUDED_NAMES = new Set([".DS_Store", "Thumbs.db", ".gitkeep"]);
  const EXCLUDED_SEGMENTS = new Set([".git", "__pycache__"]);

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

  /** @type {Array<{ slug: string, name: string, description: string, files: string[] }>} */
  let discoveredSkills = [];
  /** @type {Set<string>} */
  const selectedSlugs = new Set();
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

  function renderSkills() {
    skillsGrid.innerHTML = "";

    for (const skill of discoveredSkills) {
      const isSelected = selectedSlugs.has(skill.slug);

      const label = document.createElement("label");
      label.className = `skill-card${isSelected ? " selected" : ""}`;
      label.htmlFor = `skill-${skill.slug}`;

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

      const info = document.createElement("div");
      info.className = "skill-info";

      const nameEl = document.createElement("span");
      nameEl.className = "skill-name";
      nameEl.textContent = skill.name;

      const slugEl = document.createElement("span");
      slugEl.className = "skill-slug";
      slugEl.textContent = skill.slug;

      const descEl = document.createElement("p");
      descEl.className = "skill-description";
      descEl.textContent = skill.description;

      info.appendChild(nameEl);
      info.appendChild(slugEl);
      info.appendChild(descEl);

      label.appendChild(checkbox);
      label.appendChild(info);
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
