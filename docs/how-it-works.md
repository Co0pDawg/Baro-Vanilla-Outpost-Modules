# How it works

For maintainers. Everything here was read from Home & Harbor 1.29.6.0 for game
version 1.15.41.0 (its XML and its plugin; method names are given so a later
version can be checked again), except where a real save is named as the source.

## Direct references

Each entry in `VanillaOutpostModules/Map/VanillaModulePrefabs.xml` points at a
file in the game folder: `modulefile="Content/Map/Outposts/StorageModule_01.sub"`,
without `%ModDir%`. The DLC sells its seven turret modules the same way. So the
mod ships no `.sub` file, and a game update that changes a module changes ours
too.

The builder reads only the file's `gappositions` to decide where a module fits
(`OutpostBuilder.TryPlaceModule`). It ignores the file's allowed location types
and its maximum count, so files made for NPC outposts can be placed.

## Why every entry says `misc`

The DLC already lists all 14 files, in category `misc` with `Sold="false"`:
entries that name and describe a module without selling it. It matches a placed
module to an entry by the module file's internal name, and the first match wins
(`OutpostBuilder.FindModulePrefab`). Our entry and the DLC's can therefore stand
in for each other, and they are interchangeable only while both have the same
category. Claiming an NPC outpost also copies the matched entry's category
(`PersistentOutpostData.SetPlayerOwned`).

For the same reason no entry has a `MaxCountPerCategory`: it would count the
nightclub, the bathhouse and every other `misc` module too.

## Identifiers never change once published

A module under construction is saved by its entry's identifier. A finished one
is saved by the file's internal name plus the category. (Both were read from a
copy of a real save.) Renaming a published identifier would lose every module
that is under construction with it: the game logs "Failed to place a pending
outpost module", builds nothing, and the next save drops the identifier. The same
happens when the mod is removed. `MODULES` in `tests/test_mod.py` pins each
identifier to its file.

## Unlocks

An entry can name one technology only (`OutpostBuilder.HasRequiredResearch`).

- Storage: `outpostessentials`, which is unlocked by default.
- Clown: `clowndecoration`. Husk: `huskdecoration`. The DLC made these two for
  the clown and husk furniture in its catalogues and uses them for no module of
  its own.

A category opens as soon as one sold entry in it is researched
(`OutpostBuilderUI.HasCategoryBeenResearched`). With this mod, Misc is open from
the start; the clown, husk, nightclub and bathhouse tiles in it stay locked and
name the technology they need.

`clowndecoration` and `huskdecoration` are not in the research tree. Only an
event grants them: `clowndecoration_unlock` and `huskdecoration_unlock` in the
DLC's `Content/Events/OutpostOwnerEvents.xml`. Each one runs when a level with an
owned outpost starts, until it has granted its technology:

1. It stops unless the reputation with `clowns` or `huskcult` is 40 or more.
2. Ten seconds later it stops unless `dwellerfacilities` is researched.
3. It grants the technology and shows a message about the decoration catalogue.

So reputation that is gained during a visit counts from the next level start.
The event set that holds both events covers level difficulty 0 to 80
(`dlcoutpostevents.allowhighintensity` in `Content/Events/EventSets.xml`). That
covers every owned outpost. An owned outpost takes on the highest difficulty
visited so far (`OutpostBuilder.CalculateArtificialLevelDifficulty`), and normal
areas stop at 79.9 (`Biome.AdjustedMaxDifficulty`). Only the end locations are
harder. There is no way back from them (`CampaignMode.GetAvailableTransition`),
and the ending resets the difficulties and the visited list
(`CampaignMode.EndCampaign`).

In the build menu, a locked module of ours looks like any other: a dark panel
hides its name and price, and a red button on it names the missing technology
(`OutpostBuilderUI.CreateModuleElement`). The button opens the Research tab, but
these two technologies are not in the tree there. The menu's search box compares
the text with the module file's display name, not with the entry's name
(`OutpostBuilderUI.FilterModuleList`).

A granted technology stays. The game only takes back technologies that have a
metadata requirement, or that build on one that has
(`ResearchManager.ResetMetadataDependentResearch`), and these two have neither.

## Prices

Price = 300 for the shell + the furniture at catalogue price, rounded to the
nearest 50.

- 300 is what the DLC charges for its basic modules 1 and 2.
- The catalogue price of a piece is its catalogue cost plus its resources at
  vanilla base prices. Pieces that no catalogue sells add nothing, with one
  exception: the medium windowed steel cabinet counts as the medium steel
  cabinet, 256.
- Junction boxes and lights are part of the shell, because the DLC's bare
  modules have them too.
- Display pieces count like any other, also the two weapon holders in
  `ClownDistrict_Module_02`, which are locked in the file and cannot be opened.

Nobody may make money by building a module and stripping it. In an owned
outpost a player can take off the circuit parts, pull the wires and sell all of
it, together with the loose items (a guitar in clown01 and a clown mask in the
trash can of clown06). The last column is what that brings at 33% of the base
price: the 30% store rate plus up to a tenth of that for reputation. Every price
is higher. Stores also vary their prices by up to 5%, and research stations pay a
quarter more for circuit parts. Both together can beat the price alone for
clown06 and husk01 to husk03. But every module also takes Construction Materials
with a base price of 1000 each, so stripping one is always a loss. Pieces the
file marks as non-interactable, such as every light component, cannot be taken.

Vending machines are the one piece that earns something: the DLC gives each one
in an owned outpost 0.1 wealth per world step (`_extension_vendingmachinewealth`
in `Content/Items/Extensions/ItemExtensions.xml`). clown02 has two machines, and
clown03, clown05 and clown06 have one each. No catalogue sells them, so the price
does not count them.

| key | furniture | 300 + furniture | price | parts sell for |
|---|---:|---:|---:|---:|
| storage01 | 596 | 896 | 900 | 512 |
| storage02 | 616 | 916 | 900 | 512 |
| storage03 | 656 | 956 | 950 | 512 |
| storage04 | 596 | 896 | 900 | 512 |
| clown01 | 910 | 1210 | 1200 | 915 |
| clown02 | 650 | 950 | 950 | 641 |
| clown03 | 546 | 846 | 850 | 373 |
| clown04 | 348 | 648 | 650 | 482 |
| clown05 | 520 | 820 | 800 | 380 |
| clown06 | 418 | 718 | 700 | 598 |
| husk01 | 406 | 706 | 700 | 555 |
| husk02 | 446 | 746 | 750 | 684 |
| husk03 | 562 | 862 | 850 | 680 |
| husk04 | 602 | 902 | 900 | 555 |

## What the game does with a built module

`OutpostBuilder.LoadOutpost` loads an owned outpost with its initial supplies
marked as already spawned, so the cabinets get none of the base game's loot. The
outpost's own stock is another matter. When a level with the outpost starts, the
DLC turns goods that its dwellers made into items and puts them in containers
that fit (`ItemResource.SetItemsToMatchResources`). The cabinets of these modules
are tagged `locker`, and the large one in each storage module also
`foodcontainer`, so they can be among them.

The player can detach circuit parts and sell items there. In the save with the
test build, the pieces that came with a module had no `detachable` tag, and the
catalogues only pick up pieces with that tag.

On each load of an owned outpost the base game also replaces staff-only card
requirements with "any ID card"
(`OutpostGenerator.SetDevicesPlayerTeamInteractable`). It does so for the card
types on the outpost's spawn points, for the general NPC card, and for the tags
of every ID card that lies in the outpost when it loads
(`Submarine.IDCardTagsOriginallyInSub`). Only the storage files have such locks.
Their inner door asks for the NPC card, so it always changes. Their secure
cabinet asks for the card of the outpost manager or of security, and changes when
the outpost has a spawn point for one of the two, or such a card lying in it. The
DLC's four admin modules and the base game's normal ones have a manager's spawn
point. The admin modules of abandoned outposts (`Admin_A1` to `Admin_A3`) have
none, but such an outpost also gets a crew module (`Crew_A1` to `Crew_A3`) with a
security spawn point. So the cabinet stays locked for other cards only in unusual
outposts. The save with the test build shows both changes, in an outpost with a
normal admin module.

The clown and husk files have spawn points for their usual residents. An owned
outpost spawns only the dwellers in its own list
(`OutpostDwellerManager.SpawnNPCs`), so those points are just places to stand.

Only cancelling a module that is still under construction refunds it
(`OutpostBuilder.TryRemovePendingModule`).

The one real bed is `opdeco_bunks1` in `ClownDistrict_Module_01`. The
`opdeco_bunks2` pieces, one of them in the same file, are structures without a
function. Many other pieces are marked non-interactable in the files and are only
scenery, such as the garden planters, the washing machine and the wheelchair.

## After a game or DLC update

1. Run the tests with `VOM_GAME` set to the updated game and fix what fails.
2. Set `gameversion` in `VanillaOutpostModules/filelist.xml` to the new version.
   A test compares it with the installed game.
3. If a module's file changed, check its row in the README table, its
   description and its price against the rule above. The tests compare the
   doorways, not the furniture.
