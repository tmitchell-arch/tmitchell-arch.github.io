#!/usr/bin/env python3
"""
Mitchell Strategies Website Audit Tool: image optimizer.

Converts JPG and PNG images to WebP, resizes oversized ones, and can update
HTML and CSS references to point at the new files. Originals are never
changed or deleted.

Usage:
  python3 optimize_images.py <site-folder> [--max-width 2000] [--quality 80]
                             [--min-kb 20] [--update-html] [--dry-run] [--report FILE]

  --dry-run      Show what would happen. Writes nothing.
  --update-html  Point <img src>, srcset, and CSS url() references at the .webp files.
                 Only for images where the WebP is actually smaller.
  --site-url     The site's own address, so full URLs to it (https://example.com/img.png) get updated too.

Needs Pillow (pip install Pillow) or Google's cwebp command-line tool.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import struct
from urllib.parse import unquote

SKIP_DIRS = {".git", "node_modules", ".claude", ".audit", "__pycache__", ".venv", "venv"}
IMG_EXT = (".jpg", ".jpeg", ".png")

try:
    from PIL import Image, ImageOps
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False
CWEBP = shutil.which("cwebp")


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.0f %s" % (n, unit) if unit in ("B", "KB") else "%.1f %s" % (n, unit)
        n /= 1024.0


def find_images(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.lower().endswith(IMG_EXT):
                yield os.path.join(dirpath, fn)


def convert_pil(src, dst, max_width, quality):
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        w, h = im.size
        if max_width and w > max_width:
            h = round(h * max_width / w)
            w = max_width
            im = im.resize((w, h), Image.LANCZOS)
        if im.mode in ("P", "LA"):
            im = im.convert("RGBA")
        elif im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        im.save(dst, "WEBP", quality=quality, method=4)
        return w, h


def image_width(path):
    """Read width from a PNG or JPEG header without Pillow. Returns None if unknown."""
    with open(path, "rb") as fh:
        head = fh.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">I", head[16:20])[0]
        if head[:2] != b"\xff\xd8":
            return None
        fh.seek(2)
        while True:
            marker = fh.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None
            if marker[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                fh.read(3)
                h, w = struct.unpack(">HH", fh.read(4))
                return w
            length = struct.unpack(">H", fh.read(2))[0]
            fh.seek(length - 2, 1)


def convert_cwebp(src, dst, max_width, quality):
    cmd = [CWEBP, "-quiet", "-q", str(quality), "-m", "4", "-metadata", "none"]
    w = image_width(src)
    if max_width and w and w > max_width:
        cmd += ["-resize", str(max_width), "0"]
    subprocess.run(cmd + [src, "-o", dst], check=True)
    return None, None


def optimize(root, max_width, quality, min_kb, dry_run):
    results = []
    for src in sorted(find_images(root)):
        size = os.path.getsize(src)
        rel = os.path.relpath(src, root)
        dst = os.path.splitext(src)[0] + ".webp"
        if size < min_kb * 1024:
            results.append({"file": rel, "status": "skipped (already small)", "before": size})
            continue
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            results.append({"file": rel, "status": "exists", "before": size, "after": os.path.getsize(dst),
                            "webp": os.path.relpath(dst, root)})
            continue
        if dry_run and not HAVE_PIL:
            results.append({"file": rel, "status": "would convert", "before": size})
            continue
        tmp = tempfile.NamedTemporaryFile(suffix=".webp", delete=False).name
        try:
            if HAVE_PIL:
                dims = convert_pil(src, tmp, max_width, quality)
            else:
                dims = convert_cwebp(src, tmp, max_width, quality)
            after = os.path.getsize(tmp)
            if after >= size:
                results.append({"file": rel, "status": "skipped (WebP not smaller)", "before": size, "after": after})
                continue
            entry = {"file": rel, "status": "would convert" if dry_run else "converted", "before": size,
                     "after": after, "webp": os.path.relpath(dst, root)}
            if dims[0]:
                entry["width"], entry["height"] = dims
            if not dry_run:
                shutil.move(tmp, dst)
            results.append(entry)
        except Exception as exc:
            results.append({"file": rel, "status": "error: %s" % exc, "before": size})
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    return results


REF_RE = re.compile(r"""(?P<url>[^\s"'()<>,]+?\.(?:jpe?g|png))(?=[\s"'()<>,?#]|$)""", re.I)


def update_refs(root, converted, dry_run, site_url=None):
    """Swap references to converted images. Only touches paths that resolve to a converted file."""
    targets = {os.path.normpath(os.path.join(root, c["file"])) for c in converted}
    changes = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.lower().endswith((".html", ".htm", ".css")):
                continue
            path = os.path.join(dirpath, fn)
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            count = 0

            def swap(m):
                nonlocal count
                url = m.group("url")
                prefix = ""
                if site_url and url.lower().startswith(site_url.lower()):
                    prefix, url = url[:len(site_url)], url[len(site_url):]
                    if not url.startswith("/"):
                        url = "/" + url
                        prefix = prefix.rstrip("/")
                if re.match(r"^(?:[a-z]+:)?//", url, re.I) or url.startswith("data:"):
                    return url
                local = unquote(url)
                full = os.path.join(root, local.lstrip("/")) if local.startswith("/") else os.path.join(dirpath, local)
                if os.path.normpath(full) in targets:
                    count += 1
                    return prefix + re.sub(r"\.(?:jpe?g|png)$", ".webp", url, flags=re.I)
                return prefix + url

            new = REF_RE.sub(swap, text)
            if count:
                changes.append({"file": os.path.relpath(path, root), "references": count})
                if not dry_run:
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(new)
    return changes


def main():
    ap = argparse.ArgumentParser(description="Convert site images to WebP and update references.")
    ap.add_argument("path")
    ap.add_argument("--max-width", type=int, default=2000, help="Shrink wider images to this width (0 = never resize)")
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--min-kb", type=int, default=20, help="Skip images smaller than this")
    ap.add_argument("--update-html", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--site-url", help="The site's own address (e.g. https://example.com) so full URLs to it count as local files")
    ap.add_argument("--report", help="Write a JSON report here")
    args = ap.parse_args()

    if not HAVE_PIL and not CWEBP:
        print("Needs Pillow or cwebp. Install one:\n  pip install Pillow\n  (or) brew install webp / apt install webp", file=sys.stderr)
        sys.exit(2)
    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print("Not a folder: %s" % root, file=sys.stderr)
        sys.exit(2)

    results = optimize(root, args.max_width, args.quality, args.min_kb, args.dry_run)
    usable = [r for r in results if r["status"] in ("converted", "would convert", "exists") and r.get("after")]
    before = sum(r["before"] for r in usable)
    after = sum(r["after"] for r in usable)

    print("%s %d image(s)%s" % ("Would convert" if args.dry_run else "Converted", len(usable),
                                " (dry run, nothing written)" if args.dry_run else ""))
    for r in results:
        if r.get("after"):
            dims = " %dx%d" % (r["width"], r["height"]) if r.get("width") else ""
            print("  %-60s %8s -> %8s%s  [%s]" % (r["file"][:60], human(r["before"]), human(r["after"]), dims, r["status"]))
        elif r["status"].startswith("error"):
            print("  %-60s %s" % (r["file"][:60], r["status"]))
    if before:
        print("\nTotal: %s -> %s (saved %s, %.0f%%)" % (human(before), human(after), human(before - after),
                                                       100 * (before - after) / before))

    changes = []
    if args.update_html and usable:
        changes = update_refs(root, usable, args.dry_run, args.site_url.rstrip('/') + '/' if args.site_url else None)
        n = sum(c["references"] for c in changes)
        print("\n%s %d reference(s) in %d file(s)" % ("Would update" if args.dry_run else "Updated", n, len(changes)))
        for c in changes:
            print("  %s (%d)" % (c["file"], c["references"]))
    elif usable and not args.dry_run:
        print("\nRun again with --update-html to point the site at the new files.")
    print("Originals were kept. Delete them only after checking the site and confirming with the client.")

    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump({"images": results, "reference_updates": changes,
                       "total_before": before, "total_after": after}, fh, indent=2)


if __name__ == "__main__":
    main()
