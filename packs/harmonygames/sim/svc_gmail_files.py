"""Gmail attachment bodies for the local hg MCP server (helper of svc_gmail.py; registers no tools).

The universe dump keeps attachment bodies in `gmail._files` (path, sha256, size, mtime, origin, content bytea), which
`tools/localdb.py load` skips. The platform's gmail_get_attachment returns those bytes, so the local server reads them
from a folder of files laid out by their `path` (attachments/<mailbox>/<thread>/_<message id>_/att_NNNN.ext):

    gzcat DUMP.sql.gz | awk '/^COPY gmail\\._files/{f=1} f{print} f && /^\\\\\\.$/{exit}' > gmail_files.copy
    python3 tools/hgmcp/svc_gmail_files.py gmail_files.copy [OUT_DIR]

OUT_DIR defaults to ~/.hg_localdb/gmail_files (outside the repo); `HG_GMAIL_ATTACHMENTS` points the server elsewhere.
"""
import binascii
import hashlib
import os
import sys

DEFAULT_DIR = os.path.expanduser(os.environ.get("HG_GMAIL_ATTACHMENTS") or "~/.hg_localdb/gmail_files")


def attachment_root():
    return DEFAULT_DIR if os.path.isdir(DEFAULT_DIR) else ""


def read_file(rel_path):
    root = attachment_root()
    if not root or not rel_path:
        return None
    p = os.path.normpath(os.path.join(root, rel_path))
    if not p.startswith(os.path.normpath(root) + os.sep) or not os.path.isfile(p):
        return None
    with open(p, "rb") as f:
        return f.read()


def _unescape_copy_text(s):
    # COPY text format: backslash escapes; a bytea in hex form arrives as \\x<hex>.
    if s.startswith("\\\\x"):
        return binascii.unhexlify(s[3:])
    if s.startswith("\\x"):
        return binascii.unhexlify(s[2:])
    return s.encode("utf-8")


def extract(copy_path, out_dir=DEFAULT_DIR):
    n = bad = 0
    with open(copy_path, "r", encoding="utf-8", errors="surrogateescape") as f:
        for line in f:
            if line.startswith("COPY ") or line.startswith("\\."):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 6:
                continue
            path, sha, content = parts[0], parts[1], parts[5]
            data = _unescape_copy_text(content)
            if sha and sha != "\\N" and hashlib.sha256(data).hexdigest() != sha:
                bad += 1
            dest = os.path.normpath(os.path.join(out_dir, path))
            if not dest.startswith(os.path.normpath(out_dir) + os.sep):
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as g:
                g.write(data)
            n += 1
    print(f"extracted {n} files to {out_dir}; sha256 mismatches: {bad}")


if __name__ == "__main__":
    extract(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else DEFAULT_DIR)
