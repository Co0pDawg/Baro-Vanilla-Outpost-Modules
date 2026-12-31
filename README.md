# Vanilla Outpost Modules

A Barotrauma mod that makes 14 of the base game's own outpost modules
buildable in your Home & Harbor outpost: four storage modules, six clown
modules and four husk modules. They appear under **Misc** in the outpost build
menu.

The modules are the base game's own files, unchanged. This mod does not
contain them, only the entries that let you buy them. It is XML only: there is
no Lua and no code that runs in the game.

**Status:** the build menu has been checked in the game. Most of what this page
says about the finished modules was read from the game's files and code. See
[What has been tested](#what-has-been-tested).

**Needs the Home & Harbor DLC.** The outpost build menu is part of the DLC, so
the game refuses to load this mod without it.

**Load order:** put this mod **above** Home & Harbor in the mod list. The DLC
defines the kind of content this mod adds, and the game loads the list from
the bottom up.

## The modules

| Module | Base game file | Doorways | Price | Construction Materials | What is in it |
|---|---|---|---:|---:|---|
| Storage Module 1 | `StorageModule_01` | right and bottom | 900 | 1 | a crate shelf, a large steel cabinet and a secure steel cabinet, all empty |
| Storage Module 2 | `StorageModule_02` | right and bottom | 900 | 1 | a crate shelf, a large steel cabinet and a secure steel cabinet, all empty |
| Storage Module 3 | `StorageModule_03` | left and bottom | 950 | 1 | a crate shelf, a large steel cabinet and a secure steel cabinet, all empty, and three decorative garden planters |
| Storage Module 4 | `StorageModule_04` | left and bottom | 900 | 1 | a crate shelf, a large steel cabinet and a secure steel cabinet, all empty |
| Clown Module 1 | `ClownDistrict_Module_01` | left, top and bottom | 1200 | 2 | a bunk bed, a small table with two chairs, a jukebox, a guitar, mannequins and masks |
| Clown Module 2 | `ClownDistrict_Module_02` | left, right, top and bottom | 950 | 2 | two vending machines, a bench, a small table, a washing machine, a clothes rack, mannequins and masks |
| Clown Module 3 | `Clown_G1` | left and right | 850 | 2 | a vending machine, a small table with two chairs, light boxes, curtains and a mannequin |
| Clown Module 4 | `Clown_G2` | bottom | 650 | 2 | a microphone, instruments, curtains, a marquee and mannequins |
| Clown Module 5 | `Clown_G3` | left and right | 800 | 2 | a microphone, an instrument, a jukebox, a vending machine, two chairs and curtains |
| Clown Module 6 | `Clown_G4` | left and bottom | 700 | 2 | a microphone, an instrument, a vending machine, a chair, a curtain and mannequins |
| Husk Module 1 | `HuskDistrict_Module_01` | left, top and bottom | 700 | 2 | a containment tank, an empty medium windowed steel cabinet and posters |
| Husk Module 2 | `HuskDistrict_Module_02` | right, top and bottom | 750 | 2 | a containment tank, an empty medium windowed steel cabinet, a banner, an occult symbol and posters |
| Husk Module 3 | `Husk_G1` | left, top and bottom | 850 | 2 | a containment tank, an empty medium windowed steel cabinet, two chairs, an occult statue and posters |
| Husk Module 4 | `Husk_G2` | right, top and bottom | 900 | 2 | a containment tank, an empty medium windowed steel cabinet, a chair, a wheelchair, a cultist cloak and posters |

The price is what the DLC charges for one of its larger basic modules (300)
plus the catalogue price of the furniture, rounded to 50.

## Unlocking them

The storage modules need the Outpost Essentials technology, which is unlocked
from the start.

The clown and husk modules open with reputation. They use the two unlocks that
the DLC already has for the clown and husk furniture in the decoration
catalogue:

- **Clown modules:** 40 reputation with the Children of the Honkmother.
- **Husk modules:** 40 reputation with The Church of Husk.

You also need the Dweller Facilities technology. The game checks both when
your outpost loads. About ten seconds after the first load where you have
both, a message appears and the modules open. The message only talks about the
decoration catalogue. If you get the last of the two during a visit, leave and
come back, or save and load.

Until then a dark panel hides the name and the price of each of these modules in
the build menu. Its red text says "Research required" and "Clown decoration (40+
reputation)" or "Husk decoration (40+ reputation)". Clicking the text opens the
Research tab, but there is nothing to research for it. Once the modules are open
they stay open, even if your reputation drops.

You can build as many of each as you like, up to the game's own limit of 30
modules in one outpost.

## Good to know

- The cabinets and crate shelves are built empty. When you come back to your
  outpost, the game may put some of the outpost's own food and goods into them,
  as it does with other cabinets there.
- The secure cabinet in the storage modules asks for the ID card of an outpost's
  manager or security guard. An ordinary crew card does not count, not even a
  security officer's. But if your outpost has an admin module, any ID card
  usually opens the cabinet.
- The furniture is part of the module, so the catalogues cannot pick it up
  again.
- You can use the cabinets, the crate shelves, the chairs, the jukeboxes, the
  vending machines, the guitar, and one of the two bunk beds in Clown Module 1.
  Most of the rest is scenery, such as the planters, the washing machine, the
  masks in Clown Modules 1 and 2, the instruments on the stages, the wheelchair
  and the other bunks.
- The trash can in Clown Module 6 holds a clown mask that you can take and wear.
- The vending machines add a little to your outpost's wealth, as they do in
  every outpost you own.
- No clowns or cultists come with the modules. Only your own dwellers live in
  an outpost you own.
- The search box in the build menu looks at the base game's file names, not at
  the names in the table. Search for `storage`, `clown` or `husk`.
- Removing a finished module does not refund it, as with every Home & Harbor
  module. Cancelling one that is still under construction gives back its price
  and materials.
- It is made to be used with
  [Furnished Outpost Modules](https://steamcommunity.com/sharedfiles/filedetails/?id=3856861336)
  or without it. The two mods have no module in common.

## Removing the mod

**Modules still under construction are lost** when the mod is removed, and
what you paid for them is not refunded. Finish them, or cancel them in the
build menu, before you remove the mod. Finished modules should stay, because
the save names the base game's own file. This has not been tested in game yet.

## What has been tested

In the game, with this version: the modules are in the build menu with their
different prices and sizes, and reputation takes effect there.

Storage Module 3 and Clown Module 5 were built in a campaign with an earlier
test mod that had the same kind of entries. There is no record yet of the
other twelve modules being built. Joining these modules to ones from Furnished
Outpost Modules, multiplayer and removing the mod have not been tested in game.

## Development

```sh
pip install pytest ruff mypy
VOM_GAME="<Barotrauma install folder>" python -m pytest -q
ruff check tests && ruff format --check tests
mypy --strict tests
```

The tests that compare the mod with the installed game skip when `VOM_GAME` is
unset. When it is set to a folder that is not a Barotrauma install with Home &
Harbor, they fail.

How the mod works, and why it is built this way, is in
[docs/how-it-works.md](docs/how-it-works.md).

## Licence and game content

This mod's files are MIT licensed (see `LICENSE`). The modules themselves
belong to the base game, are not covered by that licence and are not included.

<sub>🤖 Generated with [Claude Code](https://claude.com/claude-code), built with [Orc-istration](https://github.com/Co0pDawg/Orc-istration) 🧌 in [Orca ADE](https://github.com/stablyai/orca) 🐋</sub>
