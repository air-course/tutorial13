#!/usr/bin/env python3
"""Git clean filter for notebooks: remove everything Deepnote adds.

Git runs this on `git add` (see .gitattributes), so the version stored in git
has no Deepnote cells or metadata, while the file on disk is left as it is.
Outputs are kept.

    git config filter.nbformat.clean "python3 tools/strip_deepnote.py %f"

The optional argument is the notebook's path in the repo. When given, the
notebook metadata and cell ids that Deepnote throws away are taken from the
committed version, so they do not show up as changes.
"""
import json
import subprocess
import sys
import uuid

import nbformat

DEEPNOTE_CELL_KEYS = {
    "cell_id", "source_hash", "execution_start", "execution_millis",
    "execution_context_id", "execution_run_id", "created_in_deepnote_cell",
}


def is_deepnote_key(key):
    return key.startswith("deepnote") or key in DEEPNOTE_CELL_KEYS


def is_badge_cell(cell):
    return cell.get("cell_type") == "markdown" and (
        cell.get("metadata", {}).get("created_in_deepnote_cell")
        or "created-in-deepnote-cell" in "".join(cell.get("source", ""))
    )


def committed_version(path):
    """The notebook as it is in HEAD, or None (new file, no repo, ...)."""
    if not path:
        return None
    try:
        raw = subprocess.run(["git", "show", "HEAD:./" + path], capture_output=True, check=True).stdout
        return json.loads(raw)
    except Exception:
        return None


def strip(nb, head):
    nb["metadata"] = {k: v for k, v in nb.get("metadata", {}).items() if not is_deepnote_key(k)}
    if not nb["metadata"] and head:
        nb["metadata"] = head.get("metadata", {})

    head_cells = head.get("cells", []) if head else []
    cells = []
    for cell in nb.get("cells", []):
        if is_badge_cell(cell):
            continue
        cell.pop("block_group", None)
        cell["metadata"] = {k: v for k, v in cell.get("metadata", {}).items() if not is_deepnote_key(k)}
        for out in cell.get("outputs", []):
            if "data" in out:
                out["data"] = {k: v for k, v in out["data"].items() if "deepnote" not in k}
            if "metadata" in out:
                out["metadata"] = {k: v for k, v in out["metadata"].items() if not is_deepnote_key(k)}
        if "id" not in cell:
            i = len(cells)
            same = i < len(head_cells) and head_cells[i].get("cell_type") == cell.get("cell_type")
            cell["id"] = head_cells[i].get("id") if same and head_cells[i].get("id") else uuid.uuid4().hex[:8]
        cells.append(cell)
    nb["cells"] = cells
    nb["nbformat"], nb["nbformat_minor"] = 4, max(nb.get("nbformat_minor", 0), 5)
    return nb


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    nb = json.loads(sys.stdin.read())
    nb = strip(nb, committed_version(path))
    nbformat.write(nbformat.from_dict(nb), sys.stdout)


if __name__ == "__main__":
    main()
