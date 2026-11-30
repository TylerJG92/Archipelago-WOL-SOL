from ast import And
from typing import Dict, TYPE_CHECKING
from worlds.generic.Rules import set_rule, forbid_item, add_rule
from BaseClasses import CollectionState
from .regions import map_region_ref_table
if TYPE_CHECKING:
    from . import WOLWorld

def can_leatherwork(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if world.options.wander_sanity:
        can_get_knife = state.has("Varmint Skinnin' Knife", player)
    else:
        can_get_knife = state.can_reach_region("Map Region C", player)

    return (
            can_get_knife and
            state.has("Burned Leatherworking Manual", player) and
            (
             state.has("A Portable Leatherwork Bench", player) or
             state.can_reach_region("Hellstrom Ranch", player)
            )         
           )

def can_cook(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    return (
            state.has("Beans Illustrated", player) and
            (
             state.has("A Portable Arcane Oven", player) or
             state.can_reach_region("The Great Garbanzo's Hideout", player)
            )
           )

def can_save_murray(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    return (state.can_reach_region("Lost Dutch Oven Mine", player) and
            has_stench_resistance(state, world, True) and
            state.has("El Vibrato Headband", player))

#For bonus items (from having another shop to the right), need to require all shops to know that any given shop isn't the rightmost,
#or is the last one so its bonus item check is considered "missed" and sent to the lost & found
def can_build_all_dirtwater_shops(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    return ( #Hot Doug's has no hard requirements, can reach it early without any specific items
            state.can_reach_region("Tony's Boots", player) and
            state.can_reach_region("Murray's Curiosity & Bean", player) and
            state.can_reach_region("Grady's Fine Leather Goods", player) and
            state.can_reach_region("Alexandria's Bookstore", player) and
            state.can_reach_location("Ol' Schmaltz Brewery - Deceased Yeast Beast", player) #For Liquid Bread Brewing Co.
           )

#Resistance buffs that apply to all types and aren't covered by an item category
#Clownwort pollen, Mirrorbeans, and Uncanny Presence
#Have to know if we're checking this resistance to see if Murray can be saved, otherwise there's a loop
def has_common_resistance(state: CollectionState, world: "WOLWorld", checking_for_murray: bool = False) -> bool:
    player = world.player

    has_vanilla_clownwort = state.has("Desert Eatin' And Drinkin'", player) and (
        state.can_reach_region("Map Region C", player) or
        state.can_reach_region("Circus", player) or
        state.can_reach_region("Lazy-A Dude Ranch", player) or
        state.can_reach_region("Olive Garden's Homestead", player)
    )

    if world.options.wander_sanity:
        can_get_kitchen_pants = state.has("Kitchen Pants", player)
    else:
        can_get_kitchen_pants = state.can_reach_region("Map Region D", player)

    if world.options.dlc_enabled:
        can_get_clownwort = has_vanilla_clownwort or (state.has("Desert Eatin' And Drinkin'", player) and state.can_reach_region("Gun Manor Hedge Maze", player))
    else:
        can_get_clownwort = has_vanilla_clownwort

    return (can_get_clownwort or
            can_get_kitchen_pants or
            can_cook(state, world) and not checking_for_murray and can_save_murray(state, world) or #Can cook Mirrorbeans at level 3
            state.has("Advanced Beancraft", player, 8)
            #Could get Uncanny Presence with fewer of these, 5 guarantees you have the option -
            #but you could still choose something else, so need all 8 to guarantee that you have the perk
           )

#Have to know if we're checking this resistance to see if Murray can be saved, otherwise there's a loop
def has_stench_resistance(state: CollectionState, world: "WOLWorld", checking_for_murray: bool = False) -> bool:
    player = world.player

    return state.has_group("Stench Resistance", player) or has_common_resistance(state, world, checking_for_murray)

def has_hot_resistance(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if world.options.wander_sanity:
        can_get_knife = state.has("Varmint Skinnin' Knife", player)
    else:
        can_get_knife = state.can_reach_region("Map Region C", player)

    return (
            state.has_group("Hot Resistance", player) or
            state.can_reach_region("Roy Bean's House", player) or
            (
             state.can_reach_region("Soupstock Lode", player) and
             (state.has("Monkey Wrench", player) or state.has("Percussive Maintenance", player))
            ) or
            has_common_resistance(state, world) or
            (can_get_knife and state.can_reach_region("Map Region F", player))
            #Can also get it from Beer-Battered Hot Dogs but those are easily missable and would be a pain for logic
           )

def has_cold_resistance(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    return (
            state.has_group("Cold Resistance", player) or
            state.can_reach_region("Roy Bean's House", player) or
            has_common_resistance(state, world)
            #Can also get it from Beer-Battered Hot Dogs but those are easily missable and would be a pain for logic
           )

def has_elv_key_source(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    return (
            (state.has("Progressive El Vibrato Device", player, 1) and
            state.can_reach_region("Map Region B", player)) or
            (state.has("Progressive El Vibrato Device", player, 2) and
             (state.can_reach_region("Map Region D", player) or
              state.can_reach_region("Map Region E", player)))
    )

def has_elv_battery_source(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    return (
            (
             state.has("Progressive El Vibrato Device", player, 3) and # The 3rd item is now the "device" that give batteries when given to the perfessor, first is unlocking the perfessors house and the second is the transponder.
             state.can_reach_region("Map Region B", player)
            ) or
            ( #Can farm them in the Curious Abandoned Well or from Region D encounters
             state.has("Progressive El Vibrato Device", player, 2) and
             (state.can_reach_region("Map Region D", player) or 
              state.can_reach_region("Map Region F", player) or
              state.can_reach_region("Map Region G", player) or
              state.can_reach_region("Map Region H", player)) 
            )
           )

def can_get_breadwood_lumber(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if not world.options.breadwood_bridge_enabled: return False
    if not state.can_reach_region("Breadwood", player): return False

    need = 5

    if world.options.bridge_quest_enabled:
        if world.options.all_breadwood_quests:
            need = 7

        ghostwoodQuest = (state.has("NE North Central Logging Permit", player) and 
                          state.can_reach_location("Ghostwood Town Hall - Permit Finally Processed", player))
        mail = (state.has("Breadwood's Missing Mail", player) and
                state.can_reach_location("Chuck's House Cellar - Mail Bag", player))
        yeast = (state.has("Half A Ton Of Yeast", player) and
                 state.can_reach_location("Ol' Schmaltz Brewery - Deceased Yeast Beast", player))
        bread = (state.has("Forty Loaves Of Bread", player) and
                 state.can_reach_location("Baker Boys' Hideout - Bread Recovered", player))
        book = (state.has("Overdue Breadwood Book", player) and
                state.can_reach_location("Alexandria Ranch - Smoldering Book Pile", player))
    else:
        ghostwoodQuest = state.has("NE North Central Logging Permit", player)
        mail = state.has("Breadwood's Missing Mail", player)
        yeast = state.has("Half A Ton Of Yeast", player)
        bread = state.has("Forty Loaves Of Bread", player)
        book = state.has("Overdue Breadwood Book", player)

    count = 0 
    count += (
              ghostwoodQuest +
              mail +
              yeast +
              bread +
              book +
              (state.has("Breadwood Bread Bowl x5", player) and
               state.can_reach_region("Soupstock Lode", player) and
               (state.has("Monkey Wrench", player) or state.has("Percussive Maintenance", player)) #and
               #has_hot_resistance(state, world)) #This IS a requirement but basically short circuits because you can farm it in soupstock lode
              ) +
              state.can_reach_region("Fort Memoriam", player) #while it was free to get the caretaker, adding this now for count of region lock
             )

    return count >= need

def book_counter_for_bridge(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if world.options.horse_selection.value == 2: return True #player can get all the locations for necro books with this horse from region A.

    count = 0

    count += (
        state.can_reach_location("Fort Alldead - Knapsack (Item 2)", player) +
        state.can_reach_location("Chuck's House Cellar - Bookcase (Item 3)", player) +
        state.can_reach_location("Reboot Hill (Plot 3) - Cultists' Pedestal", player) +
        state.can_reach_location("Fort Memoriam Barracks - Bookshelf", player) +
        state.can_reach_location("Buffalo Pile (Sleeping Quarters) - Pedestal", player) +
        state.can_reach_location("Military Cemetery - Plot 666", player)
    )
    return count >= 4

def can_get_bone_bridge(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if not world.options.necro_bridge_enabled: return False

    if world.options.necro_bridge_enabled:
        if world.options.bridge_quest_enabled:
            need_vanilla = book_counter_for_bridge(state, world)
        else:
            need_vanilla = True #true means false in this case, if the player dosent need vanilla this needs to be set to true

    return (state.has("Progressive Nex-Mex Skillbook", player, 4) and 
            state.can_reach_region("Buffalo Pile", player) and
            need_vanilla)

def can_get_el_vib_bridge(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if not world.options.el_vib_bridge_enabled: return False

    if world.options.el_vib_bridge_enabled:
        if world.options.bridge_quest_enabled:
            return (state.can_reach_location("El Vibrato Construction Facility (Curious Copse) - HOSOM NOAN NOFU", player) and
                    state.has("El Vibrato Model Bridge", player))
        else:
            return state.has("El Vibrato Model Bridge", player)

def can_build_bridge(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if not state.can_reach_region("Railroad Camp (West)", player): return False
    if world.options.region_lock.value != world.options.region_lock.option_none:
        if not state.can_reach_region("Railroad Camp (East)", player): return False

    return (can_get_el_vib_bridge(state, world) or
            can_get_bone_bridge(state, world) or 
            can_get_breadwood_lumber(state, world))

def can_get_murder_pepper(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player

    if world.options.wander_sanity:
        can_get = state.has("Southeast-Western Murder Pepper", player)
    else:
        can_get = state.can_reach_region("Dirtwater", player) and state.has("Shaker Of Saltpeter", player)

    return can_get

def haystack_sanity_count(state: CollectionState, world: "WOLWorld") -> int:
    player = world.player

    count = 4 # the number of haystacks available from Region A only for Region Lock players.

    count += (
        state.can_reach_region("Butterfield Ranch", player) +
        state.can_reach_region("Lazy-A Dude Ranch", player) +

        (state.can_reach_region("Butterfield Ranch", player) and
         state.has("Locks And How To Pick Them", player)) +
        
        state.can_reach_region("Hellstrom Ranch", player) * 2 +

        (state.can_reach_region("Kellogg Ranch", player) and
         (state.has("Locks And How To Pick Them", player) or
          state.has("Kellogg Ranch Keyring", player))) * 4 +
        
        state.can_reach_region("Alamo Rent-A-Mule", player) * 3
    )
    return count

def can_goal(state: CollectionState, world: "WOLWorld") -> bool:
    player = world.player
    options = world.options
    vanilla = options.norton_quest_enabled

    if options.region_lock.value != options.region_lock.option_chaotic:
        if not state.can_reach_region("Frisco", player):
            return False
        chaos = True #needs to be true so the bool dosent freak out with the goal condition.
    else:
        if (not state.can_reach_region("Frisco", player) and
            not state.can_reach_region("Railroad Camp (West)", player) and
            not state.can_reach_region("Railroad Camp (East)", player)):
            return False
        chaos = ( #basically if chaos is active we are still gating the goal behind the main quests completion so the player still will need to get the items and their gates to get the train to frisco to start nortons last quest for goal.
            (state.has("A Year's Supply Of Dynamite", player) and
             state.has("Comfortable Saddle", player)) and
            (state.has("Horse's Anti-Neigh-Cromancy Amulet", player) and
             can_build_bridge(state, world)) and
            state.has("Horse's H.O.R.S.E Badge (Horses Organization of Real Safety Enthusiests)", player) #the check for nortons item comes later in this helper.
        )

    if options.honey_jellybean_enabled:
        if vanilla:
            jellybean = (state.has("Honey Jelly Bean", player) and
                         state.can_reach_location("Roy Bean's House - Honey Bean", player))
        else:
            jellybean = state.has("Honey Jelly Bean", player)
    else: jellybean = False

    if options.turnip_crown_enabled:
        if vanilla:
            turnip = (state.has("Turnip Crown", player) and
                      state.can_reach_location("The Silver Plater - Plated the Turnip", player))
        else:
            turnip = state.has("Turnip Crown", player)
    else: turnip = False

    if options.gold_crown_enabled:
        if vanilla:
            gold = (state.has("Gold Tooth Crown", player) and
                    state.can_reach_location("Fort of Darkness (Second Tent) - Bone Trader (23 Gold Teeth)", player))
        else:
            gold = state.has("Gold Tooth Crown", player)
    else: gold = False

    if options.necro_crown_enabled:
        if vanilla:
            necro = (state.has("The Necromancer's Crown", player) and
                     state.can_reach_location("Necromancer's Tower - Necromancer Defeated", player))
        else:
            necro = state.has("The Necromancer's Crown", player)
    else: necro = False

    if options.el_crown_enabled:
        if vanilla:
            el = (state.has("El Vibrato Crown", player) and
                  state.can_reach_location("El Vibrato Control Center (Deepest Delve Mine) - El Vibrato Quest Completion", player))
        else:
            el = state.has("El Vibrato Crown", player)
    else: el = False

    return (
        (jellybean or
        turnip or
        gold or
        necro or
        el) and
        chaos
    )

def set_region_lock_rules(world: "WOLWorld") -> None:
    player = world.player
    region_lock = world.options.region_lock
    regions = map_region_ref_table

    if region_lock.value == region_lock.option_progressive:
        for region, region_locations in regions.items():
            if region == "Region A":
                continue #Region A is unlocked by default for the Region Lock, Anything in my ref table in Region A will need to keep its current access rules
            for region_name in region_locations:
                for entrance in world.get_region(region_name).entrances:
                    match region:
                        case "Region B":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 1))
                        case "Region C":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 2))
                        case "Region D":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 4)) #Intentional, Region E unlocks before D can be accessed.
                        case "Region E":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 3))
                        case "Region F":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 5))
                        case "Region G":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 6))
                        case "Region H":
                            add_rule(entrance, lambda state: state.has("Progressive Region Unlock", player, 7))

    if region_lock.value == region_lock.option_chaotic:
        for region, region_locations in regions.items():
            if region == "Region A":
                continue
            for region_name in region_locations:
                for entrance in world.get_region(region_name).entrances:
                    match region:
                        case "Region B":
                            add_rule(entrance, lambda state: state.has("Comfortable Saddle", player))
                        case "Region C":
                            add_rule(entrance, lambda state: state.has("Horse's Nose Plugs", player))
                        case "Region D":
                            add_rule(entrance, lambda state: state.has("Rubber Horse Shoes", player))
                        case "Region E":
                            add_rule(entrance, lambda state: state.has("Horse's Anti-Neigh-Cromancy Amulet", player))
                        case "Region F":
                            add_rule(entrance, lambda state: state.has("Horse's Cool Shades", player))
                        case "Region G":
                            add_rule(entrance, lambda state: state.has("Horse's H.O.R.S.E Badge (Horses Organization of Real Safety Enthusiests)", player))
                        case "Region H":
                            add_rule(entrance, lambda state: state.has("Horse's Hoarse Throat Spray", player))

def set_region_rules(world: "WOLWorld") -> None:
    player = world.player
    options = world.options

    world.get_entrance("Dirtwater -> Tony's Boots").access_rule = \
        lambda state: (state.can_reach_region("Fort of Darkness", player) and
                       state.has("A Bunch Of Really Small Guns", player))
    #world.multiworld.register_indirect_condition(world.get_region("Fort of Darkness"), world.get_entrance("Dirtwater -> Tony's Boots"))
    world.get_entrance("Dirtwater -> Murray's Curiosity & Bean").access_rule = \
        lambda state: can_save_murray(state, world)
    #world.multiworld.register_indirect_condition(world.get_region("Lost Dutch Oven Mine"), world.get_entrance("Dirtwater -> Murray's Curiosity & Bean"))
    #world.multiworld.register_indirect_condition(world.get_region("Map Region C"), world.get_entrance("Dirtwater -> Murray's Curiosity & Bean"))
    #world.multiworld.register_indirect_condition(world.get_region("Circus"), world.get_entrance("Dirtwater -> Murray's Curiosity & Bean"))
    #world.multiworld.register_indirect_condition(world.get_region("Lazy-A Dude Ranch"), world.get_entrance("Dirtwater -> Murray's Curiosity & Bean"))
    #world.multiworld.register_indirect_condition(world.get_region("Olive Garden's Homestead"), world.get_entrance("Dirtwater -> Murray's Curiosity & Bean"))
    #if world.options.dlc_enabled:
        #world.multiworld.register_indirect_condition(world.get_region("Gun Manor Hedge Maze"), "Dirtwater -> Murray's Curiosity & Bean")
    world.get_entrance("Dirtwater -> Grady's Fine Leather Goods").access_rule = \
        lambda state: (state.can_reach_region("Danny's Tannery", player) and
                       state.has("Tannery Back Door Key", player) and
                       state.has("Tannery St. Rage Key", player))
    #world.multiworld.register_indirect_condition(world.get_region("Danny's Tannery"), world.get_entrance("Dirtwater -> Grady's Fine Leather Goods"))
    world.get_entrance("Dirtwater -> Alexandria's Bookstore").access_rule = \
        lambda state: (state.can_reach_region("Alexandria Ranch", player) and
                       state.has("Key-Shaped El Vibrato Device", player))
    #world.multiworld.register_indirect_condition(world.get_region("Alexandria Ranch"), world.get_entrance("Dirtwater -> Alexandria's Bookstore"))

    world.get_entrance("Dirtwater -> The Perfessor's House").access_rule = \
        lambda state: state.has("Progressive El Vibrato Device", player, 1)

    world.get_entrance("Circus -> Circus (Inside)").access_rule = \
        lambda state: state.has("Circus Ticket", player)
    
    world.get_entrance("Railroad Camp (East) -> Railroad Camp (West)").access_rule = \
        lambda state: state.has("A Year's Supply Of Dynamite", player)

    world.get_entrance("Alexandria Ranch -> Alexandria Ranch Vault").access_rule = \
        lambda state: (state.can_reach_region("Fort Treason", player) and
                       state.has("Fort Treason Ballistics Chart", player) and
                       state.has("Artillery Targeting Flare", player) and
                       state.has("Demi-Culverin Cannonball", player))

    world.get_entrance("Jumbleneck Mine -> Jumbleneck Mine (Inside)").access_rule = \
        lambda state: (state.has("Jumbleneck Mine Elevator Key", player) or
                       state.has("Locks And How To Pick Them", player))

    world.get_entrance("Map Region D -> Curious Copse").access_rule = \
        lambda state: state.has("Progressive El Vibrato Device", player, 2)
    world.get_entrance("Map Region D -> Curious Abandoned Well").access_rule = \
        lambda state: state.has("Progressive El Vibrato Device", player, 2)

    world.get_entrance("Curious Abandoned Well -> Curious Abandoned Well Facility").access_rule = \
        lambda state: (state.has("A Length Of Rope", player) and
                       state.can_reach_location("El Vibrato Ruin (Lost Dutch Oven Mine) [Stench Resistance] - Cylinder", player) and
                       state.has("Progressive El Vibrato Cylinder", player, 1))

    world.get_entrance("Postal Way Station -> Chuck's House").access_rule = \
        lambda state: state.has("Postal Code Sheet", player)
    world.get_entrance("Chuck's House -> Chuck's House Cellar").access_rule = \
        lambda state: state.has("Chuck's Key", player)

    world.get_entrance("Roy Bean's House -> Ol' Granddad").access_rule = \
        lambda state: state.has("Progressive Jellybean", player, 1)

    world.get_entrance("Roy Bean's House -> Shroomcave").access_rule = \
        lambda state: state.has("Progressive Jellybean", player, 2)

    world.get_entrance("Madness Maw Mine -> El Vibrato Outpost (MMM)").access_rule = \
        lambda state: (state.has("Progressive El Vibrato Device", player, 2) and
                       state.has("Pickaxe", player))

    world.get_entrance("Railroad Camp (West) -> Necromancer's Tower").access_rule = \
        lambda state: (state.has_group("Necromancer Clues", player, 5) and
                       state.can_reach_region("The Perfessor's House", player) and
                       state.has("Mycology, Yourcology", player))
    
    world.get_entrance("Railroad Camp (West) -> Frisco").access_rule = \
        lambda state: can_build_bridge(state, world)
    #this just didnt work, setting explicit_indirect_conditions to false fixed the issue...
    # if world.options.necro_bridge_enabled:
        #world.multiworld.register_indirect_condition(world.get_region("Fort Alldead"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Chuck's House Cellar"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Reboot Hill"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Buffalo Pile"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Military Cemetery"), world.get_entrance("Railroad Camp (West) -> Frisco"))
    #if world.options.el_vib_bridge_enabled:
        #world.multiworld.register_indirect_condition(world.get_region("Curious Copse"), world.get_entrance("Railroad Camp (West) -> Frisco"))
    #if world.options.breadwood_bridge_enabled:
        #world.multiworld.register_indirect_condition(world.get_region("Breadwood"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Ghostwood"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Ol' Schmaltz Brewery"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Baker Boys' Hideout"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Alexandria Ranch"), world.get_entrance("Railroad Camp (West) -> Frisco"))
        #world.multiworld.register_indirect_condition(world.get_region("Soupstock Lode"), world.get_entrance("Railroad Camp (West) -> Frisco"))
    #if world.options.necro_bridge_enabled or world.options.breadwood_bridge_enabled:
        #world.multiworld.register_indirect_condition(world.get_region("Fort Memoriam"), world.get_entrance("Railroad Camp (West) -> Frisco"))

    world.get_entrance("Frisco -> Wasco's Comedy Shack").access_rule = \
        lambda state: state.has("Comedy Flier", player)        

    world.get_entrance("Abandoned Mine -> Abandoned Mine (Inside)").access_rule = \
        lambda state:  (state.has("Monkey Wrench", player) or
                       state.has("Percussive Maintenance", player))

    world.get_entrance("Dr. Morton's House -> Old Cave").access_rule = \
        lambda state: state.has("Interesting Rock", player)

    world.get_entrance("Map Region H -> Curious False Mountain").access_rule = \
        lambda state: state.has("Progressive El Vibrato Device", player, 2)
    world.get_entrance("Map Region H -> Curious Flat Plain").access_rule = \
        lambda state: state.has("Progressive El Vibrato Device", player, 2)

    world.get_entrance("Deepest Delve Mine -> Deepest Delve Mine (Elevator Fixed)").access_rule = \
        lambda state: (state.has("Gas Cap", player) or
                       state.has("Percussive Maintenance", player))

    world.get_entrance("Miscellaneous -> Leatherworkery Crafting").access_rule = \
        lambda state: can_leatherwork(state, world)
    #world.multiworld.register_indirect_condition(world.get_region("Hellstrom Ranch"), world.get_entrance("Miscellaneous -> Leatherworkery Crafting"))
    #Can get some of the smoldering/infernal leather earlier (Alexandria Ranch/Grizzled Skinner), but to get ALL of them you need access to these regions' encounters
    world.get_entrance("Leatherworkery Crafting -> Leatherworkery Crafting (Level 2)").access_rule = \
        lambda state: state.can_reach_region("Map Region E", player)
    #world.multiworld.register_indirect_condition(world.get_region("Map Region E"), world.get_entrance("Leatherworkery Crafting -> Leatherworkery Crafting (Level 2)"))
    world.get_entrance("Leatherworkery Crafting -> Leatherworkery Crafting (Level 3)").access_rule = \
        lambda state: state.can_reach_region("Map Region G", player)
    #world.multiworld.register_indirect_condition(world.get_region("Map Region G"), world.get_entrance("Leatherworkery Crafting -> Leatherworkery Crafting (Level 3)"))

    world.get_entrance("Miscellaneous -> Master Cookery Crafting").access_rule = \
        lambda state: can_cook(state, world)
    #world.multiworld.register_indirect_condition(world.get_region("The Great Garbanzo's Hideout"), world.get_entrance("Miscellaneous -> Master Cookery Crafting"))

    
    world.get_entrance("Soupstock Lode -> Soupstock Lode (Elevator Fixed)").access_rule = \
        lambda state: (state.has("Percussive Maintenance", player) or
                        state.has("Monkey Wrench", player))
    world.get_entrance("Soupstock Lode (Elevator Fixed) -> El Vibrato Chamber (SL)").access_rule = \
        lambda state: (state.has("Pickaxe", player) and 
                       state.has("Progressive El Vibrato Device", player, 2))

    world.get_entrance("Frisco -> End Credits").access_rule = \
        lambda state: can_goal(state, world)

    if options.dlc_enabled:
        if options.randomize_ghost_coach:
            world.get_entrance("Dirtwater -> Gun Manor").access_rule = \
                lambda state: state.has("Ghost Coach To Gun Manor", player)
        world.get_entrance("Gun Manor -> Gun Manor Carriage House").access_rule = \
            lambda state: (state.has("Gun Manor Carriage House Key", player) or
                           state.has("Locks And How To Pick Them", player))
        #By default can also use a can of kerosene + a match (both widely available), or the starting Beanslinger skill Lava Fava,
        #in place of the small blowtorch. But I'm not sure how to handle those things yet, and the blowtorch has no other purpose,
        #so for now I'll call it a hard requirement.
        world.get_entrance("Gun Manor First Floor -> Gun Manor Second Floor").access_rule = \
            lambda state: has_cold_resistance(state, world) and state.has("Small Blowtorch", player)
        world.get_entrance("Gun Manor Second Floor -> Gun Manor Third Floor").access_rule = \
            lambda state: state.has("Elevator Button", player)
        world.get_entrance("Gun Manor Billiards Room -> Gun Manor Belfry").access_rule = \
            lambda state: state.has("Attic-Opening Stick", player)

def set_location_rules(world: "WOLWorld") -> None:
    player = world.player
    options = world.options

    set_rule(world.get_location("Dirtwater Saloon - Bartender's Mini Piano"),
             lambda state: state.can_reach_region("Shaggy Dog Cave", player))
    set_rule(world.get_location("Dirtwater Saloon - Chef's Mail Key"),
             lambda state: (state.has("Shaker Of Saltpeter", player) and
                            can_get_murder_pepper(state, world)))
    set_rule(world.get_location("Dirtwater Saloon - Chef's Quest Complete"),
             lambda state: (state.has("Shaker Of Saltpeter", player) and
                            can_get_murder_pepper(state, world) and
                            state.has("Saute Knife", player) and
                            state.has("Dave's Secret Sauce Recipe", player)))
    set_rule(world.get_location("Dirtwater Band - Watch The Aristocrats Play (Ring The Bell)"),
             lambda state: state.can_reach_location("Dirtwater Band - Recruit Wasco", player) and
                           state.can_reach_location("Dirtwater Band - Recruit Jaw Harp Player", player) and
                           state.can_reach_location("Dirtwater Band - Recruit Washboard Player", player) and
                           state.can_reach_location("Dirtwater Band - Recruit Guitar Man", player) and
                           state.can_reach_location("Dirtwater Band - Recruit Booper", player))
    set_rule(world.get_location("Dirtwater Post Office - Postal Codes"),
             lambda state: state.can_reach_region("Postal Way Station", player))
    set_rule(world.get_location("Dirtwater Post Office - P.O. Box 114"),
             lambda state: state.has("Key To P.O. Box 114", player))
    set_rule(world.get_location("Dirtwater Post Office - P.O. Box 441"),
             lambda state: state.has("Key To P.O. Box 441", player))

    set_rule(world.get_location("Dirtwater (Tony's Boots) - Bonus Item"),
             lambda state: can_build_all_dirtwater_shops(state, world))
    set_rule(world.get_location("Dirtwater (Murray's Curiosity & Bean) - Bonus Item"),
             lambda state: can_build_all_dirtwater_shops(state, world))
    set_rule(world.get_location("Dirtwater (Grady's Fine Leather Goods) - Bonus Item"),
             lambda state: can_build_all_dirtwater_shops(state, world))
    set_rule(world.get_location("Dirtwater (Alexandria's Bookstore) - Bonus Item"),
             lambda state: can_build_all_dirtwater_shops(state, world))

    set_rule(world.get_location("Shaggy Dog Cave - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))

    set_rule(world.get_location("Silversmith's House - Safe"),
             lambda state: state.has("Get Crackin': A Guide To Modern Safes", player))
    
    #While the player can get these items with a lot of grinding I felt that it would be better if they were gated by better grind methods or reciving half needed from the apworld
    set_rule(world.get_location("The Silver Plater - Plated the Turnip"), 
             lambda state: state.has("5000 Meat", player) or              
                           state.can_reach_location("Circus - Survived the Main Act", player) or
                           state.can_reach_region("Buffalo Pile", player) or
                           state.can_reach_region("Hellstrom Ranch", player) or
                           state.has("How To \"Cheat\" At \"Poker\"", player))
    set_rule(world.get_location("Dynamite Dan's - Item 1"),
             lambda state: state.has("5000 Meat", player) or              
                           state.can_reach_location("Circus - Survived the Main Act", player) or
                           state.can_reach_region("Buffalo Pile", player) or
                           state.can_reach_region("Hellstrom Ranch", player) or
                           state.has("How To \"Cheat\" At \"Poker\"", player))

    set_rule(world.get_location("Danny's Tannery (St. Rage Shed) - Grady's Cowsbane Seeds"),
             lambda state: (state.has("Tannery Back Door Key", player) and
                            state.has("Tannery St. Rage Key", player)))
    set_rule(world.get_location("Stearns Ranch House - Lockbox"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Stearns Ranch Cellar - Safe"),
             lambda state: state.has("Get Crackin': A Guide To Modern Safes", player))
    set_rule(world.get_location("Snakepit Mine - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("The Daveyard - First Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("The Daveyard - Dave J's Grave (Chef Quest)"),
             lambda state: state.has("Shaker Of Saltpeter", player) and
                           can_get_murder_pepper(state, world) and
                           state.has("Saute Knife", player) and
                           state.has("Shovel", player))
    set_rule(world.get_location("The Daveyard Mausoleum - The Skeleton of Dave B. Defeated"),
             lambda state: (state.has("Gore-Splattered Scroll", player) and
                            state.has("Human Ashes x2", player) and
                            state.has("Glass Sphere", player) and
                            (state.has("Stardust", player) or
                             state.has("Pickaxe", player))))# for mining stardust
    set_rule(world.get_location("Fort Cowardice Back Office - General Gob's Hat"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Cowardice Back Office - General Gob's Pistol"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Cowardice Back Office - Pie Safe"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Cowardice First Tent - Back-Right Footlocker"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Cowardice Math Tent - Safe"),
             lambda state: state.has("Get Crackin': A Guide To Modern Safes", player))
    set_rule(world.get_location("Gustavson Gulch - Deli Hut"),
             lambda state: state.has("Locks And How To Pick Them", player))
    
    if options.randomize_goblintongue:
        set_rule(world.get_location("Gustavson Gulch Storage Hut - Secret Item"),
                lambda state: state.has("English-Goblintongue Dictionary", player))
    
    set_rule(world.get_location("Gustavson Gulch - Cafe Hut"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Gustavson Gulch Treasure Cave - Bottom Chest (Item 1)"),
             lambda state: (state.has("Locks And How To Pick Them", player) and
                            (state.has("Gustavson Gulch Treasure Cave Key", player) or
                             state.has("Gustavson Gulch Treasure Cave Key (Spare)", player))))
    set_rule(world.get_location("Gustavson Gulch Treasure Cave - Bottom Chest (Item 2)"),
             lambda state: (state.has("Locks And How To Pick Them", player) and
                            (state.has("Gustavson Gulch Treasure Cave Key", player) or
                             state.has("Gustavson Gulch Treasure Cave Key (Spare)", player))))
    set_rule(world.get_location("Gustavson Gulch Treasure Cave - Middle Chest"),
             lambda state: (state.has("Gustavson Gulch Treasure Cave Key", player) or
                            state.has("Gustavson Gulch Treasure Cave Key (Spare)", player)))
    set_rule(world.get_location("Gustavson Gulch Destroyed - Dynamite Crate"),
             lambda state: (state.can_reach_region("Fort Alldead", player) and
                            state.has("Toy Skeletons", player)) or
                            state.has("Gustavson Gulch Treasure Cave Key", player) or
                            state.has("Gustavson Gulch Treasure Cave Key (Spare)", player))
    set_rule(world.get_location("Railroad Camp (East) - Rock Monster's Remains (Dr. Morton's Quest)"),
             lambda state: (state.can_reach_region("Frisco", player) and
                            state.can_reach_region("Map Region B", player) and
                            state.has("A Year's Supply Of Dynamite", player)))
    set_rule(world.get_location("Year Supply of Dynamite Crafted - 52 Dynamite"),
             lambda state: state.can_reach_region("Map Region B", player))
    set_rule(world.get_location("Kaye Ridge Mine (Level 2) - Triangular Stones"),
             lambda state: (state.has("A Length Of Rope", player) and
                            state.has("Shovel", player) and
                            state.can_reach_region("Butterfield Ranch", player)))
    set_rule(world.get_location("Kaye Ridge Mine (Level 2) - Bean-Iron Deposit"),
             lambda state: (state.has("A Length Of Rope", player) and
                            state.has("Beans Illustrated", player) and
                            state.has("Pickaxe", player)))
    set_rule(world.get_location("Kaye Ridge Mine (Level 3) - Pick-Head"),
             lambda state: state.has("A Length Of Rope", player))
    set_rule(world.get_location("Butterfield Ranch Barn - Milk Shelf"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Butterfield Ranch Barn - Toybox"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Snake Spring - Temporal Rift"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("Old Mission Catacombs - Cemented Skull Pile"),
             lambda state: state.has("Pickaxe", player))
    set_rule(world.get_location("Old Mission - Holy Relic Quest Completed"),
             lambda state: state.has("St. Beefus' Finger", player) and
                           state.has("Santa Cortada's Skull", player) and
                           state.has("Pope's Pelvis", player))
    set_rule(world.get_location("Old Millinery - Office Safe"),
             lambda state: (state.has("Locks And How To Pick Them", player) and
                            state.has("Get Crackin': A Guide To Modern Safes", player)))
    set_rule(world.get_location("The Silver Plater - Plated Barbed Wire"),
             lambda state: state.has("Big Coil Of Barbed Wire", player))
    set_rule(world.get_location("Lost Dutch Oven Mine - Sluice"),
             lambda state: state.can_reach_region("Snakepit Mine", player))
    set_rule(world.get_location("Lost Dutch Oven Mine (Level 1) [Stench Resistance] - Lockers (Item 1)"),
             lambda state: has_stench_resistance(state, world))
    set_rule(world.get_location("Lost Dutch Oven Mine (Level 1) [Stench Resistance] - Lockers (Item 2)"),
             lambda state: has_stench_resistance(state, world))
    set_rule(world.get_location("Lost Dutch Oven Mine (Level 1) [Stench Resistance] - Spittoon"),
             lambda state: has_stench_resistance(state, world))
    set_rule(world.get_location("Lost Dutch Oven Mine (Pit) [Stench Resistance] - Emerald Rock"),
             lambda state: (has_stench_resistance(state, world) and
                            state.has("Pickaxe", player)))
    set_rule(world.get_location("El Vibrato Chamber (Lost Dutch Oven Mine) [Stench Resistance] - Leftmost Box"),
             lambda state: (has_stench_resistance(state, world) and
                            has_elv_key_source(state, world)))
    set_rule(world.get_location("El Vibrato Chamber (Lost Dutch Oven Mine) [Stench Resistance] - Locked Box"),
             lambda state: (has_stench_resistance(state, world) and
                            has_elv_key_source(state, world)))
    set_rule(world.get_location("El Vibrato Ruin (Lost Dutch Oven Mine) [Stench Resistance] - Cylinder"),
             lambda state: (has_stench_resistance(state, world) and
                            has_elv_key_source(state, world) and
                            has_elv_battery_source(state, world)))
    set_rule(world.get_location("Fort Alldead [Stench Resistance] - Trash Can"),
             lambda state: has_stench_resistance(state, world))
    set_rule(world.get_location("Fort Alldead Barracks - Bottom-Right Footlocker"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Lazy-A Dude Ranch - Dreads Dude Hat Trade"),
             lambda state: state.has("Old Patrol Cap", player))
    set_rule(world.get_location("Lazy-A Dude Ranch - Cowsbane Harvest"),
             lambda state: (state.has("Packet Of Cowsbane Seeds", player) and
                            state.has("Silver-Plated Barbed Wire", player)))
    set_rule(world.get_location("Abandoned Pickle Factory - Puzzle Solved"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Humming Cave - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Circus - Slide Whistle Reward"),
             lambda state: state.has("Slide Whistle", player))
    set_rule(world.get_location("Circus Kid - Lucky Cap Trade"),
             lambda state: (state.has("Balloon", player) and state.has("Lucky Cap", player)))
    set_rule(world.get_location("Circus - Survived the Main Act"),
             lambda state: state.has("Circus Show Ticket", player))
    set_rule(world.get_location("Circus Destroyed - Barnaby Bob's Safe"),
             lambda state: (state.can_reach_region("Fort Alldead", player) and
                            state.has("Toy Skeletons", player)))
    set_rule(world.get_location("Breadwood Bunkhouse - Footlocker"),
             lambda state: state.has("Locks And How To Pick Them", player))

    set_rule(world.get_location("Ghostwood - Ghost Cactus"),
             lambda state: state.has("Ghostwood Visitor's Permit", player)) ##player needs this for issued permit
    
    set_rule(world.get_location("Ghostwood - Sharpened Pencil"),
             lambda state: state.has("Ghost Pencil", player)) ##player needs this for issued permit
    
    set_rule(world.get_location("Ghostwood Town Hall - Issued ID"),
             lambda state: state.can_reach_location("Ghostwood - Sharpened Pencil", player) and
                           state.can_reach_location("Ghostwood - Ghost Cactus", player) and
                           state.has("Sharpened Ghost Pencil", player) and  ##player needs this for permit and id issued and going forward
                           state.can_reach_location("Ghostwood Town Hall - Issued Permit", player))
    
    set_rule(world.get_location("Ghostwood Office Supply - Stapler"),
             lambda state: state.can_reach_location("Ghostwood Town Hall - Issued ID", player) and
                           state.has("Ghostwood Visitor's ID", player))
    
    set_rule(world.get_location("Ghostwood Jail - Stapled Report"),
             lambda state: state.can_reach_location("Ghostwood Office Supply - Stapler", player) and
                           state.has("Ghost Stapler", player)) ##needs this for all checks going forward
    
    set_rule(world.get_location("Ghostwood Stable - Got IDDTF"),
             lambda state: state.can_reach_location("Ghostwood Jail - Stapled Report", player) and
                           state.has("Breadwood Logging Report", player)) ##need this for future checks
    
    set_rule(world.get_location("Ghostwood Salooooon - Staple Remover"),
             lambda state: state.can_reach_location("Ghostwood Stable - Got IDDTF", player) and
                           state.has("Breadwood Logging Report Folder", player)) ##need this for future checks
    
    set_rule(world.get_location("Ghostwood Town Hall - The Final Form"),
             lambda state: state.can_reach_location("Ghostwood Salooooon - Staple Remover", player) and
                           state.has("Ghost Staple Remover", player)) ##need this for future checks
    
    set_rule(world.get_location("Ghostwood Town Hall - Permit Finally Processed"),
             lambda state: state.can_reach_location("Ghostwood Town Hall - The Final Form", player) and
                           state.has("Breadwood Logging Permit Forms", player)) ##need this and everything else for this to be in logic.
    
    set_rule(world.get_location("Ghostwood Salooooon - Whiskey Bottle"),
             lambda state: state.has("Ghostwood Visitor's ID", player) and
                           state.can_reach_location("Ghostwood Town Hall - Issued ID", player))
    
    set_rule(world.get_location("Soupstock Lode (Level 1) - Workbench Toolbox (Item 1)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Soupstock Lode (Level 1) - Workbench Toolbox (Item 2)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Soupstock Lode (Level 1) - Bean-Iron Deposit (Bottom Left)"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    #set_rule(world.get_location("El Vibrato Chamber (Soupstock Lode) - Chest"),
             #lambda state: state.has("Progressive El Vibrato Device", player, 2))
    set_rule(world.get_location("El Vibrato Chamber (Soupstock Lode) - Vending Machine KROKUZ CHOTAZAK"),
             lambda state: state.has("El Vibrato Fluid x5", player))
    set_rule(world.get_location("El Vibrato Chamber (Soupstock Lode) - Vending Machine KROKUZ GACHAKUZ"),
             lambda state: state.has("El Vibrato Fluid x5", player))
    set_rule(world.get_location("El Vibrato Chamber (Soupstock Lode) - Vending Machine KROKUZ NOHONOKSTA"),
             lambda state: state.has("El Vibrato Fluid x5", player))
    set_rule(world.get_location("El Vibrato Chamber (Soupstock Lode) - Vending Machine KROKUZ TASTA STAZAK"),
             lambda state: state.has("El Vibrato Fluid x5", player))
    set_rule(world.get_location("Military Cemetery - 2nd Lt. 69th Innuendo Div. (Combat)"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Fort Memoriam Barracks [Stench Resistance] - Trash Pile"),
             lambda state: has_stench_resistance(state, world))
    set_rule(world.get_location("Alexandria Ranch Vault - Glass Case (Right)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Alexandria Ranch Vault - Glass Case (Middle)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Alexandria Ranch Vault - Glass Case (Left)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Curly's Cairn (Alexandria Ranch) - Under the Cairn"),
             lambda state: state.has("Progressive Curly's Meat", player, 1))
    set_rule(world.get_location("Roy Bean's House - Honey Bean"),
             lambda state: (state.can_reach_region("Frisco", player) and
                            (state.has("A Year's Supply Of Dynamite", player) and
                             state.can_reach_region("Map Region B", player)) and
                            can_build_bridge(state, world)))
    set_rule(world.get_location("Jelly Bean Thieves' Hideout - Crate Beside Bed"),
             lambda state: state.has("Crowbar", player))
    set_rule(world.get_location("Shroomcave - First Magic Mushroom"),
             lambda state: (state.has("Mycology, Yourcology", player) and
                            state.has("Mushroom Plucking Pliers", player)))
    set_rule(world.get_location("Shroomcave - Second Magic Mushroom"),
             lambda state: (state.has("Mycology, Yourcology", player) and
                            state.has("Mushroom Plucking Pliers", player)))
    set_rule(world.get_location("Shroomcave - Third Magic Mushroom"),
             lambda state: (state.has("Mycology, Yourcology", player) and
                            state.has("Mushroom Plucking Pliers", player)))
    set_rule(world.get_location("Shroomcave (Hidden Lounge) - Lava Lamp"),
             lambda state: (state.has("Lactarius Dirtihippica mushroom x4", player) and
                            state.can_reach_region("Fort of Darkness", player))) #To trade for Dirtihippica extract
    set_rule(world.get_location("Shroomcave (Hidden Lounge) - Jellybean Jar"),
             lambda state: (state.has("Lactarius Dirtihippica mushroom x4", player) and
                            state.can_reach_region("Fort of Darkness", player))) #To trade for Dirtihippica extract
    set_rule(world.get_location("Fort of Darkness (First Tent) - Free Mushroom"),
             lambda state: state.has("Mind Your Meat", player))
    set_rule(world.get_location("Dirtwater Band - Recruit Jaw Harp Player"),
             lambda state: state.has("Jaw Harp", player))
    set_rule(world.get_location("Fort of Darkness (Fifth Tent) - Gun Safe"),
             lambda state: state.has("Get Crackin': A Guide To Modern Safes", player))
    set_rule(world.get_location("Fort of Darkness - Temporal Rift"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("Fort Treason Barracks - Top-Left Footlocker"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Treason Barracks - Top-Right Footlocker (Item 1)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Treason Barracks - Top-Right Footlocker (Item 2)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Fort Treason Barracks - Bottom-Right Footlocker"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Hellstrom Ranch - Lucky Horseshoe"),
             lambda state: state.can_reach_region("Hellstrom Ranch", player))
    set_rule(world.get_location("Jumbleneck Mine - Grease Barrel"),
             lambda state: state.has("Paper Bag", player))
    set_rule(world.get_location("Jumbleneck Mine Foreman's Office - Safe (Item 1)"),
             lambda state: (state.has("Get Crackin': A Guide To Modern Safes", player)))
    set_rule(world.get_location("Jumbleneck Mine Foreman's Office - Safe (Item 2)"),
             lambda state: (state.has("Get Crackin': A Guide To Modern Safes", player)))
    set_rule(world.get_location("Jumbleneck Mine (Left Tunnel) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Jumbleneck Mine (Right Tunnel) - Idol"),
             lambda state: (state.has("Unstable Stick Of Dynamite", player) and
                            state.has("Bag Of Grease", player)))
    set_rule(world.get_location("El Vibrato Construction Facility (Curious Copse) - BUGAANZEVE"),
             lambda state: (state.can_reach_location("El Vibrato Ruin (Lost Dutch Oven Mine) [Stench Resistance] - Cylinder", player) and 
                            state.has("Progressive El Vibrato Cylinder", player, 1) and
                            state.has("Progressive El Vibrato Device", player, 2)))
    set_rule(world.get_location("El Vibrato Construction Facility (Curious Copse) - HOSOM NOAN NOFU"),
             lambda state: (state.can_reach_location("El Vibrato Ruin (Lost Dutch Oven Mine) [Stench Resistance] - Cylinder", player) and 
                            state.has("Progressive El Vibrato Cylinder", player, 1) and
                            state.has("Progressive El Vibrato Device", player, 2)))
    set_rule(world.get_location("Curious Abandoned Well Facility (Secondary Storage) - Top Chest"),
             lambda state: state.has("Progressive El Vibrato Device", player, 2))
    set_rule(world.get_location("Curious Abandoned Well Facility (Secondary Storage) - Bottom Chest"),
             lambda state: state.has("Progressive El Vibrato Device", player, 2))
    set_rule(world.get_location("Reboot Hill (Plot 1) - Wise Ol' Jed Marmot's Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Reboot Hill (Plot 1) - Big Bob Hurlingham's Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Reboot Hill (Plot 2) - Dink 'Scotch' Terkinson's Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Reboot Hill (Plot 2) - Fred Deeks' Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Reboot Hill (Plot 2) - Annette Jangle's Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Reboot Hill (Plot 2) - Fancy Tomb (Middle)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Reboot Hill (Plot 2) - Fancy Tomb (Right)"),
             lambda state: state.has("Get Crackin': A Guide To Modern Safes", player))
    set_rule(world.get_location("Reboot Hill (Plot 3) - Paulette Tootsbury's Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("Reboot Hill (Plot 3) [Stench Resistance] - Outhouse"),
             lambda state: has_stench_resistance(state, world))
    set_rule(world.get_location("Reboot Hill (Plot 3) - Stanrietta Minkleston's Grave"),
             lambda state: state.has("Shovel", player))
    set_rule(world.get_location("ReBoot Hill - Tontine Treasure Chest"),
             lambda state: (state.has("Key Fragment 1", player) and
                            state.has("Key Fragment 2", player) and
                            state.has("Key Fragment 3", player)))
    set_rule(world.get_location("The West Pole - Leftmost Cairn (Dr. Morton's Quest)"),
             lambda state: state.can_reach_region("Frisco", player))
    set_rule(world.get_location("Temporal Nexus - Camaro"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("Temporal Nexus - Stagecoach"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("Temporal Nexus - Robot"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("Temporal Nexus - Jawbone"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("The Great Garbanzo's Hideout - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Buffalo Pile (Sleeping Quarters) - Left Footlocker (Item 1)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Buffalo Pile (Sleeping Quarters) - Left Footlocker (Item 2)"),
             lambda state: state.has("Locks And How To Pick Them", player))
    set_rule(world.get_location("Buffalo Pile (Sleeping Quarters) - Right Footlocker"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Buffalo Pile Locker Key", player)))
    set_rule(world.get_location("Madness Maw Mine (Level 2) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Madness Maw Mine (Curly's Cave) - Nightstand"),
             lambda state: state.has("Progressive Curly's Meat", player, 2) and state.has("Pickaxe", player))
    set_rule(world.get_location("Madness Maw Mine (Curly's Cave) - Pie Safe"),
             lambda state: state.has("Progressive Curly's Meat", player, 2) and state.has("Pickaxe", player))
    set_rule(world.get_location("Madness Maw Mine (Level 4) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Kellogg Ranch (Main Building) - Loose Floorboard"),
             lambda state: state.has("Crowbar", player))
    set_rule(world.get_location("Kellogg Ranch (Office) - Animal Skeleton"),
             lambda state: state.can_reach_region("Petting Cemetery", player))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - First Locker (Item 1)"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - First Locker (Item 2)"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - Second Locker"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - Fourth Locker"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - Fifth Locker"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - Sixth Locker (Item 1)"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Dormitory) - Sixth Locker (Item 2)"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Kitchen) - Dough Baked"),
             lambda state: state.has("Bag Of Mixed Grain", player))
    set_rule(world.get_location("Kellogg Ranch (Barn) - Barbed Wire"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Kellogg Ranch (Barn) - Grain Pile"),
             lambda state: (state.has("Locks And How To Pick Them", player) or
                            state.has("Kellogg Ranch Keyring", player)))
    set_rule(world.get_location("Fort Unnecessary - Time Portal"),
             lambda state: state.has("Key-Shaped El Vibrato Device", player))
    set_rule(world.get_location("Abandoned Mine - Drywasher"),
             lambda state: state.can_reach_region("Snakepit Mine", player))
    set_rule(world.get_location("Abandoned Mine (Inside) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Abandoned Mine (Side Tunnel 1) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Abandoned Mine (Side Tunnel 2) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("Abandoned Mine (Side Tunnel 2) - Drilling Machine"),
             lambda state: (state.can_reach_region("Frisco", player) and
                            state.can_reach_region("Dr. Morton's House", player) and
                            state.has("Interesting Rock", player) and
                            state.has("Weird Rock Sample", player)))
    set_rule(world.get_location("El Vibrato Storage Room (Abandoned Mine) - Card Table (Item 1)"),
             lambda state: state.has("Progressive El Vibrato Device", player, 2) and state.has("Pickaxe", player))
    set_rule(world.get_location("El Vibrato Storage Room (Abandoned Mine) - Card Table (Item 2)"),
             lambda state: state.has("Progressive El Vibrato Device", player, 2) and state.has("Pickaxe", player))
    set_rule(world.get_location("El Vibrato Storage Room (Abandoned Mine) - Cylinder"),
             lambda state: state.has("Progressive El Vibrato Device", player, 2) and state.has("Pickaxe", player))
    set_rule(world.get_location("Morton's Quarry (Tiny Diverticulum) - Hex Puzzle"),
             lambda state: (state.can_reach_region("Frisco", player) and
                            state.can_reach_region("Dr. Morton's House", player) and
                            state.can_reach_location("Abandoned Mine (Side Tunnel 2) - Drilling Machine", player) and #since player needs to be able to get in here, this is also required.
                            state.has("Interesting Rock", player) and
                            state.has("Weird Rock Sample", player) and
                            state.has("High-Tech Drill Bit", player)))
    set_rule(world.get_location("Morton's Quarry - Dr. Morton's Quest Completion"),
             lambda state: (state.can_reach_region("Frisco", player) and
                            state.can_reach_region("Dr. Morton's House", player) and
                            state.has("Interesting Rock", player) and
                            state.has("Weird Rock Sample", player) and
                            state.has("High-Tech Drill Bit", player)))
    set_rule(world.get_location("Jeweler's Cabin - Coal"),
             lambda state: state.has("Superdense Coal", player))
    set_rule(world.get_location("Jeweler's Cabin - Sapphire"),
             lambda state: state.has("Cool Sapphire", player))
    set_rule(world.get_location("Jeweler's Cabin - Cowseye"),
             lambda state: state.has("Cowseye", player))
    set_rule(world.get_location("Jeweler's Cabin - Diamond"),
             lambda state: state.has("Superdense Coal", player))
    set_rule(world.get_location("Jeweler's Cabin - Emerald"),
             lambda state: state.has("Effluvious Emerald", player))
    set_rule(world.get_location("Jeweler's Cabin - Ruby"),
             lambda state: state.has("Unbreakable Ruby", player))
    set_rule(world.get_location("Jeweler's Cabin - Silicon"),
             lambda state: state.has("Strange Silvery Crystal", player))
    set_rule(world.get_location("Jeweler's Cabin - Diorite"),
             lambda state: state.has("Polished Diorite", player))
    set_rule(world.get_location("Jeweler's Cabin - Spectacles"),
             lambda state: state.can_reach_region("Fort Unnecessary", player))
    set_rule(world.get_location("El Vibrato Chamber (Curious False Mountain) - Chronokey Fabrication"),
             lambda state: state.has("Progressive El Vibrato Cylinder", player, 3))
    set_rule(world.get_location("El Vibrato Chamber (Curious False Mountain) - TIMESQUEEZE Cowsbane Seeds"),
             lambda state: state.has("Packet Of Cowsbane Seeds", player) and
                          (state.can_reach_location("Lazy-A Dude Ranch - Cowsbane Harvest", player) or
                           state.has("Progressive El Vibrato Cylinder", player, 3)))
    set_rule(world.get_location("Alamo Rent-A-Mule - Rented a Mule"),
             lambda state: state.can_reach_region("Fort Unnecessary", player))
    set_rule(world.get_location("Curious Flat Plain - Garbage Return"),
             lambda state: state.has("Progressive El Vibrato Cylinder", player, 2))
    set_rule(world.get_location("Deepest Delve Mine (Alt Entrance) - Bean-Iron Deposit"),
             lambda state: state.has("Beans Illustrated", player) and state.has("Pickaxe", player))
    set_rule(world.get_location("El Vibrato Control Center (Deepest Delve Mine) - El Vibrato Quest Completion"),
             lambda state: (state.has("Pickaxe", player) and
                            state.has("El Vibrato Cross", player) and
                            state.can_reach_location("El Vibrato Ruin (Lost Dutch Oven Mine) [Stench Resistance] - Cylinder", player) and
                            state.can_reach_region("Curious False Mountain", player) and
                            state.can_reach_region("Curious Flat Plain", player) and
                            state.has("Progressive El Vibrato Cylinder", player, 3)))
    set_rule(world.get_location("Halloway's Hideaway - Half of Curly's Map"),
             lambda state: (state.has("Progressive Curly's Meat", player, 4)))
    set_rule(world.get_location("Halloway's Hideaway - X Marks the Spot"),
             lambda state: (state.has("Progressive Curly's Meat", player, 5) and
                            state.has("Shovel", player)))

    set_rule(world.get_location("Rufus' Gifts - Gift 1"),
             lambda state: state.has("Blank Postcard", player))
    set_rule(world.get_location("Rufus' Gifts - Gift 2"),
             lambda state: state.has("Blank Postcard", player, 2))
    set_rule(world.get_location("Rufus' Gifts - Gift 3"),
             lambda state: state.has("Blank Postcard", player, 3))
    set_rule(world.get_location("Rufus' Gifts - Gift 4"),
             lambda state: state.has("Blank Postcard", player, 4))
    set_rule(world.get_location("Rufus' Gifts - Gift 5"),
             lambda state: state.has("Blank Postcard", player, 5))
    set_rule(world.get_location("Opened Charred Locket"),
             lambda state: state.has("Charred Locket", player) and state.has("Locks And How To Pick Them", player))

    #Same deal here as with the El Vibrato cylinders, only need one for each of these locations but need to guarantee all 3 are accessible before spending on any given check
    #The El Vibrato Cylinders no longer need maxed numbered checks but you get it.
    set_rule(world.get_location("Master Cookery Crafting - Level 1 (Badge)"),
             lambda state: state.has("Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 1 (Skillet)"),
             lambda state: state.has("Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 1 (Spatula)"),
             lambda state: state.has("Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 2 (Collander)"),
             lambda state: state.has("Dense Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 2 (Ladle)"),
             lambda state: state.has("Dense Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 2 (Saucepan)"),
             lambda state: state.has("Dense Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 3 (Kettle)"),
             lambda state: state.has("Delicate Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 3 (Shootin' Iron)"),
             lambda state: state.has("Delicate Bean-Iron Nugget", player, 3))
    set_rule(world.get_location("Master Cookery Crafting - Level 3 (Whisk)"),
             lambda state: state.has("Delicate Bean-Iron Nugget", player, 3))

    if options.dlc_enabled:
        set_rule(world.get_location("Desert House - Macready's Grave"),
             lambda state: (state.has("Basics Of Gun Law", player) and
                            state.has("Duel Law", player) and
                            state.has("1878 Nautical Almanac", player) and
                            state.has("Shovel", player) and
                            state.can_reach_region("Gun Manor Art Gallery", player)))

        set_rule(world.get_location("Back of Gun Manor [Stench Resistance] - Compost Heap"),
             lambda state: has_stench_resistance(state, world))
        set_rule(world.get_location("Gun Manor Hedge Maze - Tea Leaf Bush"),
             lambda state: state.has("Tea Service", player))
        set_rule(world.get_location("Gun Manor Boiler Room - Boiler Spout"),
             lambda state: state.has("Tea Service (With Tea Leaves)", player))
        set_rule(world.get_location("Gun Manor Carriage House - Lathe"),
             lambda state: state.has("Wobbly Billiards Cue", player))
        set_rule(world.get_location("Gun Manor Visitor Center - Photo"),
             lambda state: (state.can_reach_region("Gun Manor Art Gallery", player) and
                            state.has("Basics Of Gun Law", player) and
                            state.has("Duel Law", player) and
                            state.has("1878 Nautical Almanac", player) and
                            state.has("Shovel", player) and
                            state.has("Macready's Pocketwatch", player)))
        set_rule(world.get_location("Gun Manor Visitor Center - SouvenIRS Stand"),
             lambda state: (state.can_reach_region("Mr. Gun's Manliness Room", player) and
                            state.has("Shower Curtain", player)))
        set_rule(world.get_location("Gun Manor Laboratory - Workbench"),
             lambda state: (state.has("Wad Of Stuffing", player) and
                            state.has("1.2337\" Diameter Tin Can", player)))
        set_rule(world.get_location("Gun Manor Laboratory - Gunsmithing Tools (Opus)"),
             lambda state: state.has("Mrs. Gun's Blueprint", player))
        set_rule(world.get_location("Gun Manor Parlor - Sofa Cushions (Murdered Chili)"),
             lambda state: (state.can_reach_region("Gun Manor Dining Room", player) and
                            state.has("Chili Sin Pistoles", player)))
        set_rule(world.get_location("Gun Manor Kitchen - Spice Rack"),
             lambda state: state.can_reach_region("Gun Manor Dining Room", player))
        set_rule(world.get_location("Gun Manor Kitchen - Cooked the Chili"),
             lambda state: (state.can_reach_region("Gun Manor Dining Room", player) and
                            state.can_reach_region("Gun Manor Library", player) and
                            state.has("Chili Spices", player) and
                            state.has("A Pile Of Loose Chili Beans", player)))
        set_rule(world.get_location("Gun Manor Larder - Right Shelf"),
             lambda state: state.can_reach_region("Gun Manor Laboratory", player))
        set_rule(world.get_location("Gun Manor Library - Fun Law Returned"),
             lambda state: state.has("Fun Law: Rules For Parlor Games", player))
        set_rule(world.get_location("Gun Manor Library - Duelling Banjos Returned"),
             lambda state: state.has("Duelling Banjos", player))
        set_rule(world.get_location("Gun Manor Art Gallery - Clock Noon Objection"),
             lambda state: (state.has("Basics Of Gun Law", player) and
                            state.has("Duel Law", player)))
        set_rule(world.get_location("Gun Manor Art Gallery - Lawyer Quest Completion"),
             lambda state: (state.has("Basics Of Gun Law", player) and
                            state.has("Duel Law", player) and
                            state.has("1878 Nautical Almanac", player) and
                            state.has("Shovel", player) and
                            state.has("Macready's Pocketwatch", player)))
        set_rule(world.get_location("Gun Manor Billiards Room - Pool Table"), #Not a hard requirement, but the chalk and textbook don't have another use and this is necessary for the peaceful ghost resolution
             lambda state: (state.has("Balanced Billiards Cue", player) and
                            state.has("Blue Chalk", player) and
                            state.has("Geometry Textbook", player)))
        set_rule(world.get_location("Gun Manor Nursery - Crib"),
             lambda state: state.has("Blank Sheet Music", player))
        set_rule(world.get_location("Mr. Gun's Manliness Room - Booze Cart"),
             lambda state: state.has("Shower Curtain", player))

        set_rule(world.get_location("Magic-Infused Leaf Crafting - 3 Leaves"),
                 lambda state: state.can_reach_region("Gun Manor Hedge Maze", player))
        set_rule(world.get_location("Magic-Infused Leaf Crafting - 5 Leaves"),
                 lambda state: state.can_reach_region("Gun Manor Hedge Maze", player))
        set_rule(world.get_location("Magic-Infused Leaf Crafting - 7 Leaves"),
                 lambda state: state.can_reach_region("Gun Manor Hedge Maze", player) and
                               state.has("The Hedge Wizard's Orb", player))
        set_rule(world.get_location("Spider Part Crafting - 4 Piles"),
                 lambda state: state.can_reach_region("Gun Manor Cellar", player))
        set_rule(world.get_location("Spider Part Crafting - 6 Piles"),
                 lambda state: state.can_reach_region("Gun Manor Cellar", player))
        set_rule(world.get_location("Spider Part Crafting - 8 Piles"),
                 lambda state: state.can_reach_region("Gun Manor Cellar", player))

    if options.wander_sanity:
        set_rule(world.get_location("Wander Sanity (Region A) - Murder Pepper (Chef Quest)"),
                     lambda state: state.has("Shaker Of Saltpeter", player))
        set_rule(world.get_location("Wander Sanity (Region D) - Drunk Ghost (Give Whiskey)"),
                     lambda state: state.has("Bottle Of Ghost Whiskey", player))

    if options.crate_sanity:
        set_rule(world.get_location("Crate Sanity - 3rd Medical Container"),
                     lambda state: (state.has("Crowbar", player) and
                                    (state.can_reach_region("Map Region B", player) or
                                     state.can_reach_region("Map Region C", player) or
                                     state.can_reach_region("Map Region E", player) or
                                     state.can_reach_region("Map Region F", player) or #this lets us open the crates without getting angry...
                                     state.can_reach_region("Map Region G", player) or
                                     state.can_reach_region("Map Region H", player))) or

                                   (state.has("Locks And How To Pick Them", player) and
                                    state.can_reach_region("Map Region B", player)) or
                                    
                                   state.can_reach_region("Map Region D", player)) #or 
                                   #state.can_reach_region("Map Region F", player))# Lets not include this, and instead make it glitched logic. player will need to gain anger over and over again to do it this way
        set_rule(world.get_location("Crate Sanity - 6th Medical Container"),
                     lambda state: (state.has("Crowbar", player) and
                                    (state.can_reach_region("Map Region B", player) or
                                     state.can_reach_region("Map Region C", player) or
                                     state.can_reach_region("Map Region E", player) or
                                     state.can_reach_region("Map Region F", player) or #this lets us open the crates without getting angry...
                                     state.can_reach_region("Map Region G", player) or
                                     state.can_reach_region("Map Region H", player))) or

                                   (state.has("Locks And How To Pick Them", player) and
                                    state.can_reach_region("Map Region B", player)) or
                                    
                                   state.can_reach_region("Map Region D", player)) #or 
                                   #state.can_reach_region("Map Region F", player))# Lets not include this, and instead make it glitched logic. player will need to gain anger over and over again to do it this way
        set_rule(world.get_location("Crate Sanity - 9th Medical Container"),
                     lambda state: (state.has("Crowbar", player) and
                                    (state.can_reach_region("Map Region B", player) or
                                     state.can_reach_region("Map Region C", player) or
                                     state.can_reach_region("Map Region E", player) or
                                     state.can_reach_region("Map Region F", player) or #this lets us open the crates without getting angry...
                                     state.can_reach_region("Map Region G", player) or
                                     state.can_reach_region("Map Region H", player))) or

                                   (state.has("Locks And How To Pick Them", player) and
                                    state.can_reach_region("Map Region B", player)) or
                                    
                                   state.can_reach_region("Map Region D", player)) #or 
                                   #state.can_reach_region("Map Region F", player))# Lets not include this, and instead make it glitched logic. player will need to gain anger over and over again to do it this way 
        set_rule(world.get_location("Crate Sanity - 5th El Vibrato Container"),
                     lambda state: state.has("Progressive El Vibrato Device", player, 2))
        set_rule(world.get_location("Crate Sanity - 7th El Vibrato Container"),
                     lambda state: state.has("Progressive El Vibrato Device", player, 2))
        set_rule(world.get_location("Crate Sanity - 9th El Vibrato Container"),
                     lambda state: state.has("Progressive El Vibrato Device", player, 2))
        set_rule(world.get_location("Crate Sanity - 11th El Vibrato Container"),
                     lambda state: state.has("Progressive El Vibrato Device", player, 2))
        set_rule(world.get_location("Crate Sanity - 13th El Vibrato Container"),
                     lambda state: state.has("Progressive El Vibrato Device", player, 2))
        set_rule(world.get_location("Crate Sanity - 15th El Vibrato Container"),
                     lambda state: state.has("Progressive El Vibrato Device", player, 2))

    if options.haystack_sanity:
        set_rule(world.get_location("Haystack Sanity - 5th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 5)
        set_rule(world.get_location("Haystack Sanity - 6th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 6)
        set_rule(world.get_location("Haystack Sanity - 7th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 7)
        set_rule(world.get_location("Haystack Sanity - 8th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 8)
        set_rule(world.get_location("Haystack Sanity - 9th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 9)
        set_rule(world.get_location("Haystack Sanity - 10th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 10)
        set_rule(world.get_location("Haystack Sanity - 11th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 11)
        set_rule(world.get_location("Haystack Sanity - 12th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 12)
        set_rule(world.get_location("Haystack Sanity - 13th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 13)
        set_rule(world.get_location("Haystack Sanity - 14th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 14)
        set_rule(world.get_location("Haystack Sanity - 15th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 15)
        set_rule(world.get_location("Haystack Sanity - 16th Haystack"),
                    lambda state: haystack_sanity_count(state, world)>= 16)