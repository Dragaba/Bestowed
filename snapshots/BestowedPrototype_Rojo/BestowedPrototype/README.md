# Bestowed Roblox Prototype

This is a Rojo-ready Roblox project for the first combat prototype.

## What is included

- 10 inventory / hotbar slots.
- Slot 10 is the `0` key.
- Weapons and blessings use the exact same inventory.
- Slot entries can be either `Weapon` or `Blessing`.
- Fire, Water and Wind are mechanically identical elemental blessings.
- The only elemental difference in this prototype is the element name and VFX appearance.
- Server-authoritative damage / cooldown checks.
- Basic sword melee.
- Generic elemental projectile / ray attack.
- Generated hotbar UI.
- Keyboard + mouse input.

Default loadout:
1. Training Sword
2. Fire Burst
3. Water Burst
4. Wind Burst
5-10. Empty

## Quickest way to use it in Roblox Studio

1. Install Rojo:
   https://rojo.space/
2. Install the Rojo Roblox Studio plugin.
3. Open a terminal in this folder.
4. Run:
   rojo serve
5. In Roblox Studio, open the Rojo plugin and connect.
6. Press Play.

You can also copy the scripts manually into Roblox Studio if you do not want Rojo.

## Controls

- `1` to `9` = select slots 1-9
- `0` = select slot 10
- Left click = use selected slot
- Click hotbar buttons = select that slot

## Important folders once synced

ReplicatedStorage
- Shared
  - AbilityDefinitions
  - InventoryConfig
  - CombatConstants

ServerScriptService
- BestowedServer
  - Bootstrap
  - Services
    - InventoryService
    - CombatService

StarterPlayer
- StarterPlayerScripts
  - BestowedClient
    - ClientController

## Next systems to add

The clean next step is:
- proper weapon animations
- block / parry / dodge
- posture
- unlockable blessing moves
- race traits
- progression / DataStore
- better projectile VFX
- NPC enemies
