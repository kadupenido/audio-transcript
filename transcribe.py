#!/usr/bin/env python3
"""Transcreve arquivos MP3 de uma pasta para TXT usando faster-whisper."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from faster_whisper import WhisperModel

# Whisper usa ISO 639-1; português (incl. Brasil) é "pt". Aceitamos aliases comuns.
LANGUAGE_ALIASES = {
    "pt-br": "pt",
    "pt_br": "pt",
    "ptbr": "pt",
    "portuguese": "pt",
    "portugues": "pt",
}


def resolve_language(language: str) -> str:
    normalized = language.strip().lower().replace("_", "-")
    return LANGUAGE_ALIASES.get(normalized, normalized)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcreve todos os .mp3 de uma pasta para .txt"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=Path("input"),
        help="Pasta com os arquivos .mp3 (padrão: input)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output"),
        help="Pasta de saída dos .txt (padrão: output)",
    )
    parser.add_argument(
        "--model",
        default="small",
        help="Modelo Whisper (padrão: small)",
    )
    parser.add_argument(
        "--language",
        default="pt-br",
        help="Idioma da transcrição (padrão: pt-br; Whisper usa o código pt)",
    )
    parser.add_argument(
        "--device",
        choices=("auto", "cpu", "cuda"),
        default="auto",
        help="Dispositivo de inferência (padrão: auto)",
    )
    return parser.parse_args()


def resolve_device(device: str) -> str:
    if device != "auto":
        return device
    try:
        import ctranslate2

        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda"
    except Exception:
        pass
    return "cpu"


def resolve_compute_type(device: str) -> str:
    if device == "cuda":
        return "float16"
    return "int8"


def list_mp3_files(folder: Path) -> list[Path]:
    seen: set[Path] = set()
    files: list[Path] = []
    for pattern in ("*.mp3", "*.MP3"):
        for path in sorted(folder.glob(pattern)):
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(path)
    return files


def transcribe_file(
    model: WhisperModel,
    mp3_path: Path,
    out_path: Path,
    language: str,
) -> None:
    segments, _ = model.transcribe(
        str(mp3_path),
        language=language,
        vad_filter=True,
    )
    text = " ".join(seg.text.strip() for seg in segments).strip()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")


def main() -> int:
    args = parse_args()
    input_dir = args.input

    if not input_dir.exists():
        print(f"Erro: pasta não encontrada: {input_dir}", file=sys.stderr)
        return 1
    if not input_dir.is_dir():
        print(f"Erro: não é uma pasta: {input_dir}", file=sys.stderr)
        return 1

    mp3_files = list_mp3_files(input_dir)
    if not mp3_files:
        print(f"Erro: nenhum arquivo .mp3 em {input_dir}", file=sys.stderr)
        return 1

    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)
    language = resolve_language(args.language)
    device = resolve_device(args.device)
    compute_type = resolve_compute_type(device)

    if language != args.language.strip().lower():
        print(f"Idioma: {args.language} → {language} (código Whisper)")
    else:
        print(f"Idioma: {language}")

    print(f"Carregando modelo '{args.model}' ({device}, {compute_type})...")
    model = WhisperModel(args.model, device=device, compute_type=compute_type)

    ok = 0
    failed = 0

    for mp3_path in mp3_files:
        out_path = output_dir / f"{mp3_path.stem}.txt"
        print(f"Transcrevendo: {mp3_path.name} → {out_path.name}")
        try:
            transcribe_file(model, mp3_path, out_path, language)
            ok += 1
        except Exception as exc:
            failed += 1
            print(f"  Falha em {mp3_path.name}: {exc}", file=sys.stderr)

    print(f"\nConcluído: {ok} OK, {failed} falha(s).")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
