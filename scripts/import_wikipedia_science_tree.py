"""Import Wikipedia science hierarchy into the ULL phylogenetic tree.

Fetches root sciences and their subcategories from Wikipedia's category API,
builds a phylogenetic DAG rooted at LOGIC, and writes data/phylogenetic_tree.json
in the PhylogeneticTreeData format used by the Unity visualization and FastAPI bridge.

Free tier only — MediaWiki Action API, no auth required for reads.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import urllib.request
import urllib.error
import urllib.parse

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"

HEADERS = {"User-Agent": "NeuraleseULL/1.0 (https://github.com/ezixen/neuralese)"}

# Root sciences -> Wikipedia category name
ROOT_CATEGORIES = {
    "LOGIC": {"category": "Logic", "name": "Logic", "depth": 0, "category": "logic"},
    "MATHEMATICS": {"category": "Mathematics", "name": "Mathematics", "depth": 1, "category": "mathematics"},
    "PHYSICS": {"category": "Physics", "name": "Physics", "depth": 2, "category": "physics"},
    "CHEMISTRY": {"category": "Chemistry", "name": "Chemistry", "depth": 2, "category": "chemistry"},
    "BIOLOGY": {"category": "Biology", "name": "Biology", "depth": 2, "category": "biology"},
    "COMPUTER_SCIENCE": {"category": "Computer_science", "name": "Computer science", "depth": 2, "category": "computer_science"},
}

MAX_DEPTH = 4
MAX_CHILDREN_PER_NODE = 10
REQUEST_DELAY = 0.2


def _api_get(params: dict[str, Any]) -> dict[str, Any]:
    """GET the MediaWiki API with polite rate limiting."""
    qs = urllib.parse.urlencode(params)
    url = f"{WIKIPEDIA_API}?{qs}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        print(f"  [WARN] API request failed: {exc}")
        return {}
    finally:
        time.sleep(REQUEST_DELAY)


def get_category_members(category: str) -> list[dict[str, str]]:
    """Return members of a Wikipedia category (pages + subcategories)."""
    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": f"Category:{category}",
        "cmlimit": MAX_CHILDREN_PER_NODE,
        "cmtype": "page|subcat",
        "format": "json",
    }
    data = _api_get(params)
    members = []
    for item in data.get("query", {}).get("categorymembers", []):
        title = item["title"]
        ns = item.get("ns", 0)
        # Strip "Category:" prefix for subcategories
        if title.startswith("Category:"):
            title = title[len("Category:"):]
        # ns 14 = Category (subcat), ns 0 = main article (page)
        mtype = "subcat" if ns == 14 else "page"
        members.append({
            "title": title,
            "type": mtype,
        })
    return members


def get_page_extract(title: str) -> str:
    """Get a short extract/description of a Wikipedia page."""
    params = {
        "action": "query",
        "prop": "extracts",
        "exintro": True,
        "explaintext": True,
        "titles": title,
        "format": "json",
    }
    data = _api_get(params)
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        return page.get("extract", "")[:300]
    return ""


def build_tree() -> dict[str, Any]:
    """Build the phylogenetic tree from Wikipedia category data."""
    nodes: dict[str, Any] = {}
    edges: list[dict[str, Any]] = []
    roots: list[str] = []
    visited: set[str] = set()

    def add_node(symbol_id: str, name: str, depth: int, tree_path: str,
                 cat: str, prereqs: list[str], desc: str = "") -> None:
        if symbol_id in visited:
            return
        visited.add(symbol_id)
        nodes[symbol_id] = {
            "symbol_id": symbol_id,
            "name": name,
            "version": "v1.0",
            "tree_path": tree_path,
            "depth": depth,
            "category": cat,
            "description": desc or f"{name} — organized under {tree_path}.",
            "prerequisites": prereqs,
            "dependents": [],
            "status": "established",
            "confidence": 0.9,
            "metadata": {
                "scientific_basis": {
                    "theory": name,
                    "formula": "",
                    "references": [f"Wikipedia {name}"],
                },
                "provenance": "Wikipedia category API",
            },
        }

    # LOGIC root
    logic = ROOT_CATEGORIES["LOGIC"]
    add_node("LOGIC", logic["name"], 0, "LOGIC", logic["category"], [],
             "The foundation of all reasoning — valid inference and sound argument.")
    roots.append("LOGIC")

    def process(symbol_id: str, category: str, depth: int, tree_path: str,
                cat: str, parent_id: str) -> None:
        if depth > MAX_DEPTH:
            return
        members = get_category_members(category)
        print(f"  [CAT] {category} -> {len(members)} members (depth {depth})")
        for member in members:
            title = member["title"]
            mtype = member["type"]
            # Make a safe symbol_id
            sym_id = title.replace(" ", "_").replace("/", "_").upper()
            if sym_id in visited:
                continue
            child_depth = depth + 1
            child_tree_path = f"{tree_path}/{sym_id}"

            desc = ""
            if mtype == "page" and child_depth <= 3:
                desc = get_page_extract(title)

            add_node(sym_id, title, child_depth, child_tree_path, cat,
                     [parent_id], desc)
            edges.append({
                "source": parent_id,
                "target": sym_id,
                "relation_type": "IS_A" if mtype == "subcat" else "RELATED_TO",
                "confidence": 0.9 if mtype == "subcat" else 0.7,
                "evidence": f"{title} is in Wikipedia Category:{category}",
                "provenance": "Wikipedia categorymembers",
                "bidirectional": False,
            })
            nodes[parent_id]["dependents"].append(sym_id)

            # Recurse into subcategories
            if mtype == "subcat" and child_depth < MAX_DEPTH:
                process(sym_id, category, child_depth, child_tree_path, cat, sym_id)

    # Process each root science
    for symbol_id, info in ROOT_CATEGORIES.items():
        if symbol_id == "LOGIC":
            continue
        print(f"[IMPORT] {symbol_id} (Category:{info['category']}, depth {info['depth']})")
        add_node(symbol_id, info["name"], info["depth"],
                 f"LOGIC/{symbol_id}", info["category"], ["LOGIC"],
                 f"{info['name']} — natural science organized by logical dependencies.")
        edges.append({
            "source": "LOGIC",
            "target": symbol_id,
            "relation_type": "IS_A",
            "confidence": 1.0,
            "evidence": f"{symbol_id} is a branch under LOGIC",
            "provenance": "Wikipedia category",
            "bidirectional": False,
        })
        nodes["LOGIC"]["dependents"].append(symbol_id)
        process(symbol_id, info["category"], info["depth"],
                f"LOGIC/{symbol_id}", info["category"], symbol_id)

    tree = {
        "nodes": nodes,
        "edges": edges,
        "roots": roots,
    }
    return tree


def main() -> None:
    out_path = REPO_ROOT / "data" / "phylogenetic_tree.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print("=== Wikipedia Science Tree Importer ===")
    print(f"Output: {out_path}")
    print(f"Max depth: {MAX_DEPTH}, Max children per node: {MAX_CHILDREN_PER_NODE}")
    print()

    tree = build_tree()

    with out_path.open("w", encoding="utf-8") as f:
        json.dump(tree, f, indent=2, ensure_ascii=False)

    print()
    print(f"=== Done ===")
    print(f"Nodes: {len(tree['nodes'])}")
    print(f"Edges: {len(tree['edges'])}")
    print(f"Roots: {tree['roots']}")
    print(f"Written to {out_path}")


if __name__ == "__main__":
    main()
