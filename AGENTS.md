## Git Sync Before Changes
- Before modifying any files, creating a branch, or starting a task, always fetch and pull the latest changes from the remote repository (`git fetch origin && git status`).
- If on the default branch (`main`), run `git pull --ff-only origin main` before creating a feature branch, and report the latest pulled commit SHA before editing any files.
- If there are uncommitted local changes or merge conflicts, stop and report them before overwriting or discarding anything.
