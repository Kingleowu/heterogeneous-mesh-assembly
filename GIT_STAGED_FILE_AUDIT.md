# Git Staged File Audit

Status: passed before `git add`.

- Included file count before staging: 86
- Included total size: 186337 bytes
- Excluded categories verified absent:
  - `.env` files other than `.env.example`
  - credentials and secrets directories
  - private directories
  - caches and downloads
  - outputs folders
  - provider request/response logs
  - local absolute-path reports
  - raw meshes, Blender files, checkpoints, and datasets
  - Articraft historical records
  - malformed historical JSON
- Suspicious files reviewed: `.env.example` only; it contains empty placeholder variables and no credentials.
- Final audit status: safe to stage.
