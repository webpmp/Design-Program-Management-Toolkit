## Git Sync Before Changes
- At the start of every task or follow-up request that edits files, check `git fetch origin && git status` and ensure your local branch is up to date with `origin/main` (if on `main`, run `git pull --ff-only origin main`).
- If you are already on a feature branch for the current task, stay on it and check whether `origin` has newer commits before editing.
- If there are uncommitted local changes or merge conflicts, stop and report them before overwriting or discarding anything.

## Validation After Skill or README Edits
- After modifying any file inside `dpm-skills/`, root `README.md`, or `docs/`, run:
  `python3 tests/validate_skill_specs.py && python3 tests/test_skill_scripts.py`
  and fix any failures before committing.
