#!/usr/bin/env python3
"""Generate a deck of playing cards by compositing suit/rank art onto a card template.

Fixes over the original cards_creator.py:
  - No hardcoded Windows paths ("H:/...") -- paths default to this script's folder
    and can be overridden on the command line.
  - Suits are driven from an explicit list instead of os.listdir(main_folder), which
    used to pick up unrelated entries (card.png, created_cards/, the script itself)
    and misalign against sub_folder by position.
  - Overlays (rank number + suit symbol) are pasted using their own alpha channel as
    a mask, so transparent PNGs actually blend instead of pasting as opaque squares.
  - Each card is composited once in memory and saved once, instead of being saved
    and reopened from disk after every paste.
  - Missing suit folders / rank images are reported and skipped instead of crashing
    or silently misnumbering the deck.
  - No forced Image.show() per card; pass --show to preview as it builds.
"""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

SUITS = ["clover", "spade", "heart", "diamond"]

SIZE_NUMBER = (70, 70)
SIZE_SYMBOL = (90, 100)
SIZE_MAIN = (450, 666)

# (left, upper, right, lower) -- each box's size must match the resized overlay it holds.
BOX_MAIN = (150, 160, 600, 826)
BOX_UPPER_SYMBOL = (40, 140, 130, 240)
BOX_LOWER_SYMBOL = (620, 695, 710, 795)
BOX_UPPER_NUMBER = (40, 60, 110, 130)
BOX_LOWER_NUMBER = (620, 800, 690, 870)

log = logging.getLogger("cards_creator")


@dataclass(frozen=True)
class Paths:
    base: Path
    card_template: Path
    number_dir: Path
    symbol_dir: Path
    output_dir: Path

    @classmethod
    def from_base(cls, base: Path) -> "Paths":
        return cls(
            base=base,
            card_template=base / "card.png",
            number_dir=base / "number",
            symbol_dir=base / "symbol",
            output_dir=base / "created_cards",
        )


def load_rgba(path: Path, size: tuple[int, int] | None = None) -> Image.Image:
    img = Image.open(path).convert("RGBA")
    if size is not None:
        img = img.resize(size)
    return img


def paste_overlay(base: Image.Image, overlay: Image.Image, box: tuple[int, int, int, int], rotate_180: bool) -> None:
    if rotate_180:
        overlay = overlay.rotate(180)
    base.paste(overlay, box, overlay)


def generate_deck(paths: Paths, suits: list[str], rotate_lower: bool, show: bool) -> int:
    if not paths.card_template.exists():
        raise FileNotFoundError(f"Card template not found: {paths.card_template}")

    paths.output_dir.mkdir(parents=True, exist_ok=True)
    template = load_rgba(paths.card_template)

    generated = 0
    for suit in suits:
        suit_dir = paths.base / suit
        if not suit_dir.is_dir():
            log.warning("Skipping %r: folder %s does not exist", suit, suit_dir)
            continue

        symbol_path = paths.symbol_dir / f"{suit}.png"
        if not symbol_path.exists():
            log.warning("Skipping %r: missing symbol art %s", suit, symbol_path)
            continue
        symbol_art = load_rgba(symbol_path, SIZE_SYMBOL)

        rank_files = sorted(p for p in suit_dir.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
        if not rank_files:
            log.warning("Skipping %r: no rank images found in %s", suit, suit_dir)
            continue

        for rank_file in rank_files:
            rank_name = rank_file.stem
            number_path = paths.number_dir / f"{rank_name}.png"
            if not number_path.exists():
                log.warning("Skipping %s of %s: missing number art %s", rank_name, suit, number_path)
                continue

            number_art = load_rgba(number_path, SIZE_NUMBER)
            main_art = load_rgba(rank_file, SIZE_MAIN)

            card = template.copy()
            paste_overlay(card, main_art, BOX_MAIN, rotate_180=False)
            paste_overlay(card, symbol_art, BOX_UPPER_SYMBOL, rotate_180=False)
            paste_overlay(card, symbol_art, BOX_LOWER_SYMBOL, rotate_180=rotate_lower)
            paste_overlay(card, number_art, BOX_UPPER_NUMBER, rotate_180=False)
            paste_overlay(card, number_art, BOX_LOWER_NUMBER, rotate_180=rotate_lower)

            out_path = paths.output_dir / f"{rank_name}{suit}.png"
            card.save(out_path)
            generated += 1
            log.info("Saved %s", out_path)

            if show:
                card.show()

    return generated


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Folder containing card.png, number/, symbol/, and the suit folders (default: this script's folder)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Where to write generated cards (default: <base-dir>/created_cards)",
    )
    parser.add_argument(
        "--suits",
        type=lambda s: [x.strip() for x in s.split(",") if x.strip()],
        default=SUITS,
        help=f"Comma-separated suit folder names (default: {','.join(SUITS)})",
    )
    parser.add_argument(
        "--no-rotate-lower",
        dest="rotate_lower",
        action="store_false",
        help="Don't rotate the lower-corner rank/suit 180 degrees (default: rotate, matching real cards)",
    )
    parser.add_argument("--show", action="store_true", help="Open each card as it's generated")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s: %(message)s")

    paths = Paths.from_base(args.base_dir)
    if args.output_dir is not None:
        paths = Paths(paths.base, paths.card_template, paths.number_dir, paths.symbol_dir, args.output_dir)

    generated = generate_deck(paths, args.suits, args.rotate_lower, args.show)
    log.info("Done: %d card(s) generated in %s", generated, paths.output_dir)
    return 0 if generated else 1


if __name__ == "__main__":
    raise SystemExit(main())
