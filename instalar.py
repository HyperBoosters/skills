#!/usr/bin/env python3
"""Instala as skills do HyperBoosters em um projeto local."""

import argparse
import difflib
import errno
import hashlib
import json
import os
import stat
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

TOOLS = {"claude": ".claude", "codex": ".agents", "gemini": ".gemini"}
FILES = {
    "hyperboosters": ("SKILL.md",),
    "consciencia": ("SKILL.md", "consciencia.py"),
    "evoluir": ("SKILL.md",),
    "prompt-de-video": ("SKILL.md", "conferir_prompt_kling.py", "exemplo.txt"),
    "pausa-comica": ("SKILL.md",),
    "critica-rapida": ("SKILL.md",),
}
SOURCE = Path(__file__).resolve().parent / "skills"


def kind(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return "ausente"
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return "atalho"
    if stat.S_ISDIR(info.st_mode):
        return "pasta"
    if stat.S_ISREG(info.st_mode):
        return "arquivo"
    return "tipo especial"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_record(path, base):
    if kind(path) == "ausente":
        return {"version": 1, "files": {}, "dirs": []}
    if kind(path) != "arquivo":
        raise ValueError("O registro da instalação precisa ser um arquivo comum.")
    record = json.loads(path.read_text(encoding="utf-8"))
    allowed_files = {f"{skill}/{name}" for skill, names in FILES.items() for name in names}
    tools_dir = base.parent.name
    skills_dir = f"{tools_dir}/skills"
    allowed_dirs = {tools_dir, skills_dir, *(f"{skills_dir}/{skill}" for skill in FILES)}
    if (
        not isinstance(record, dict)
        or record.get("version") != 1
        or not isinstance(record.get("files"), dict)
        or not isinstance(record.get("dirs"), list)
        or any(
            name not in allowed_files or not isinstance(value, str) or len(value) != 64
            or any(char not in "0123456789abcdef" for char in value)
            for name, value in record["files"].items()
        )
        or any(not isinstance(name, str) or name not in allowed_dirs for name in record["dirs"])
    ):
        raise ValueError(f"Registro inválido para {base.parent.name}/skills.")
    return record


def save_record(path, record):
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(record, stream, indent=2)
            stream.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextmanager
def installation_lock(path):
    try:
        path.touch(exist_ok=False)
    except FileExistsError as error:
        raise ValueError(f"Já existe uma trava da instalação em {path.name}.") from error
    try:
        yield
    finally:
        path.unlink()


def show_difference(target, relative, incoming):
    current_kind = kind(target)
    if current_kind not in {"arquivo", "ausente"}:
        print(f"  {relative}: projeto tem {current_kind}, pacote tem arquivo.")
        return
    current = target.read_bytes() if current_kind == "arquivo" else b""
    if current == incoming:
        print(f"  {relative}: conteúdo igual.")
        return
    try:
        left, right = (data.decode("utf-8").splitlines(keepends=True) for data in (current, incoming))
    except UnicodeError:
        print(f"  {relative}: conteúdo diferente. O arquivo do projeto está fora de UTF-8.")
        return
    before = f"projeto/{relative}" if current_kind == "arquivo" else f"ausente/{relative}"
    for line in difflib.unified_diff(left, right, before, f"pacote/{relative}"):
        print(line.rstrip("\n"))


def installation_plan(base, record):
    plan = {}
    for skill, names in FILES.items():
        target = base / skill
        status = kind(target)
        incoming = {f"{skill}/{name}": (SOURCE / skill / name).read_bytes() for name in names}
        if status == "ausente":
            if any(relative in record["files"] for relative in incoming):
                print(f"Preservada {skill}: há uma instalação anterior no registro. Use --desfazer primeiro.")
            else:
                print(f"Copiar: {skill}")
                plan[skill] = incoming
        else:
            print(f"Preservada {skill}: o projeto já tem {status} com esse nome.")
            if status == "pasta":
                for relative, content in incoming.items():
                    show_difference(base / relative, relative, content)
    return plan


def remove_empty(path):
    try:
        path.rmdir()
    except OSError as error:
        if error.errno not in {errno.ENOTEMPTY, errno.EEXIST, errno.ENOENT}:
            raise


def install(base, record_path, record, simulate):
    plan = installation_plan(base, record)
    if simulate or not plan:
        message = "Previstas" if simulate else "Instaladas"
        print(f"{message}: {len(plan)} de {len(FILES)} skills.")
        return
    created_dirs, created_files = [], []
    project = record_path.parent
    try:
        for path in (base.parent, base):
            if kind(path) == "ausente":
                path.mkdir()
                created_dirs.append(path)
        for skill in plan:
            path = base / skill
            path.mkdir()
            created_dirs.append(path)
        for path in created_dirs:
            relative = path.relative_to(project).as_posix()
            if relative not in record["dirs"]:
                record["dirs"].append(relative)
        for incoming in plan.values():
            for relative, content in incoming.items():
                path = base / relative
                with path.open("xb") as stream:
                    created_files.append(path)
                    stream.write(content)
                record["files"][relative] = digest(content)
        save_record(record_path, record)
    except (OSError, ValueError):
        for path in reversed(created_files):
            path.unlink(missing_ok=True)
        for path in reversed(created_dirs):
            remove_empty(path)
        raise
    print(f"Instaladas: {len(plan)} de {len(FILES)} skills.")


def uninstall(base, record_path, record, simulate):
    remaining = {}
    removed = 0
    for relative, expected in record["files"].items():
        path = base / relative
        parent = kind(path.parent)
        status = kind(path) if parent == "pasta" else parent
        if status == "ausente":
            continue
        if parent == "pasta" and status == "arquivo" and digest(path.read_bytes()) == expected:
            if not simulate:
                path.unlink()
            removed += 1
        else:
            print(f"Mantido: {relative} mudou desde a instalação.")
            remaining[relative] = expected
    if not simulate and kind(record_path) == "arquivo":
        for name in sorted(set(record["dirs"]), key=lambda item: item.count("/"), reverse=True):
            path = record_path.parent / name
            if kind(path) == "pasta":
                remove_empty(path)
        if remaining:
            record["files"] = remaining
            save_record(record_path, record)
        else:
            record_path.unlink()
    message = "Previstos para remoção" if simulate else "Removidos"
    unit = "arquivo" if removed == 1 else "arquivos"
    print(f"{message}: {removed} {unit}. Mantidos por alteração: {len(remaining)}.")


def run(args, project):
    base = project / TOOLS[args.ferramenta] / "skills"
    for path in (base.parent, base):
        if kind(path) not in {"ausente", "pasta"}:
            raise ValueError(f"{path.name} precisa ser uma pasta comum do projeto.")
    record_path = project / f".hyperboosters-{args.ferramenta}.json"
    record = read_record(record_path, base)
    action = uninstall if args.desfazer else install
    action(base, record_path, record, args.simular)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ferramenta", required=True, choices=TOOLS, help="ferramenta da sessão")
    parser.add_argument("--destino", type=Path, default=Path.cwd(), help="raiz existente do projeto")
    parser.add_argument("--simular", action="store_true", help="mostrar as ações sem gravar nada")
    parser.add_argument("--desfazer", action="store_true", help="remover arquivos registrados e ainda iguais")
    args = parser.parse_args()
    try:
        project = args.destino.resolve(strict=True)
        if not project.is_dir() or project == Path.home().resolve():
            raise ValueError("Indique uma pasta de projeto.")
        if args.simular:
            run(args, project)
        else:
            with installation_lock(project / f".hyperboosters-{args.ferramenta}.lock"):
                run(args, project)
    except (OSError, ValueError) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
