#!/usr/bin/env python3
"""Exibe as anotações locais do projeto."""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

SECTIONS = {
    "decisoes": ("Decisões vigentes", ("texto", "fonte"), ("ate",)),
    "prazos": ("Prazos", ("texto",), ("ate",)),
    "assinaturas": ("Saldo de assinaturas", ("nome",), ("lido_em", "valido_ate")),
    "projetos": ("Projetos", ("nome", "estado"), ()),
}


def field(entry, name):
    value = entry.get(name, "")
    if not isinstance(value, str):
        raise ValueError(f"{name} deve ser texto.")
    return " ".join(value.split())


def read_date(entry, name):
    value = field(entry, name)
    if not value:
        return None
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError(f"Use AAAA-MM-DD em {name}.")
    return parsed


def read_notes(path):
    if not path.exists():
        return {}
    notes = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(notes, dict) or notes.keys() - SECTIONS.keys():
        raise ValueError("Esperado um objeto com as quatro listas descritas na skill.")
    for name, (_, required, dates) in SECTIONS.items():
        items = notes.get(name, [])
        if not isinstance(items, list):
            raise ValueError(f"{name} deve ser uma lista.")
        for index, entry in enumerate(items, start=1):
            try:
                if not isinstance(entry, dict) or any(not field(entry, key) for key in required):
                    raise ValueError(f"Preencha os campos {', '.join(required)}.")
                for key in dates:
                    read_date(entry, key)
                if name == "prazos" and not field(entry, "ate"):
                    raise ValueError("Preencha a data em ate.")
                if name == "assinaturas":
                    balance, source = field(entry, "saldo"), field(entry, "fonte")
                    if balance and (not source or not read_date(entry, "lido_em")):
                        raise ValueError("Saldo informado precisa de fonte e data de leitura.")
            except ValueError as error:
                raise ValueError(f"{name}, item {index}. {error}") from error
    return notes


def decisions(items, today):
    for entry in items:
        expires = read_date(entry, "ate")
        if expires is None or expires >= today:
            end = f", até {expires}" if expires else ""
            yield f"{field(entry, 'texto')} (fonte: {field(entry, 'fonte')}{end})"


def deadlines(items, today):
    for entry in sorted(items, key=lambda item: read_date(item, "ate")):
        due = read_date(entry, "ate")
        late = " (vencido)" if due < today else ""
        yield f"{due}{late}: {field(entry, 'texto')}"


def balances(items, today):
    for entry in items:
        name, balance = field(entry, "nome"), field(entry, "saldo")
        if not balance:
            yield f"{name}: desconhecido."
            continue
        read_on = read_date(entry, "lido_em")
        valid_until = read_date(entry, "valido_ate") or read_on
        status = " | leitura vencida" if valid_until < today else ""
        yield f"{name}: {balance} (lido em {read_on}, fonte: {field(entry, 'fonte')}{status})"


def summary(notes, today):
    lines = [f"# Estado do projeto em {today}"]
    groups = (
        decisions(notes.get("decisoes", []), today),
        deadlines(notes.get("prazos", []), today),
        balances(notes.get("assinaturas", []), today),
        (f"{field(entry, 'nome')}: {field(entry, 'estado')}" for entry in notes.get("projetos", [])),
    )
    for (title, _, _), group in zip(SECTIONS.values(), groups):
        lines.extend(("", f"## {title}"))
        lines.extend([f"- {item}" for item in group] or ["- Sem registro."])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projeto", type=Path, default=Path.cwd(), help="raiz existente do projeto")
    parser.add_argument("--iniciar", action="store_true", help="criar um registro vazio sem substituir o atual")
    args = parser.parse_args()
    try:
        if not args.projeto.is_dir():
            raise ValueError("A pasta do projeto precisa existir.")
        folder = args.projeto / ".consciencia"
        path = folder / "estado.json"
        if folder.is_symlink() or path.is_symlink():
            raise ValueError("Use uma pasta e um arquivo comuns do projeto.")
        if path.exists() and not path.is_file():
            raise ValueError("estado.json precisa ser um arquivo comum.")
        if args.iniciar:
            folder.mkdir(exist_ok=True)
            try:
                with path.open("x", encoding="utf-8") as stream:
                    json.dump(dict.fromkeys(SECTIONS, []), stream, indent=2)
                    stream.write("\n")
            except FileExistsError:
                print("Registro existente preservado.")
        print(summary(read_notes(path), date.today()))
    except (OSError, ValueError) as error:
        print(f"Erro em .consciencia/estado.json: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
