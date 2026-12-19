#!/usr/bin/env python3
"""
Verificações do repositório antes de um commit ou da entrega.

Uso:
    python3 tools/check_notebooks.py            # varre a pasta de trabalho
    python3 tools/check_notebooks.py --staged   # só o que está no commit (hook)
    python3 tools/check_notebooks.py --final    # exige notebook pronto para entregar

Erros (saída 1): padrões de chave, token, senha, matrícula ou e-mail de login
no texto ou nas saídas das células, arquivos .env e emojis.
Avisos: célula de código sem célula de texto antes e saídas muito longas.
Com --final, avisos e marcas "A PREENCHER" também viram erro.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "tools", ".ipynb_checkpoints", "__pycache__", "wandb", ".venv", "venv"}
TEXT_SUFFIXES = {".ipynb", ".py", ".md", ".txt", ".csv", ".json", ".jsonl", ".yml", ".yaml", ".toml", ".cfg", ".sh"}
LONG_OUTPUT_CHARS = 5000
PLACEHOLDER = "A PREENCHER"

SECRET_PATTERNS = {
    "token JWT": r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}",
    "chave estilo OpenAI": r"\bsk-[A-Za-z0-9_-]{20,}",
    "chave do W&B": r"\bwandb_v\d[A-Za-z0-9_]{10,}",
    "chave do W&B escrita no texto": r"WANDB_API_KEY[\"']?\]?\s*=\s*[\"'][^\"']{6,}[\"']",
    "cabeçalho Bearer": r"Bearer\s+[A-Za-z0-9._~+/-]{20,}",
    "token do GitHub": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})",
    "chave do Langfuse": r"\b(?:pk|sk)-lf-[A-Za-z0-9-]{10,}",
    "senha escrita no texto": r"(?i)password(?:_confirmation)?\s*=\s*[\"'][^\"']{3,}[\"']",
    "matrícula escrita no texto": r"registration_number\s*=\s*[\"']\d{4,}[\"']",
    "api_key escrita no texto": r"api_key\s*=\s*[\"'](?!\.\.\.)[^\"']{8,}[\"']",
    "e-mail de login da PUC": r"[A-Za-z0-9._-]+@pucminas\.edu\.br",
}
EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF←-⇿⌀-⏿☀-➿⬀-⯿️‍]"
)


def strings_in(value):
    """Collect every string inside a nested JSON value."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings_in(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings_in(item)


def scan_text(label, text, errors):
    for name, pattern in SECRET_PATTERNS.items():
        if re.search(pattern, text):
            errors.append(f"{label}: {name}")
    if EMOJI.search(text):
        errors.append(f"{label}: emoji ou símbolo gráfico")


def check_file(rel, raw, errors, warnings, placeholders):
    if Path(rel).name.startswith(".env") or Path(rel).suffix == ".env":
        errors.append(f"{rel}: arquivo de ambiente não pode ir para o repositório")
        return
    if Path(rel).suffix.lower() not in TEXT_SUFFIXES:
        return
    if not rel.endswith(".ipynb"):
        scan_text(rel, raw, errors)
        return
    try:
        notebook = json.loads(raw)
    except json.JSONDecodeError:
        errors.append(f"{rel}: JSON inválido")
        return
    cells = notebook.get("cells", [])
    for index, cell in enumerate(cells):
        source = "".join(cell.get("source", []))
        where = f"{rel} célula {index + 1}"
        scan_text(where, source, errors)
        if PLACEHOLDER in source:
            placeholders.append(where)
        for output_text in strings_in(cell.get("outputs", [])):
            scan_text(f"{where} (saída)", output_text, errors)
            if len(output_text) > LONG_OUTPUT_CHARS:
                warnings.append(f"{where}: saída com mais de {LONG_OUTPUT_CHARS} caracteres, reduzir")
        if cell.get("cell_type") == "code" and source.strip():
            previous = cells[index - 1] if index else None
            if not previous or previous.get("cell_type") != "markdown":
                warnings.append(f"{where}: célula de código sem célula de texto antes")


def staged_files():
    names = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split("\0")
    for name in filter(None, names):
        blob = subprocess.run(
            ["git", "show", f":{name}"], cwd=ROOT, capture_output=True, check=True
        ).stdout
        yield name, blob.decode("utf-8", errors="replace")


def working_files():
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if path.is_file() and not (set(rel.parts) & SKIP_DIRS):
            if path.suffix.lower() in TEXT_SUFFIXES or path.name.startswith(".env"):
                yield rel.as_posix(), path.read_text(encoding="utf-8", errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--staged", action="store_true", help="verifica só o que está no commit")
    parser.add_argument("--final", action="store_true", help="exige notebook pronto para entregar")
    args = parser.parse_args()

    errors, warnings, placeholders = [], [], []
    files = staged_files() if args.staged else working_files()
    for rel, raw in files:
        if rel.startswith("tools/"):
            continue
        check_file(rel, raw, errors, warnings, placeholders)

    for item in errors:
        print(f"ERRO   {item}")
    if not args.staged:
        for item in warnings:
            print(f"AVISO  {item}")
        print(f"Marcas '{PLACEHOLDER}' restantes: {len(placeholders)}")
        if args.final:
            for item in placeholders:
                print(f"PENDENTE {item}")

    failed = bool(errors) or (args.final and (warnings or placeholders))
    if errors and args.staged:
        print("Commit bloqueado: remova os itens acima. Se uma credencial foi digitada, troque-a.")
    print("Resultado:", "FALHOU" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
