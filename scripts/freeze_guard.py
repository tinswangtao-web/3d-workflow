#!/usr/bin/env python3
"""Zero-dependency SHA-256 asset freeze guard and bootstrapper for physical hardware projects.

Subcommands:
  bootstrap Auto-scaffold PROJECT_RECORD.md, AGENTS.md, JSON templates, project folders, and _changes/.
  init      Create a new freeze_manifest.json if it does not exist.
  lock      Record SHA-256, size (and binary STL volume/bbox) for target assets.
  unlock    Remove assets from locked_assets and append an audit entry to unlock_log.
  verify    Verify zero-byte change for every locked asset (optional --check-git).
  review    Compare project decisions and selected inputs before and after derivation.
  status    Show locked asset summary and pending _changes/ markdown requests.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import datetime as dt
import glob
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
from typing import Any


PROJECT_FOLDERS = ("01 参考资料", "02 成果", "03 技术文件", "04 历史版本", "05 临时文件")
HASH_CHUNK_SIZE = 1024 * 1024
STL_HEADER_SIZE = 84
STL_RECORD_SIZE = 50
STL_RECORD_STRUCT = struct.Struct("<12fH")


def utc_today() -> str:
    return dt.date.today().isoformat()


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(HASH_CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def inspect_binary_stl(path: Path) -> dict[str, Any] | None:
    """Return triangle count, signed volume (mm^3), and bbox for binary STL files."""
    if path.suffix.lower() != ".stl":
        return None
    file_size = path.stat().st_size
    if file_size < STL_HEADER_SIZE:
        return None
    with path.open("rb") as fh:
        header = fh.read(STL_HEADER_SIZE)
        if len(header) != STL_HEADER_SIZE:
            return None
        (n_tri,) = struct.unpack_from("<I", header, 80)
        if STL_HEADER_SIZE + n_tri * STL_RECORD_SIZE != file_size:
            return None
        data = fh.read()

    if n_tri == 0:
        return {
            "triangles": 0,
            "vol_mm3": 0.0,
            "bbox_mm": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        }

    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    vol_six = 0.0

    for rec in STL_RECORD_STRUCT.iter_unpack(data):
        v1x, v1y, v1z = rec[3], rec[4], rec[5]
        v2x, v2y, v2z = rec[6], rec[7], rec[8]
        v3x, v3y, v3z = rec[9], rec[10], rec[11]

        cx = v2y * v3z - v2z * v3y
        cy = v2z * v3x - v2x * v3z
        cz = v2x * v3y - v2y * v3x
        vol_six += v1x * cx + v1y * cy + v1z * cz

        for vx, vy, vz in ((v1x, v1y, v1z), (v2x, v2y, v2z), (v3x, v3y, v3z)):
            if vx < xmin:
                xmin = vx
            if vx > xmax:
                xmax = vx
            if vy < ymin:
                ymin = vy
            if vy > ymax:
                ymax = vy
            if vz < zmin:
                zmin = vz
            if vz > zmax:
                zmax = vz

    return {
        "triangles": n_tri,
        "vol_mm3": round(abs(vol_six) / 6.0, 3),
        "bbox_mm": [
            round(xmin, 4),
            round(ymin, 4),
            round(zmin, 4),
            round(xmax, 4),
            round(ymax, 4),
            round(zmax, 4),
        ],
    }


def hide_management_item(path: Path) -> None:
    """Keep the tooling paths stable without changing Explorer preferences."""
    if os.name == "nt":
        import ctypes
        attrs = path.stat().st_file_attributes
        if not ctypes.windll.kernel32.SetFileAttributesW(str(path), attrs | stat.FILE_ATTRIBUTE_HIDDEN):
            raise ctypes.WinError()


def replace_record(tmp_path: Path, destination: Path) -> None:
    # Atomic replacement otherwise drops the Windows hidden attribute.
    if os.name == "nt" and destination.exists():
        if destination.stat().st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN:
            hide_management_item(tmp_path)
    os.replace(tmp_path, destination)


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    content = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    with tmp_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
        fh.flush()
        os.fsync(fh.fileno())
    replace_record(tmp_path, path)


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.is_file():
        print(f"[ERROR] Manifest not found: {path}", file=sys.stderr)
        sys.exit(2)
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        print(f"[ERROR] Manifest root must be a JSON object: {path}", file=sys.stderr)
        sys.exit(2)
    data.setdefault("schema_version", "1.0")
    if not isinstance(data.get("locked_assets"), dict) or not isinstance(data.get("unlock_log", []), list):
        raise ValueError(f"Invalid manifest structure: {path}")
    data.setdefault("unlock_log", [])
    return data


def resolve_root(args: argparse.Namespace) -> Path:
    if args.root:
        return Path(args.root).resolve()
    return Path.cwd().resolve()


def normalize_rel_path(target: Path, root: Path) -> str:
    resolved = target.resolve()
    try:
        return resolved.relative_to(root).as_posix()
    except ValueError:
        return resolved.as_posix()


def expand_targets(patterns: list[str], root: Path) -> list[Path]:
    found: list[Path] = []
    seen: set[Path] = set()
    for raw in patterns:
        candidate = Path(raw)
        matches: list[Path] = []
        if glob.has_magic(raw):
            pattern_str = str(candidate if candidate.is_absolute() else (root / raw))
            matches = [Path(p) for p in sorted(glob.glob(pattern_str, recursive=True))]
        else:
            p = candidate if candidate.is_absolute() else (root / candidate)
            if p.exists():
                matches = [p]
        if not matches:
            print(f"[ERROR] No file matched: {raw}", file=sys.stderr)
            sys.exit(2)
        for m in matches:
            if m.is_file():
                rm = m.resolve()
                if rm not in seen:
                    seen.add(rm)
                    found.append(rm)
    if not found:
        print("[ERROR] No regular files resolved from target arguments.", file=sys.stderr)
        sys.exit(2)
    return found


def list_pending_changes(root: Path) -> list[str]:
    changes_dir = root / "_changes"
    if not changes_dir.is_dir():
        return []
    pending: list[str] = []
    for item in sorted(changes_dir.glob("*.md")):
        pending.append(item.relative_to(root).as_posix())
    return pending


def cmd_review(args: argparse.Namespace) -> int:
    """Read-only change detector. No manifest, VCS, or saved snapshot required."""
    root = resolve_root(args)
    paths = {Path(name) for name in list_pending_changes(root)}
    for name in ("README.md", "PROJECT_RECORD.md", "params.json"):
        if (root / name).exists():
            paths.add(Path(name))
    for name in args.files:
        paths.add((root / name).relative_to(root))

    inputs = {}
    for rel in sorted(paths):
        path = root / rel
        path.resolve(strict=True).relative_to(root)
        if not path.is_file():
            raise ValueError(f"Expected a file: {rel}")
        inputs[rel.as_posix()] = compute_sha256(path)
    for name, digest in inputs.items():
        print(f"{digest[:12]}  {name}")
    token = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    print(f"review={token}")
    if args.expect is not None and token != args.expect:
        print("[CHANGED] Recheck affected decisions and sources before delivery.")
        return 1
    return 0


def cmd_bootstrap(args: argparse.Namespace) -> int:
    resources_dir = Path(__file__).resolve().parent.parent / "resources"
    if not resources_dir.is_dir():
        print(f"[ERROR] Resources directory not found: {resources_dir}", file=sys.stderr)
        return 2

    root = resolve_root(args)
    root.mkdir(parents=True, exist_ok=True)
    # The writer lock already exists here. Never impose a layout on an older project.
    initial = {p.name for p in root.iterdir()} - {".git", "freeze_manifest.json.lock"}
    fresh = not args.lite and not initial
    project_name = args.project or root.name
    today = utc_today()

    mappings: list[tuple[str, str]] = [
        ("PROJECT_RECORD.template.md", "PROJECT_RECORD.md"),
        ("PROJECT_AGENTS.template.md", "AGENTS.md"),
    ]
    if not args.lite:
        mappings.extend(
            [
                ("params.template.json", "params.json"),
                ("calibration_history.template.json", "calibration_history.json"),
                ("freeze_manifest.template.json", "freeze_manifest.json"),
            ]
        )

    for src_name, dst_name in mappings:
        src_path = resources_dir / src_name
        dst_path = root / dst_name
        if not src_path.is_file():
            print(f"[ERROR] Template missing: {src_path}", file=sys.stderr)
            return 2
        if dst_path.exists() and (not args.force or dst_name.endswith(".json")):
            print(f"[SKIP] {dst_name} already exists")
            continue
        text = src_path.read_text(encoding="utf-8")
        if dst_name.endswith(".json"):
            payload = json.loads(text)
            payload["project"] = project_name
            if "updated_at" in payload:
                payload["updated_at"] = today
            atomic_write_json(dst_path, payload)
            print(f"[CREATED] {dst_name}")
            continue
        # Keep the date pattern for future change requests in the project instructions.
        text = text.replace("`YYYY-MM-DD`", f"`{today}`").replace("<项目名称>", project_name)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = dst_path.with_suffix(dst_path.suffix + ".tmp")
        with tmp_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        replace_record(tmp_path, dst_path)
        print(f"[CREATED] {dst_name}")

    if not args.lite:
        folders = PROJECT_FOLDERS if fresh else ()
        for dir_name in (*folders, "_changes"):
            target_dir = root / dir_name
            if target_dir.is_dir():
                print(f"[SKIP] {dir_name}/ already exists")
            else:
                target_dir.mkdir(parents=True, exist_ok=True)
                print(f"[CREATED] {dir_name}/")

    if fresh and args.clean_root:
        for name in [dst for _, dst in mappings] + ["_changes"]:
            hide_management_item(root / name)

    if args.init_git and not (root / ".git").exists():
        try:
            res = subprocess.run(
                ["git", "-C", str(root), "init", "-b", "main"],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode == 0:
                print("[CREATED] .git/ (branch: main)")
            else:
                msg = (res.stderr or res.stdout).strip()
                print(f"[WARN] git init failed: {msg}", file=sys.stderr)
        except OSError as exc:
            print(f"[WARN] git not available: {exc}", file=sys.stderr)

    print(f"[PASS] Bootstrap complete for '{project_name}' at {root}")
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    manifest_path = (resolve_root(args) / args.manifest).resolve()
    if manifest_path.exists():
        print(f"[OK] Manifest already exists: {manifest_path}")
        return 0
    project_name = args.project or resolve_root(args).name
    payload = {
        "schema_version": "1.0",
        "project": project_name,
        "updated_at": utc_today(),
        "locked_assets": {},
        "unlock_log": [],
    }
    atomic_write_json(manifest_path, payload)
    print(f"[PASS] Initialized manifest: {manifest_path}")
    return 0


def cmd_lock(args: argparse.Namespace) -> int:
    root = resolve_root(args)
    manifest_path = (resolve_root(args) / args.manifest).resolve()
    data = load_manifest(manifest_path)
    targets = expand_targets(args.files, root)
    locked = data["locked_assets"]
    locked_at = utc_today()

    # Preflight the entire batch before recording any new baseline.
    existing = {os.path.normcase(str((root / key).resolve())) for key in locked}
    for path in targets:
        if os.path.normcase(str(path)) in existing:
            print(f"[ERROR] Already locked: {path}. Verify or explicitly unlock first.", file=sys.stderr)
            return 2

    for path in targets:
        rel = normalize_rel_path(path, root)
        entry: dict[str, Any] = {
            "sha256": compute_sha256(path),
            "size_bytes": path.stat().st_size,
            "locked_at": locked_at,
            "reason": args.reason,
        }
        stl_info = inspect_binary_stl(path)
        if stl_info is not None:
            entry.update(stl_info)
        locked[rel] = entry
        extra = ""
        if stl_info is not None:
            extra = f" | triangles={stl_info['triangles']} vol_mm3={stl_info['vol_mm3']}"
        print(f"[LOCKED] {rel} ({entry['size_bytes']} B | {entry['sha256'][:12]}{extra})")

    data["updated_at"] = locked_at
    atomic_write_json(manifest_path, data)
    print(f"[PASS] Locked {len(targets)} asset(s) in {manifest_path}")
    return 0


def cmd_unlock(args: argparse.Namespace) -> int:
    root = resolve_root(args)
    manifest_path = (resolve_root(args) / args.manifest).resolve()
    data = load_manifest(manifest_path)
    locked = data["locked_assets"]
    unlock_log = data["unlock_log"]
    unlocked_count = 0

    for raw in args.files:
        rel = raw.replace("\\", "/")
        key = rel if rel in locked else normalize_rel_path(root / raw, root)
        if key not in locked:
            print(f"[ERROR] Asset is not currently locked: {raw}", file=sys.stderr)
            return 2
        prev = locked.pop(key)
        unlock_log.append(
            {
                "unlocked_at": utc_now_iso(),
                "asset": key,
                "previous_sha256": prev.get("sha256"),
                "previous_size_bytes": prev.get("size_bytes"),
                "reason": args.reason,
            }
        )
        print(f"[UNLOCKED] {key} (reason: {args.reason})")
        unlocked_count += 1

    data["updated_at"] = utc_today()
    atomic_write_json(manifest_path, data)
    print(f"[PASS] Unlocked {unlocked_count} asset(s); audit logged in {manifest_path}")
    return 0


def workspace_errors(root: Path) -> list[str]:
    errors = []
    try:
        res = subprocess.run(
            ["git", "-C", str(root), "status", "--porcelain=v1", "--untracked-files=all"],
            encoding="utf-8", errors="replace",
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode:
            errors.append("Git status unavailable: " + res.stderr.strip())
        elif res.stdout.strip():
            errors.append("Uncommitted changes:\n" + res.stdout.rstrip())
    except OSError as exc:
        errors.append(f"Git status unavailable: {exc}")

    pending = list_pending_changes(root)
    if pending:
        errors.append("Pending requests: " + ", ".join(pending))
    return errors


def cmd_verify(args: argparse.Namespace) -> int:
    root = resolve_root(args)
    manifest_path = (resolve_root(args) / args.manifest).resolve()
    data = load_manifest(manifest_path)
    locked = data["locked_assets"]
    errors: list[str] = []

    if manifest_path.with_name(manifest_path.name + ".lock").exists():
        errors.append("Manifest writer active or stale lock present")
    if not locked and not args.allow_empty:
        errors.append("Empty manifest. No assets are frozen.")
    for rel, meta in sorted(locked.items()):
        if not isinstance(meta, dict):
            errors.append(f"INVALID ENTRY: {rel}")
            continue
        asset_path = Path(rel) if Path(rel).is_absolute() else (root / rel)
        if not asset_path.is_file():
            errors.append(f"MISSING: {rel}")
            continue
        actual_size = asset_path.stat().st_size
        actual_hash = compute_sha256(asset_path)
        expected_size = meta.get("size_bytes")
        expected_hash = meta.get("sha256")
        if expected_size is not None and actual_size != expected_size:
            errors.append(
                f"SIZE_MISMATCH: {rel} (expected {expected_size} B, got {actual_size} B)"
            )
            continue
        if actual_hash != expected_hash:
            errors.append(
                f"SHA256_MISMATCH: {rel} (expected {str(expected_hash)[:12]}, got {actual_hash[:12]})"
            )

    if args.check_git:
        errors.extend(workspace_errors(root))

    if errors:
        print(f"[FAIL] {len(errors)} verification issue(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if not locked:
        print("[SKIP] No assets frozen. No asset integrity check performed.")
        return 0
    print(f"[PASS] All {len(locked)} locked asset(s) verified unchanged.")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    root = resolve_root(args)
    manifest_path = (resolve_root(args) / args.manifest).resolve()
    data = load_manifest(manifest_path)
    locked = data["locked_assets"]
    print(f"Project : {data.get('project', '<unnamed>')}")
    print(f"Manifest: {manifest_path}")
    print(f"Updated : {data.get('updated_at', 'unknown')}")
    print(f"Locked  : {len(locked)} asset(s)")
    print(f"Unlocks : {len(data.get('unlock_log', []))} audit entry(ies)")
    for rel, meta in sorted(locked.items()):
        sha = str(meta.get("sha256", ""))[:12]
        reason = meta.get("reason", "")
        print(f"  - {rel} [{sha}] {reason}")
    pending = list_pending_changes(root)
    if pending:
        print(f"Pending _changes/ ({len(pending)}):")
        for item in pending:
            print(f"  - {item}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="freeze_guard.py",
        description="Zero-dependency SHA-256 asset freeze guard for 3D-workflow projects.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_boot = sub.add_parser(
        "bootstrap",
        help="Auto-scaffold PROJECT_RECORD.md, AGENTS.md, JSON sources, project folders, and _changes/.",
    )
    p_boot.add_argument("--root", default=None, help="Target project root (defaults to cwd).")
    p_boot.add_argument("--project", default=None, help="Project name (defaults to folder name).")
    p_boot.add_argument(
        "--lite",
        action="store_true",
        help="Only create PROJECT_RECORD.md and AGENTS.md for tiny one-off parts.",
    )
    p_boot.add_argument(
        "--init-git",
        action="store_true",
        help="Initialize a git repository on branch main if .git does not exist.",
    )
    p_boot.add_argument(
        "--force",
        action="store_true",
        help="Overwrite Markdown templates only. Existing JSON files are preserved.",
    )
    p_boot.add_argument(
        "--clean-root",
        action="store_true",
        help="On Windows, hide newly created management items in an empty full project.",
    )
    p_boot.set_defaults(func=cmd_bootstrap)

    review = sub.add_parser("review", help="Fingerprint inputs and open decisions without writing.")
    review.add_argument("--root", default=None)
    review.add_argument("--expect", help="Earlier review token. Exit 1 on change.")
    review.add_argument("files", nargs="+", help="Source files and additional decision notes.")
    review.set_defaults(func=cmd_review)

    p_init = sub.add_parser("init", help="Initialize a new freeze_manifest.json.")
    p_init.add_argument("--manifest", default="freeze_manifest.json")
    p_init.add_argument("--root", default=None)
    p_init.add_argument("--project", default=None)
    p_init.set_defaults(func=cmd_init)

    p_lock = sub.add_parser("lock", help="Lock one or more files by SHA-256.")
    p_lock.add_argument("--manifest", default="freeze_manifest.json")
    p_lock.add_argument("--root", default=None)
    p_lock.add_argument("--reason", required=True, help="Why the asset is being locked.")
    p_lock.add_argument("files", nargs="+")
    p_lock.set_defaults(func=cmd_lock)

    p_unlock = sub.add_parser("unlock", help="Unlock files and record audit log.")
    p_unlock.add_argument("--manifest", default="freeze_manifest.json")
    p_unlock.add_argument("--root", default=None)
    p_unlock.add_argument("--reason", required=True, help="Authorized reason for unlocking.")
    p_unlock.add_argument("files", nargs="+")
    p_unlock.set_defaults(func=cmd_unlock)

    p_verify = sub.add_parser("verify", help="Verify zero-byte change on locked assets.")
    p_verify.add_argument("--manifest", default="freeze_manifest.json")
    p_verify.add_argument("--root", default=None)
    p_verify.add_argument(
        "--check-git",
        action="store_true",
        help="Fail on dirty/unavailable Git or pending _changes/*.md (strict preflight).",
    )
    p_verify.add_argument("--allow-empty", action="store_true",
                          help="Report SKIP instead of failing for an empty development manifest.")
    p_verify.set_defaults(func=cmd_verify)

    p_status = sub.add_parser("status", help="Show summary of locked assets and _changes/.")
    p_status.add_argument("--manifest", default="freeze_manifest.json")
    p_status.add_argument("--root", default=None)
    p_status.set_defaults(func=cmd_status)

    return parser


@contextmanager
def manifest_writer(path: Path):
    """Serialize cooperating writers across read, validate and atomic replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    marker = path.with_name(path.name + ".lock")
    with marker.open("x", encoding="ascii") as handle:
        handle.write(str(os.getpid()))
    try:
        yield
    finally:
        marker.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if hasattr(args, "reason") and not args.reason.strip():
        parser.error("A non-empty reason is required")
    try:
        if args.command in {"bootstrap", "init", "lock", "unlock"}:
            path = (resolve_root(args) / getattr(args, "manifest", "freeze_manifest.json")).resolve()
            with manifest_writer(path):
                return args.func(args)
        return args.func(args)
    except (OSError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
