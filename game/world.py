from __future__ import annotations

from dataclasses import dataclass, field
import math
import random

import pygame

from game import settings
from game.entities import Animal, HumanNPC, Player, ResourceNode, Vec2


@dataclass
class IslandState:
    name: str
    island_rect: pygame.Rect
    house_rect: pygame.Rect
    house_safe_rect: pygame.Rect
    dock_rect: pygame.Rect
    resources: list[ResourceNode] = field(default_factory=list)
    animals: list[Animal] = field(default_factory=list)
    npcs: list[HumanNPC] = field(default_factory=list)
    pending_resource_respawns: list[tuple[float, str]] = field(default_factory=list)
    pending_animal_respawns: list[tuple[float, str]] = field(default_factory=list)


class World:
    def __init__(self) -> None:
        self.player = Player(Vec2(0, 0))
        self.time_of_day = 8.0
        self.day_count = 1
        self.message = "Find food and survive on the island."
        self.message_timer = 0.0
        self.game_over = False

        self.scene = "island"
        self.boat_owned = False
        self.boat_pos = Vec2(settings.VIRTUAL_WIDTH // 2, settings.VIRTUAL_HEIGHT // 2)
        self.current_island_index = 0

        self.islands: list[IslandState] = []
        self.world_map_island_markers: list[pygame.Rect] = []
        self.world_map_docks: list[pygame.Rect] = []
        self._build_islands()
        self._sync_current_island_refs()

        self.player.pos = Vec2(self.house_rect.centerx - 6, self.house_rect.centery - 6)

    def _build_islands(self) -> None:
        island_rect = pygame.Rect(24, 20, settings.VIRTUAL_WIDTH - 48, settings.VIRTUAL_HEIGHT - 36)

        island_defs = [
            {
                "name": "Home Island",
                "resource_counts": {"tree": 52, "stone": 36},
                "animals": [{"species": "boar", "count": 24}],
                "npcs": [],
            },
            {
                "name": "Pine Island",
                "resource_counts": {"tree": 60, "bush": 36, "flower": 18},
                "animals": [{"species": "wolf", "count": 16}, {"species": "oil_beetle", "count": 14}],
                "npcs": ["Eli"],
            },
            {
                "name": "Red Reef Island",
                "resource_counts": {"stone": 42, "bush": 28, "flower": 36},
                "animals": [{"species": "crab", "count": 16}, {"species": "oil_beetle", "count": 14}],
                "npcs": ["Mira"],
            },
        ]

        marker_rects = [
            pygame.Rect(80, 70, 84, 56),
            pygame.Rect(280, 56, 100, 64),
            pygame.Rect(186, 196, 108, 70),
        ]

        for index, island_def in enumerate(island_defs):
            house_rect = pygame.Rect(0, 0, settings.HOUSE_WIDTH, settings.HOUSE_HEIGHT)
            house_rect.center = island_rect.center
            house_safe_rect = house_rect.inflate(settings.HOUSE_SAFE_MARGIN * 2, settings.HOUSE_SAFE_MARGIN * 2)

            dock_rect = pygame.Rect(0, 0, settings.DOCK_WIDTH, settings.DOCK_HEIGHT)
            dock_rect.midbottom = (island_rect.centerx, island_rect.bottom - 6)

            state = IslandState(
                name=island_def["name"],
                island_rect=island_rect.copy(),
                house_rect=house_rect,
                house_safe_rect=house_safe_rect,
                dock_rect=dock_rect,
            )

            self._spawn_island_content(state, island_def)
            self.islands.append(state)
            self.world_map_island_markers.append(marker_rects[index])

            world_dock = pygame.Rect(0, 0, 14, 8)
            world_dock.midbottom = (marker_rects[index].centerx, marker_rects[index].bottom + 6)
            self.world_map_docks.append(world_dock)

    def _spawn_island_content(self, island: IslandState, island_def: dict) -> None:
        for kind, count in island_def["resource_counts"].items():
            for _ in range(count):
                island.resources.append(self._make_resource(island, kind))

        for animal_def in island_def["animals"]:
            data = self._animal_data(animal_def["species"])
            for _ in range(animal_def["count"]):
                island.animals.append(
                    Animal(
                        pos=self._random_position(island, 12),
                        species=animal_def["species"],
                        color=data["color"],
                        reward=data["reward"],
                    )
                )

        for npc_name in island_def["npcs"]:
            island.npcs.append(HumanNPC(name=npc_name, pos=self._random_position(island, 12)))

    def _random_position(self, island: IslandState, size: int) -> Vec2:
        blocked_areas = [island.house_safe_rect, island.dock_rect.inflate(14, 14)]
        for _ in range(50):
            x = random.randint(island.island_rect.left + 8, island.island_rect.right - size - 8)
            y = random.randint(island.island_rect.top + 8, island.island_rect.bottom - size - 8)
            candidate = pygame.Rect(x, y, size, size)
            if not any(candidate.colliderect(blocked) for blocked in blocked_areas):
                return Vec2(x, y)

        return Vec2(island.island_rect.left + 8, island.island_rect.top + 8)

    def _make_resource(self, island: IslandState, kind: str) -> ResourceNode:
        resource_map = {
            "tree": dict(size=14, durability=3, color=(34, 108, 48), reward={"wood": 3}),
            "stone": dict(size=12, durability=4, color=settings.GRAY, reward={"stone": 2}),
            "bush": dict(size=10, durability=2, color=(78, 160, 76), reward={"fiber": 2, "berry": 1}),
            "flower": dict(size=8, durability=1, color=settings.PINK, reward={"flower": 1}),
        }
        data = resource_map[kind]
        return ResourceNode(
            kind=kind,
            pos=self._random_position(island, data["size"]),
            size=data["size"],
            durability=data["durability"],
            color=data["color"],
            reward=data["reward"],
        )

    def _sync_current_island_refs(self) -> None:
        island = self.current_island
        self.island_rect = island.island_rect
        self.house_rect = island.house_rect
        self.house_safe_rect = island.house_safe_rect
        self.dock_rect = island.dock_rect
        self.resources = island.resources
        self.animals = island.animals
        self.npcs = island.npcs
        self.pending_resource_respawns = island.pending_resource_respawns
        self.pending_animal_respawns = island.pending_animal_respawns

    @property
    def current_island(self) -> IslandState:
        return self.islands[self.current_island_index]

    def update(self, dt: float) -> None:
        if self.game_over:
            return

        if self.scene == "island":
            self.player.update_survival(dt, self.player_in_house())
            self._update_animals(dt)
            self._update_respawns(dt)

        self._update_time(dt)
        self.message_timer = max(0.0, self.message_timer - dt)

        if self.player.health <= 0:
            self.game_over = True
            self.message = "You did not survive. Press ESC to quit."
            self.message_timer = 9999

    def _update_respawns(self, dt: float) -> None:
        island = self.current_island

        if island.pending_resource_respawns:
            next_resource_respawns: list[tuple[float, str]] = []
            for time_left, kind in island.pending_resource_respawns:
                time_left -= dt
                if time_left <= 0:
                    island.resources.append(self._make_resource(island, kind))
                else:
                    next_resource_respawns.append((time_left, kind))
            island.pending_resource_respawns = next_resource_respawns

        if island.pending_animal_respawns:
            next_animal_respawns: list[tuple[float, str]] = []
            for time_left, species in island.pending_animal_respawns:
                time_left -= dt
                if time_left <= 0:
                    animal_data = self._animal_data(species)
                    island.animals.append(
                        Animal(
                            self._random_position(island, 12),
                            species=species,
                            color=animal_data["color"],
                            reward=animal_data["reward"],
                        )
                    )
                else:
                    next_animal_respawns.append((time_left, species))
            island.pending_animal_respawns = next_animal_respawns

        self._sync_current_island_refs()

    def _animal_data(self, species: str) -> dict[str, tuple[int, int, int] | dict[str, int]]:
        if species == "wolf":
            return {"color": (96, 104, 116), "reward": {"meat": 2}}
        if species == "crab":
            return {"color": (170, 74, 52), "reward": {"meat": 2}}
        if species == "oil_beetle":
            return {"color": (208, 188, 54), "reward": {"oil": 1}}
        return {"color": (132, 88, 52), "reward": {"meat": 2}}

    def _update_time(self, dt: float) -> None:
        hours_per_second = 24 / settings.DAY_LENGTH_SECONDS
        previous_time = self.time_of_day
        self.time_of_day += hours_per_second * dt
        if self.time_of_day >= 24:
            self.time_of_day -= 24
            self.day_count += 1
        if previous_time < 6 <= self.time_of_day:
            self.set_message("A new day begins.")

    def _update_animals(self, dt: float) -> None:
        for animal in self.current_island.animals:
            should_attack = animal.update(dt, self.player.center, self.island_rect, self.house_safe_rect)
            if should_attack:
                self.player.take_damage(settings.ANIMAL_ATTACK_DAMAGE)
                animal.reset_attack_cooldown()
                self.set_message("An animal bit you.")

    def move_player(self, direction: Vec2, dt: float) -> None:
        if self.game_over:
            return

        if self.scene == "island":
            self.player.move(direction, dt, self.island_rect)
            return

        if not self.boat_owned:
            return

        if direction.length_squared() > 0:
            direction = direction.normalize()
        self.boat_pos += direction * settings.BOAT_SPEED * dt

        margin = settings.WORLD_MAP_MARGIN
        self.boat_pos.x = max(margin, min(self.boat_pos.x, settings.VIRTUAL_WIDTH - margin))
        self.boat_pos.y = max(margin, min(self.boat_pos.y, settings.VIRTUAL_HEIGHT - margin))

    def interact(self) -> None:
        if self.game_over:
            return

        if self.scene == "world_map":
            self._try_land_from_boat()
            return

        if self._near_dock():
            if not self.boat_owned and self.current_island_index == 0:
                wood = self.player.inventory.get("wood", 0)
                if wood >= settings.BOAT_WOOD_COST:
                    self.player.inventory["wood"] -= settings.BOAT_WOOD_COST
                    self.boat_owned = True
                    self.set_message("You built a boat. Press SPACE at dock to sail.")
                else:
                    self.set_message("Need 20 wood to build a boat.")
                return

            if self.boat_owned:
                self.scene = "world_map"
                self.boat_pos = Vec2(self.world_map_docks[self.current_island_index].center)
                self.set_message("Sailing on world map. Reach a dock and press SPACE to land.")
                return

        target_resource = self._nearest_resource()
        if target_resource:
            target_resource.durability -= self.player.gather_power()
            self.set_message(f"You gathered {target_resource.kind}.")
            if target_resource.durability <= 0:
                self.player.add_items(target_resource.reward)
                self.current_island.resources.remove(target_resource)
                self.current_island.pending_resource_respawns.append((settings.RESPAWN_DELAY_SECONDS, target_resource.kind))
            return

        target_animal = self._nearest_animal()
        if target_animal:
            target_animal.health -= self.player.attack_damage()
            self.set_message("You attacked an animal.")
            if target_animal.health <= 0:
                self.current_island.animals.remove(target_animal)
                self.current_island.pending_animal_respawns.append((settings.RESPAWN_DELAY_SECONDS, target_animal.species))
                self.player.add_items(target_animal.reward)
                axe_message = self.player.register_animal_kill()
                reward_text = ", ".join(f"{count} {name}" for name, count in target_animal.reward.items())
                message = f"You hunted an animal and got {reward_text}."
                if axe_message:
                    message = f"{message} {axe_message}"
                self.set_message(message)
            return

        npc = self._nearest_npc()
        if npc:
            self.set_message(f"{npc.name}: Welcome to {self.current_island.name}.")
            return

        self.set_message("Nothing nearby.")

    def _near_dock(self) -> bool:
        return self.player.center.distance_to(Vec2(self.dock_rect.center)) <= settings.DOCK_INTERACT_RANGE

    def _try_land_from_boat(self) -> None:
        boat_rect = pygame.Rect(int(self.boat_pos.x) - 4, int(self.boat_pos.y) - 4, 8, 8)
        for index, dock in enumerate(self.world_map_docks):
            if boat_rect.colliderect(dock.inflate(8, 8)):
                self.current_island_index = index
                self._sync_current_island_refs()
                self.scene = "island"
                self.player.pos = Vec2(self.dock_rect.centerx - 6, self.dock_rect.centery - 6)
                self.set_message(f"Landed on {self.current_island.name}.")
                return

        self.set_message("Move the boat to a dock to land.")

    def eat_food(self) -> None:
        if self.game_over:
            return
        self.set_message(self.player.eat())

    def craft_stone_axe(self) -> None:
        if self.game_over:
            return
        has_axe = self.player.inventory.get("stone_axe", 0) > 0
        has_torch = self.player.inventory.get("torch", 0) > 0
        can_craft_axe = self.player.inventory.get("wood", 0) >= 3 and self.player.inventory.get("stone", 0) >= 2
        can_craft_torch = self.player.inventory.get("oil", 0) >= 3 and self.player.inventory.get("wood", 0) >= 2

        if not has_axe and can_craft_axe:
            self.set_message(self.player.craft_stone_axe())
            return

        if not has_torch and can_craft_torch:
            self.set_message(self.player.craft_torch())
            return

        if not has_axe:
            self.set_message("Need 3 wood and 2 stone to craft a stone axe.")
            return

        if not has_torch:
            self.set_message("Need 3 oil and 2 wood to craft a torch.")
            return

        self.set_message("You already have a stone axe and torch.")

    def cook_food(self) -> None:
        if self.game_over:
            return
        self.set_message(self.player.cook_meat())

    def player_in_house(self) -> bool:
        if self.scene != "island":
            return False
        return self.house_rect.contains(self.player.rect)

    def _nearest_resource(self) -> ResourceNode | None:
        for resource in self.current_island.resources:
            distance = self.player.center.distance_to(resource.pos + Vec2(resource.size / 2, resource.size / 2))
            if distance <= settings.INTERACT_RANGE:
                return resource
        return None

    def _nearest_animal(self) -> Animal | None:
        for animal in self.current_island.animals:
            if self.player.center.distance_to(animal.center) <= settings.INTERACT_RANGE + 4:
                return animal
        return None

    def _nearest_npc(self) -> HumanNPC | None:
        for npc in self.current_island.npcs:
            if self.player.center.distance_to(Vec2(npc.rect.center)) <= settings.INTERACT_RANGE + 6:
                return npc
        return None

    def set_message(self, message: str) -> None:
        self.message = message
        self.message_timer = 2.0

    def time_label(self) -> str:
        hour = int(self.time_of_day)
        minute = int((self.time_of_day - hour) * 60)
        return f"Day {self.day_count} {hour:02d}:{minute:02d}"

    def light_level(self) -> float:
        cycle = (self.time_of_day / 24.0) * math.tau
        return max(0.15, (math.sin(cycle - math.pi / 2) + 1) / 2)
