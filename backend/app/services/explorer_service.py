import ast
import os
from pathlib import Path
from typing import Any

IGNORED_EXPLORER_DIRS = {
    ".git", ".svn", ".hg", "__pycache__", "node_modules", "venv", ".venv",
    "env", ".env", "dist", "build", "target", ".next", ".nuxt", "coverage",
    ".pytest_cache"
}

class ExplorerService:
    @classmethod
    def get_file_tree(cls, repo_dir: Path, max_depth: int = 4) -> dict[str, Any]:
        """
        Builds a hierarchical tree structure of the repository.
        """
        def build_node(current_path: Path, depth: int) -> dict[str, Any] | None:
            if depth > max_depth:
                return None
            
            name = current_path.name or str(current_path)
            rel_path = current_path.relative_to(repo_dir).as_posix() if current_path != repo_dir else ""

            if current_path.is_file():
                return {
                    "name": name,
                    "path": rel_path,
                    "type": "file",
                    "size": current_path.stat().st_size,
                    "extension": current_path.suffix.lower(),
                }
            elif current_path.is_dir():
                if name in IGNORED_EXPLORER_DIRS and depth > 0:
                    return None
                
                children = []
                try:
                    entries = sorted(os.scandir(current_path), key=lambda e: (not e.is_dir(), e.name.lower()))
                    for entry in entries:
                        child_node = build_node(Path(entry.path), depth + 1)
                        if child_node:
                            children.append(child_node)
                except PermissionError:
                    pass

                return {
                    "name": name if name else "root",
                    "path": rel_path,
                    "type": "directory",
                    "children": children,
                }
            return None

        return build_node(repo_dir, 0) or {"name": "root", "path": "", "type": "directory", "children": []}

    @classmethod
    def read_file_content(cls, repo_dir: Path, relative_file_path: str, max_bytes: int = 500_000) -> dict[str, Any]:
        """
        Safely reads file content while strictly preventing path traversal outside repo_dir.
        """
        clean_rel = relative_file_path.strip().lstrip("/\\")
        target_path = (repo_dir / clean_rel).resolve()
        
        # Security: verify target is within repo_dir
        if not str(target_path).startswith(str(repo_dir.resolve())):
            raise ValueError("Path traversal attempt detected. Access denied.")

        if not target_path.exists() or not target_path.is_file():
            raise FileNotFoundError(f"File not found: {relative_file_path}")

        size = target_path.stat().st_size
        truncated = False
        if size > max_bytes:
            with open(target_path, "rb") as f:
                content_bytes = f.read(max_bytes)
            content = content_bytes.decode("utf-8", errors="replace")
            truncated = True
        else:
            content = target_path.read_text(encoding="utf-8", errors="replace")

        return {
            "path": relative_file_path,
            "size": size,
            "truncated": truncated,
            "content": content,
            "lines_count": len(content.splitlines()),
        }

    @classmethod
    def extract_symbols(cls, repo_dir: Path, relative_file_path: str) -> dict[str, Any]:
        """
        Extracts AST classes, functions, and import statements from Python files.
        """
        file_info = cls.read_file_content(repo_dir, relative_file_path)
        content = file_info["content"]

        if not relative_file_path.endswith(".py"):
            return {
                "path": relative_file_path,
                "language": "Unsupported / Static View Only",
                "symbols": [],
                "imports": [],
            }

        symbols = []
        imports = []

        try:
            tree = ast.parse(content, filename=relative_file_path)
            for node in ast.iter_child_nodes(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append({"name": alias.name, "line": node.lineno})
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    for alias in node.names:
                        imports.append({"name": f"{mod}.{alias.name}", "line": node.lineno})
                elif isinstance(node, ast.ClassDef):
                    methods = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                    symbols.append({
                        "name": node.name,
                        "type": "class",
                        "line": node.lineno,
                        "methods": methods,
                        "docstring": ast.get_docstring(node),
                    })
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    symbols.append({
                        "name": node.name,
                        "type": "function",
                        "line": node.lineno,
                        "docstring": ast.get_docstring(node),
                    })
        except SyntaxError:
            pass

        return {
            "path": relative_file_path,
            "language": "Python",
            "symbols": symbols,
            "imports": imports,
        }

    @classmethod
    def get_module_graph(cls, repo_dir: Path) -> dict[str, Any]:
        """
        Builds a module dependency graph between Python files in the workspace.
        """
        nodes = []
        edges = []
        file_module_map = {}

        for root, dirs, files in os.walk(repo_dir):
            dirs[:] = [d for d in dirs if d not in IGNORED_EXPLORER_DIRS]
            for file in files:
                if file.endswith(".py"):
                    full = Path(root) / file
                    rel = full.relative_to(repo_dir).as_posix()
                    mod_name = rel.replace("/", ".").replace("\\", ".")[:-3]
                    if mod_name.endswith(".__init__"):
                        mod_name = mod_name[:-9]
                    file_module_map[mod_name] = rel
                    nodes.append({"id": rel, "label": Path(rel).stem, "module": mod_name})

        # Discover connections
        for node in nodes:
            rel = node["id"]
            src_path = repo_dir / rel
            try:
                tree = ast.parse(src_path.read_text(encoding="utf-8", errors="ignore"))
                for sub in ast.iter_child_nodes(tree):
                    target_rel = None
                    if isinstance(sub, ast.Import):
                        for a in sub.names:
                            if a.name in file_module_map:
                                target_rel = file_module_map[a.name]
                    elif isinstance(sub, ast.ImportFrom):
                        if sub.module and sub.module in file_module_map:
                            target_rel = file_module_map[sub.module]
                    
                    if target_rel and target_rel != rel:
                        edge = {"source": rel, "target": target_rel}
                        if edge not in edges:
                            edges.append(edge)
            except Exception:
                pass

        return {
            "nodes": nodes[:60], # Bound for rendering
            "edges": edges[:120],
        }
