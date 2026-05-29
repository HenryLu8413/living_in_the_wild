from __future__ import annotations

from dataclasses import dataclass, field
import random

import pygame

from game import settings


Vec2 = pygame.math.Vector2


@dataclass
class ItemDrop:
    name: str
    hunger_restore: int = 0
    health_restore: int = 0


@dataclass
class ResourceNode:
    kind: str
    pos: Vec2
    size: int
    durability: int
    color: tuple[int, int, int]
    reward: dict[str, int]

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)


@dataclass
class Animal:
    pos: Vec2
    species: str = "boar"
    size: int = 12
    health: int = 30
    color: tuple[int, int, int] = (132, 88, 52)
    reward: dict[str, int] = field(default_factory=lambda: {"meat": 2})
    direction: Vec2 = field(default_factory=lambda: Vec2(random.choice((-1, 1)), random.choice((-1, 1))))
    move_timer: float = 0.0
    attack_timer: float = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)

    @property
    def center(self) -> Vec2:
        return self.pos + Vec2(self.size / 2, self.size / 2)

    def update(self, dt: float, player_pos: Vec2, island_rect: pygame.Rect, blocked_rect: pygame.Rect | None = None) -> bool:
        self.move_timer -= dt
        self.attack_timer = max(0.0, self.attack_timer - dt)

        to_player = player_pos - self.center
        distance = to_player.length() if to_player.length_squared() > 0 else 0

        if distance < settings.ANIMAL_AGGRO_RANGE:
            velocity = to_player.normalize() * settings.ANIMAL_CHASE_SPEED if distance > 0 else Vec2()
        else:
            if self.move_timer <= 0:
                self.move_timer = random.uniform(0.8, 1.8)
                self.direction = Vec2(random.uniform(-1, 1), random.uniform(-1, 1))
                if self.direction.length_squared() > 0:
                    self.direction = self.direction.normalize()
            velocity = self.direction * settings.ANIMAL_SPEED

        previous_pos = self.pos.copy()
        self.pos += velocity * dt
        self.pos.x = max(island_rect.left, min(self.pos.x, island_rect.right - self.size))
        self.pos.y = max(island_rect.top, min(self.pos.y, island_rect.bottom - self.size))

        if blocked_rect and self.rect.colliderect(blocked_rect):
            previous_rect = pygame.Rect(int(previous_pos.x), int(previous_pos.y), self.size, self.size)

            if velocity.x > 0 and previous_rect.right <= blocked_rect.left:
                self.pos.x = blocked_rect.left - self.size
            elif velocity.x < 0 and previous_rect.left >= blocked_rect.right:
                self.pos.x = blocked_rect.right

            if velocity.y > 0 and previous_rect.bottom <= blocked_rect.top:
                self.pos.y = blocked_rect.top - self.size
            elif velocity.y < 0 and previous_rect.top >= blocked_rect.bottom:
                self.pos.y = blocked_rect.bottom

            if self.rect.colliderect(blocked_rect):
                overlaps = {
                    "left": abs(self.rect.right - blocked_rect.left),
                    "right": abs(blocked_rect.right - self.rect.left),
                    "top": abs(self.rect.bottom - blocked_rect.top),
                    "bottom": abs(blocked_rect.bottom - self.rect.top),
                }
                side = min(overlaps, key=overlaps.get)
                if side == "left":
                    self.pos.x = blocked_rect.left - self.size
                elif side == "right":
                    self.pos.x = blocked_rect.right
                elif side == "top":
                    self.pos.y = blocked_rect.top - self.size
                else:
                    self.pos.y = blocked_rect.bottom

        return distance < 14 and self.attack_timer <= 0

    def reset_attack_cooldown(self) -> None:
        self.attack_timer = settings.ANIMAL_ATTACK_COOLDOWN


@dataclass
class HumanNPC:
    name: str
    pos: Vec2
    size: int = 12

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)


@dataclass
class Player:
    pos: Vec2
    size: int = 12
    health: float = settings.MAX_HEALTH
    hunger: float = settings.MAX_HUNGER
    stone_axe_kills: int = 0
    inventory: dict[str, int] = field(
        default_factory=lambda: {
            "wood": 0,
            "stone": 0,
            "fiber": 0,
            "flower": 0,
            "oil": 0,
            "meat": 0,
            "cooked_meat": 0,
            "berry": 2,
            "stone_axe": 0,
            "torch": 0,
        }
    )

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)

    @property
    def center(self) -> Vec2:
        return self.pos + Vec2(self.size / 2, self.size / 2)

    def move(self, direction: Vec2, dt: float, island_rect: pygame.Rect) -> None:
        if direction.length_squared() > 0:
            direction = direction.normalize()
        self.pos += direction * settings.PLAYER_SPEED * dt
        self.pos.x = max(island_rect.left, min(self.pos.x, island_rect.right - self.size))
        self.pos.y = max(island_rect.top, min(self.pos.y, island_rect.bottom - self.size))

    def update_survival(self, dt: float, in_house: bool = False) -> None:
        if not in_house:
            self.hunger = max(0.0, self.hunger - settings.HUNGER_DRAIN_PER_SECOND * dt)

        if self.hunger <= 0:
            self.health = max(0.0, self.health - settings.STARVATION_DAMAGE_PER_SECOND * dt)
        elif in_house:
            self.health = min(settings.MAX_HEALTH, self.health + settings.HOUSE_HEAL_PER_SECOND * dt)
        elif self.hunger > 60 and self.health < settings.MAX_HEALTH:
            self.health = min(settings.MAX_HEALTH, self.health + settings.HEAL_WHEN_FED_PER_SECOND * dt)

    def take_damage(self, amount: int) -> None:
        self.health = max(0.0, self.health - amount)

    def add_items(self, reward: dict[str, int]) -> None:
        for item_name, count in reward.items():
            self.inventory[item_name] = self.inventory.get(item_name, 0) + count

    def gather_power(self) -> int:
        return settings.STONE_AXE_GATHER_POWER if self.inventory.get("stone_axe", 0) > 0 else 1

    def attack_damage(self) -> int:
        damage = settings.PLAYER_ATTACK_DAMAGE
        if self.inventory.get("stone_axe", 0) > 0:
            damage += settings.STONE_AXE_ATTACK_BONUS
        return damage

    def craft_stone_axe(self) -> str:
        if self.inventory.get("stone_axe", 0) > 0:
            return "You already have a stone axe."

        if self.inventory.get("wood", 0) < 3 or self.inventory.get("stone", 0) < 2:
            return "Need 3 wood and 2 stone to craft a stone axe."

        self.inventory["wood"] -= 3
        self.inventory["stone"] -= 2
        self.inventory["stone_axe"] = 1
        self.stone_axe_kills = 0
        return "You crafted a stone axe."

    def craft_torch(self) -> str:
        if self.inventory.get("torch", 0) > 0:
            return "You already have a torch."

        if self.inventory.get("oil", 0) < 3 or self.inventory.get("wood", 0) < 2:
            return "Need 3 oil and 2 wood to craft a torch."

        self.inventory["oil"] -= 3
        self.inventory["wood"] -= 2
        self.inventory["torch"] = 1
        return "You crafted a torch. Roast meat with R."

    def cook_meat(self) -> str:
        if self.inventory.get("torch", 0) <= 0:
            return "Need a torch to roast meat."

        if self.inventory.get("meat", 0) <= 0:
            return "No raw meat to roast."

        self.inventory["meat"] -= 1
        self.inventory["cooked_meat"] += 1
        return "You roasted meat."

    def register_animal_kill(self) -> str | None:
        if self.inventory.get("stone_axe", 0) <= 0:
            return None

        self.stone_axe_kills += 1
        remaining_kills = settings.STONE_AXE_BREAK_KILLS - self.stone_axe_kills
        if remaining_kills <= 0:
            self.inventory["stone_axe"] = 0
            self.stone_axe_kills = 0
            return "Your stone axe broke after 20 kills."

        return f"Stone axe durability: {remaining_kills} kills left."

    def eat(self) -> str:
        if self.inventory.get("cooked_meat", 0) > 0:
            self.inventory["cooked_meat"] -= 1
            self.hunger = min(settings.MAX_HUNGER, self.hunger + 45)
            self.health = settings.MAX_HEALTH
            return "You ate cooked meat and fully recovered."

        if self.inventory.get("meat", 0) > 0:
            self.inventory["meat"] -= 1
            self.hunger = min(settings.MAX_HUNGER, self.hunger + 30)
            self.health = min(settings.MAX_HEALTH, self.health + 12)
            return "You ate meat."

        if self.inventory.get("berry", 0) > 0:
            self.inventory["berry"] -= 1
            self.hunger = min(settings.MAX_HUNGER, self.hunger + 16)
            self.health = min(settings.MAX_HEALTH, self.health + 4)
            return "You ate berries."

        return "No food in inventory."
