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
# The technology and the number of Construction Materials that each kind of module needs.
NEEDS = {
    "storage": ("outpostessentials", "1"),
    "clown": ("clowndecoration", "2"),
    "husk": ("huskdecoration", "2"),
}
PREFABS = ET.parse(MOD / "Map/VanillaModulePrefabs.xml").getroot()
ENTRIES = list(PREFABS)
TEXTS = ET.parse(MOD / "Texts/English.xml").getroot()

# The DLC's event that opens the clown or the husk modules, whole: README.md states each step.
UNLOCK = """
<ScriptedEvent identifier="{technology}_unlock">
  <CheckDataAction identifier="{technology}_unlocked" condition="eq false"><Success>
    <CheckReputationAction targettype="faction" identifier="{faction}" condition="gte 40"><Success>
      <WaitAction time="10" />
      <CheckTechnologyAction TechnologyIdentifier="dwellerfacilities"><Success>
        <UnlockTechnologyAction TechnologyIdentifier="{technology}" />
        <MessageBoxAction
          Text="EventText.outpostdecorationunlocked.{icon}" IconStyle="{icon}Icon" />
        <SetDataAction identifier="{technology}_unlocked" value="true" />
      </Success></CheckTechnologyAction>
    </Success></CheckReputationAction>
  </Success></CheckDataAction>
</ScriptedEvent>
"""

each_entry = pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry.get("identifier"))


def key_of(entry: ET.Element) -> str:
    """Return an entry's key in MODULES, such as storage01."""
    return entry.attrib["identifier"].removeprefix(f"{PREFIX}_")


def text_of(tag: str) -> str:
    """Return the English text stored under a tag."""
    return next(element.text or "" for element in TEXTS if element.tag == tag)


def described(entry: ET.Element) -> tuple[str, str]:
    """Return the contents and the doorways that a module's description states."""
    text = text_of(entry.attrib["description"])
    kind = key_of(entry)[:-2]
    match = re.fullmatch(
        rf"The base game's {kind} module, with (.+)\. Doorways?: ([a-z, ]+)\.", text
    )
    assert match, f"unexpected description: {text}"
    return match[1], match[2]


def lowered(element: ET.Element) -> dict[str, str]:
    """Return attributes by lowercase name, because the game's files mix the letter case."""
    return {name.lower(): value for name, value in element.attrib.items()}


def steps(event: str) -> str:
    """Return an event's XML in one layout and letter case, to compare only what it does."""
    return ET.canonicalize(event, strip_text=True).lower()


def test_mod_ships_only_its_own_three_files() -> None:
    """A copy of a game file must not slip into the published mod."""
    files = sorted(path.relative_to(MOD).as_posix() for path in MOD.rglob("*") if path.is_file())
    assert files == ["Map/VanillaModulePrefabs.xml", "Texts/English.xml", "filelist.xml"]


def test_filelist_loads_both_files_and_requires_the_dlc_below_it() -> None:
    """Without the DLC, or below it, the game cannot read the module list."""
    package = ET.parse(MOD / "filelist.xml").getroot()
    versions = {name: package.attrib.pop(name) for name in ("modversion", "gameversion")}
    assert all(re.fullmatch(r"\d+(\.\d+){2,3}", version) for version in versions.values())
    # Publishing adds a steamworkshopid. Pin it here then: a wrong one would update another mod.
    assert package.attrib == {"name": "Vanilla Outpost Modules", "corepackage": "false"}
    dependency = {
        "identifier": "homeandharbor",
        "names": "",
        "ids": "",
        "SteamAppIds": "3714450",
        "isoptional": "False",
        "order": "Above",
    }
    assert [(part.tag, part.attrib) for part in package] == [
        ("Dependency", dependency),
        ("PurchasableOutpostModules", {"file": "%ModDir%/Map/VanillaModulePrefabs.xml"}),
        ("Text", {"file": "%ModDir%/Texts/English.xml"}),
    ]


def test_every_module_has_one_entry_with_its_fixed_identifier() -> None:
    """A changed identifier would lose the modules that are under construction in a save."""
    assert PREFABS.tag == "PurchasableOutpostModules"
    assert [(entry.get("identifier"), entry.get("modulefile")) for entry in ENTRIES] == [
        (f"{PREFIX}_{key}", f"{OUTPOSTS}/{name}.sub") for key, name in MODULES.items()
    ]


@each_entry
def test_entry_has_the_agreed_shape(entry: ET.Element) -> None:
    """Every entry is a one-step Misc module with the lock and the materials of its kind."""
    key = key_of(entry)
    technology, materials = NEEDS[key[:-2]]
    assert entry.tag == "PurchasableOutpostModule"
    assert entry.attrib == {
        "identifier": f"{PREFIX}_{key}",
        "name": f"{PREFIX}.{key}.name",
        "description": f"{PREFIX}.{key}.description",
        "category": "misc",
        "TimeStepsToBuild": "1",
        "modulefile": f"{OUTPOSTS}/{MODULES[key]}.sub",
        "price": entry.get("price"),  # checked against the documented rule below
    }
    assert [(child.tag, child.attrib) for child in entry] == [
        ("ResourceCost", {"item": "constructionmaterials", "amount": materials}),
        ("RequiredResearch", {"identifier": technology}),
    ]


def test_prices_follow_the_documented_rule() -> None:
    """Every price is 300 plus the furniture, rounded to 50, and above what the parts sell for."""
    docs = (ROOT / "docs/how-it-works.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([a-z]+\d\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", docs, re.M)
    assert [(row[0], row[3]) for row in rows] == [
        (key_of(entry), entry.get("price")) for entry in ENTRIES
    ]
    for furniture, total, price, parts in ([int(cell) for cell in row[1:]] for row in rows):
        assert total == 300 + furniture
        assert price % 50 == 0
        assert abs(price - total) <= 25
        assert price > parts


def test_texts_are_english_and_exactly_the_ones_the_entries_use() -> None:
    """Each entry has a description and a name that follows from its identifier."""
    assert TEXTS.get("language") == "English"
    used = [entry.attrib[kind] for entry in ENTRIES for kind in ("name", "description")]
    assert [element.tag for element in TEXTS] == used
    assert all((element.text or "").strip() for element in TEXTS)
    names = [text_of(entry.attrib["name"]) for entry in ENTRIES]
    assert names == [f"{key[:-2].title()} Module {int(key[-2:])}" for key in MODULES]


def test_readme_table_matches_the_mod() -> None:
    """The table on the mod's page states what the mod itself states."""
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


def loaded_by_the_dlc(game: Path, kind: str) -> Iterator[ET.Element]:
    """Yield the root of every file of one content type that the DLC's file list loads."""
    for part in ET.parse(game / DLC / "filelist.xml").getroot().iter(kind):
        yield ET.parse(game / DLC / part.attrib["file"].removeprefix("%ModDir%/")).getroot()


@pytest.fixture(scope="session")
def dlc_modules(game: Path) -> list[dict[str, str]]:
    """Return the attributes of every module entry in the DLC's own list."""
    lists = loaded_by_the_dlc(game, "PurchasableOutpostModules")
    return [lowered(entry) for listed in lists for entry in listed]


def test_gameversion_is_the_installed_one(game: Path) -> None:
    """A game update fails here until the steps in docs/how-it-works.md are done."""
    ours = ET.parse(MOD / "filelist.xml").getroot()
    installed = ET.parse(game / "Content/ContentPackages/Vanilla.xml").getroot()
    assert ours.get("gameversion") == installed.get("gameversion")


@each_entry
def test_module_file_is_the_one_named_and_has_the_stated_doorways(
    game: Path, entry: ET.Element
) -> None:
    """The builder places a module by the doorways in its file, so the texts must state those."""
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
    """The game can take the DLC's entry for ours, which is harmless in the same category only."""
    file = entry.attrib["modulefile"].lower()
    twins = [module for module in dlc_modules if module["modulefile"].lower() == file]
    assert [(twin["category"], twin.get("sold")) for twin in twins] == [("misc", "false")]


def test_identifiers_are_not_used_by_the_dlc(dlc_modules: list[dict[str, str]]) -> None:
    """Two entries with one identifier would replace each other."""
    theirs = {module["identifier"].lower() for module in dlc_modules}
    assert theirs.isdisjoint(entry.attrib["identifier"] for entry in ENTRIES)


def test_technologies_and_materials_exist_and_storage_is_open_from_the_start(game: Path) -> None:
    """The storage modules need no research, and the clown and husk ones start locked."""
    technologies = {
        technology["identifier"]: technology.get("unlockedbydefault", "false")
        for root in loaded_by_the_dlc(game, "Technology")
        for technology in map(lowered, root.iter("Technology"))
    }
    items = {
        element.get("identifier")
        for root in loaded_by_the_dlc(game, "Item")
        for element in root.iter("Item")
    }
    assert "constructionmaterials" in items
    assert {technology: technologies[technology] for technology, _ in NEEDS.values()} == {
        "outpostessentials": "true",
        "clowndecoration": "false",
        "huskdecoration": "false",
    }
    assert "dwellerfacilities" in technologies  # the clown and husk unlocks need it too


@pytest.mark.parametrize(("kind", "faction"), [("clown", "clowns"), ("husk", "huskcult")])
def test_dlc_grants_the_technology_at_40_reputation(game: Path, kind: str, faction: str) -> None:
    """Without its event a module could never be unlocked: the technology is not in the tree."""
    technology = NEEDS[kind][0]
    name = f"ScriptedEvent[@identifier='{technology}_unlock']"
    roots = list(loaded_by_the_dlc(game, "RandomEvents"))
    events = [event for root in roots for event in root.iterfind(f".//{name}") if len(event)]
    expected = UNLOCK.format(technology=technology, faction=faction, icon=f"{kind}s")
    assert [steps(ET.tostring(event, "unicode")) for event in events] == [steps(expected)]
    grants = [
        lowered(action)["technologyidentifier"].lower()
        for root in roots
        for action in root.iter("UnlockTechnologyAction")
    ]
    assert grants.count(technology) == 1
    # This set starts all its events in every owned outpost: those stay below difficulty 80.
    outer = (
        "./EventSet[@minleveldifficulty='0'][@maxleveldifficulty='80'][@selectalways='true']"
        "[@allowatstart='true'][@chooserandom='false']"
    )
    started = [
        (inner.attrib, event.attrib)
        for root in roots
        for inner in root.iterfind(f"{outer}/EventSet")
        for event in inner.iterfind(name)
    ]
    owned = {
        "identifier": "outpostevents.dlc.playerownedoutpost.triggeralways",
        "locationtype": "playeroutpost",
    }
    assert started == [(owned, {"identifier": f"{technology}_unlock"})]
