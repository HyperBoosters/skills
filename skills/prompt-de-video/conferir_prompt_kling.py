#!/usr/bin/env python3
"""Confere o texto de um vídeo em planos numerados e referências opcionais."""

import argparse
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

TIME = r"[0-9]+(?:\.[0-9]+)?"
SHOT = re.compile(rf"^([0-9]+) \(({TIME})-({TIME})s\) (.+)$", re.M)
TAG = re.compile(r"<<<image_([0-9]+)>>>")
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp"}


def positive_seconds(value):
    try:
        seconds = Decimal(value)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("Use uma duração em segundos.") from error
    if not seconds.is_finite() or seconds <= 0:
        raise argparse.ArgumentTypeError("Use uma duração maior que zero.")
    return seconds


def image_numbers(directory):
    numbers = []
    for path in directory.iterdir():
        match = re.match(r"([0-9]+)_", path.name)
        if match and path.suffix.lower() in IMAGE_TYPES and path.is_file():
            numbers.append(int(match[1]))
    return sorted(numbers)


def check(text, images, duration, calm):
    errors, warnings = [], []
    shots = [(int(number), Decimal(start), Decimal(end), action)
             for number, start, end, action in SHOT.findall(text)]
    if not shots:
        return ["Use planos como '1 (0-1.5s) PLANO FECHADO: ação'."], warnings, shots
    if shots[0][1] != 0:
        errors.append("O primeiro plano precisa começar em 0 s.")
    end_before = Decimal(0)
    for expected, (number, start, end, content) in enumerate(shots, start=1):
        if number != expected:
            errors.append(f"Esperado plano {expected}, encontrado {number}.")
        if expected > 1 and start != end_before:
            errors.append(f"Há um intervalo ou sobreposição antes do plano {number}.")
        if end <= start:
            errors.append(f"O plano {number} precisa terminar depois de começar.")
        framing, separator, action = content.partition(":")
        if not re.search(r"\b[A-ZÁÀÂÃÉÊÍÓÔÕÚÇ]{4,}\b", framing):
            errors.append(f"Indique o enquadramento em maiúsculas no plano {number}.")
        if not separator or not action.strip():
            errors.append(f"Escreva a ação depois dos dois pontos no plano {number}.")
        if len(action.split()) > 45:
            warnings.append(f"Encurte a descrição do plano {number} ou divida a ação.")
        end_before = end
    if duration is not None and end_before != duration:
        errors.append(f"Os planos terminam em {end_before} s. Duração pedida: {duration} s.")
    if end_before / len(shots) > (Decimal("3.5") if calm else Decimal("2.2")):
        warnings.append("Considere planos mais curtos se a ação pedir ritmo.")

    tags = sorted({int(match) for match in TAG.findall(text)})
    if re.search(r"@image\s*[0-9]", text, re.I):
        errors.append("Troque a menção digitada por uma referência como <<<image_1>>>.")
    if tags != images or images != list(range(1, len(images) + 1)):
        errors.append(f"Referências no texto {tags} e imagens da pasta {images}. Use índices seguidos desde 1.")
    return errors, warnings, shots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path, help="texto dos planos em UTF-8")
    parser.add_argument("--segundos", type=positive_seconds, help="duração esperada")
    parser.add_argument("--calma", action="store_true", help="aceitar planos mais longos sem aviso de ritmo")
    args = parser.parse_args()
    try:
        text = args.arquivo.read_text(encoding="utf-8")
        images = image_numbers(args.arquivo.parent)
        errors, warnings, shots = check(text, images, args.segundos, args.calma)
    except (OSError, ValueError, ArithmeticError) as error:
        print(f"Erro na leitura do texto: {error}", file=sys.stderr)
        return 1
    for message in errors:
        print(f"ERRO: {message}")
    for message in warnings:
        print(f"AVISO: {message}")
    status = "BARRADO" if errors else "PASSA"
    plans_label = "plano" if len(shots) == 1 else "planos"
    refs_label = "referência numerada" if len(images) == 1 else "referências numeradas"
    print(f"{status}: {len(shots)} {plans_label}, {len(images)} {refs_label}.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
