"""Adds to clothes.txt the clothes that Habbo has put in its public list of furni.

Each line has the number of a garment, its kind and the code of its furni. The kinds are n (NFT), r (rare), l (limited) and
c (any other). A line that is already there is never changed, so a kind written by hand stays.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

SOURCE = "https://www.habbo.com/gamedata/furnidata_json/1"
LIST = Path(__file__).with_name("clothes.txt")
CLOTHES = 23  # the "specialtype" of a furni that gives clothes
FEWEST = 1500  # with fewer, the list of Habbo came wrong


def kind(code, line):
    if "nft" in code or line.startswith("nft"):
        return "n"
    if re.search(r"(^|_)ltd\d\d(_|$)", code):
        return "l"
    if re.search(r"(^|_)r\d\d(_|$)", code):
        return "r"
    return "c"


def clothes(data):
    for furni in data["roomitemtypes"]["furnitype"]:
        code = furni["classname"]
        if furni.get("specialtype") != CLOTHES or not re.fullmatch(r"[\w*.-]+", code):
            continue
        for number in str(furni.get("customparams") or "").split(","):
            if number.strip().isdecimal():
                yield int(number), kind(code, furni.get("furniline") or ""), code


def main(source):
    if source:
        data = json.loads(Path(source).read_text(encoding="utf-8"))
    else:
        request = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0 (clothes-list)"})
        with urllib.request.urlopen(request, timeout=60) as reply:
            data = json.load(reply)
    found = list(clothes(data))
    if len(found) < FEWEST:
        sys.exit(f"only {len(found)} clothes came: the list is left as it was")
    known = {int(line.split()[0]): line for line in LIST.read_text(encoding="utf-8").splitlines() if line.strip()}
    before = len(known)
    for number, letter, code in found:
        known.setdefault(number, f"{number} {letter} {code}")
    LIST.write_text("".join(f"{known[number]}\n" for number in sorted(known)), encoding="utf-8", newline="\n")
    print(f"{len(found)} clothes in Habbo, {len(known) - before} new")


main(sys.argv[1] if len(sys.argv) > 1 else None)
