# Generate_Pack_Cards
read me.md  
1. choose four icons (example : clover , heart , diamond , spade ) 
2. create a folder named symbol and fill  the icon pics  
3. Create four folders with each symbol name and keep 13 random pictures  (jpg/png) and rename each card to corresponding numbers to be printed on card (2.jpg, k.jpg)
4. fill resize for pictures inside the code 
5. create a new folder and rename the output folder in code 
6. change  every folder name in the pytho code     
7. didnot add joker cards

generates only 52 cards

modules used   PIL   Os  Sys


EXPRERIMERTN

## `cards_creator_v2.py`

A reworked version of `Cards Anime/cards_creator.py` that fixes several bugs in the
original:

- No hardcoded `H:/` paths — defaults to the script's own folder, override with
  `--base-dir` / `--output-dir`.
- Suits come from an explicit `--suits` list instead of `os.listdir(main_folder)`,
  which used to pick up unrelated entries (`card.png`, `created_cards/`, the script
  itself) and misalign against the suit order.
- Overlay art (rank number + suit symbol) is pasted using its own alpha channel as a
  mask, so transparent PNGs actually blend instead of pasting as opaque squares.
- Each card is composited once in memory and saved once, instead of being saved and
  reopened from disk after every paste.
- Missing suit folders or rank images are logged and skipped instead of crashing or
  silently misnumbering the deck.
- The bottom-right rank/suit is rotated 180°, matching real playing cards (disable
  with `--no-rotate-lower`).
- No forced `Image.show()` per card — pass `--show` to preview as it builds.

Usage:

```
python3 "Cards Anime/cards_creator_v2.py" [--base-dir DIR] [--output-dir DIR] \
    [--suits clover,spade,heart,diamond] [--no-rotate-lower] [--show] [-v]
```
