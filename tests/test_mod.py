"""Checks for the Vanilla Outpost Modules mod.

The first tests read only this repository. The tests that use the ``game`` fixture compare the mod
with an installed game: they skip when VOM_GAME is unset, and fail when it is set to a folder that
is not a Barotrauma install with Home & Harbor.
"""

from __future__ import annotations

import gzip
import os
import re
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "VanillaOutpostModules"
PREFIX = "vanillaoutpostmodules"
OUTPOSTS = "Content/Map/Outposts"
DLC = "DLC/Home & Harbor"

# A module still under construction is saved by its identifier, so a published pair never changes.
MODULES = {
    "storage01": "StorageModule_01",
    "storage02": "StorageModule_02",
    "storage03": "StorageModule_03",
    "storage04": "StorageModule_04",
    "clown01": "ClownDistrict_Module_01",
    "clown02": "ClownDistrict_Module_02",
    "clown03": "Clown_G1",
    "clown04": "Clown_G2",
    "clown05": "Clown_G3",
    "clown06": "Clown_G4",
    "husk01": "HuskDistrict_Module_01",
    "husk02": "HuskDistrict_Module_02",
    "husk03": "Husk_G1",
    "husk04": "Husk_G2",
}
RESEARCH = {
    "storage": "outpostessentials",
    "clown": "clowndecoration",
    "husk": "huskdecoration",
}
ENTRIES = list(ET.parse(MOD / "Map/VanillaModulePrefabs.xml").getroot())
TEXTS = list(ET.parse(MOD / "Texts/English.xml").getroot())

each_entry = pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry.get("identifier"))


def text_of(tag: str) -> str:
    """Return the English text stored under a tag."""
    return next(element.text or "" for element in TEXTS if element.tag == tag)


def described(entry: ET.Element) -> tuple[str, str]:
    """Return the contents and the doorways that a module's description states."""
    text = text_of(entry.attrib["description"])
    match = re.fullmatch(
        r"The base game's (?:storage|clown|husk) module, with (.+)\. Doorways?: ([a-z, ]+)\.", text
    )
    assert match, f"unexpected description: {text}"
    return match[1], match[2]


def lowered(element: ET.Element) -> dict[str, str]:
    """Return attributes by lowercase name, because the game's files mix the letter case."""
    return {name.lower(): value for name, value in element.attrib.items()}


def test_mod_ships_only_its_own_three_files() -> None:
    files = sorted(path.relative_to(MOD).as_posix() for path in MOD.rglob("*") if path.is_file())
    assert files == ["Map/VanillaModulePrefabs.xml", "Texts/English.xml", "filelist.xml"]


def test_filelist_loads_both_files_and_requires_the_dlc() -> None:
    parts = list(ET.parse(MOD / "filelist.xml").getroot())
    dependencies = [part for part in parts if part.tag == "Dependency"]
    assert [(part.tag, part.get("file")) for part in parts if part.tag != "Dependency"] == [
        ("PurchasableOutpostModules", "%ModDir%/Map/VanillaModulePrefabs.xml"),
        ("Text", "%ModDir%/Texts/English.xml"),
    ]
    assert len(dependencies) == 1
    assert dependencies[0].get("SteamAppIds") == "3714450"
    assert dependencies[0].get("isoptional") == "False"


def test_every_module_has_one_entry_with_its_fixed_identifier() -> None:
    assert [(entry.get("identifier"), entry.get("modulefile")) for entry in ENTRIES] == [
        (f"{PREFIX}_{key}", f"{OUTPOSTS}/{name}.sub") for key, name in MODULES.items()
    ]


@each_entry
def test_entry_has_the_agreed_shape(entry: ET.Element) -> None:
    key = entry.attrib["identifier"].removeprefix(f"{PREFIX}_")
    price = int(entry.attrib["price"])
    assert entry.attrib == {
        "identifier": f"{PREFIX}_{key}",
        "name": f"{PREFIX}.{key}.name",
        "description": f"{PREFIX}.{key}.description",
        "category": "misc",
        "TimeStepsToBuild": "1",
        "modulefile": entry.get("modulefile"),
        "price": str(price),
    }
    assert price > 0
    assert price % 50 == 0
    assert [(child.tag, child.attrib) for child in entry] == [
        ("ResourceCost", {"item": "constructionmaterials", "amount": entry[0].get("amount")}),
        ("RequiredResearch", {"identifier": RESEARCH[key[:-2]]}),
    ]


def test_texts_are_exactly_the_ones_the_entries_use() -> None:
    used = [entry.attrib[kind] for entry in ENTRIES for kind in ("name", "description")]
    assert [element.tag for element in TEXTS] == used
    assert all((element.text or "").strip() for element in TEXTS)


def test_readme_table_matches_the_mod() -> None:
    expected = []
    for entry in ENTRIES:
        contents, doorways = described(entry)
        file = f"`{Path(entry.attrib['modulefile']).stem}`"
        materials = entry[0].attrib["amount"]
        name = text_of(entry.attrib["name"])
        expected.append([name, file, doorways, entry.attrib["price"], materials, contents])
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    rows = [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in readme.splitlines()
        if re.match(r"\| (Storage|Clown|Husk) Module ", line)
    ]
    assert rows == expected


@pytest.fixture(scope="session")
def game() -> Path:
    """Return the installed game's folder; skip without VOM_GAME, fail when it is a wrong folder."""
    folder = os.environ.get("VOM_GAME")
    if folder is None:
        pytest.skip("set VOM_GAME to the Barotrauma folder to compare the mod with the game")
    path = Path(folder)
    if not (path / DLC / "filelist.xml").is_file():
        pytest.fail(f"VOM_GAME is not a Barotrauma install with Home & Harbor: {folder!r}")
    return path


@pytest.fixture(scope="session")
def dlc_modules(game: Path) -> list[dict[str, str]]:
    """Return the attributes of every module entry in the DLC's own list."""
    listed = ET.parse(game / DLC / OUTPOSTS / "OutpostModulePrefabs.xml").getroot()
    return [lowered(entry) for entry in listed]


def elements_with_identifier(folder: Path) -> Iterator[tuple[str, str]]:
    """Yield the tag and identifier of every element that has one, in all XML files of a folder."""
    for path in folder.rglob("*.xml"):
        for element in ET.parse(path).iter():
            if "identifier" in element.attrib:
                yield element.tag, element.attrib["identifier"]


@each_entry
def test_module_file_is_the_one_named_and_has_the_stated_doorways(
    game: Path, entry: ET.Element
) -> None:
    file = Path(entry.attrib["modulefile"])
    # Windows ignores letter case and Linux servers do not, so compare with the folder listing.
    assert file.name in os.listdir(game / file.parent)
    header = lowered(ET.fromstring(gzip.decompress((game / file).read_bytes())))
    assert header["type"] == "OutpostModule"
    assert header["name"] == file.stem
    stated = re.split(r", | and ", described(entry)[1])
    assert sorted(stated) == sorted(header["gappositions"].lower().split(", "))


@each_entry
def test_dlc_lists_the_same_file_as_misc_and_does_not_sell_it(
    dlc_modules: list[dict[str, str]], entry: ET.Element
) -> None:
    file = entry.attrib["modulefile"].lower()
    twins = [module for module in dlc_modules if module["modulefile"].lower() == file]
    assert [(twin["category"], twin.get("sold")) for twin in twins] == [("misc", "false")]


def test_identifiers_are_not_used_by_the_dlc(dlc_modules: list[dict[str, str]]) -> None:
    theirs = {module["identifier"].lower() for module in dlc_modules}
    assert theirs.isdisjoint(entry.attrib["identifier"] for entry in ENTRIES)


def test_research_and_materials_exist_in_the_game(game: Path) -> None:
    research = set(elements_with_identifier(game / DLC / "Content/Research"))
    items = set(elements_with_identifier(game / DLC / "Content/Items"))
    needed_research = {("Technology", entry[1].attrib["identifier"]) for entry in ENTRIES}
    needed_items = {("Item", entry[0].attrib["item"]) for entry in ENTRIES}
    assert needed_research <= research
    assert needed_items <= items


@pytest.mark.parametrize(("kind", "faction"), [("clown", "clowns"), ("husk", "huskcult")])
def test_dlc_grants_the_technology_at_40_reputation(game: Path, kind: str, faction: str) -> None:
    """Without its event a module could never be unlocked: the technology is not in the tree."""
    technology = RESEARCH[kind]
    events = ET.parse(game / DLC / "Content/Events/OutpostOwnerEvents.xml").getroot()
    granted = events.findall(
        f".//ScriptedEvent[@identifier='{technology}_unlock']"
        f"//CheckReputationAction[@identifier='{faction}'][@condition='gte 40']"
        "//CheckTechnologyAction[@TechnologyIdentifier='dwellerfacilities']"
        f"//UnlockTechnologyAction[@TechnologyIdentifier='{technology}']"
    )
    sets = ET.parse(game / DLC / "Content/Events/EventSets.xml").getroot()
    started = sets.findall(
        ".//EventSet[@locationtype='playeroutpost']"
        f"/ScriptedEvent[@identifier='{technology}_unlock']"
    )
    assert len(granted) == 1
    assert len(started) == 1
