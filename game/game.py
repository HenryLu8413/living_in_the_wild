from __future__ import annotations

import pygame

from game import settings
from game.entities import Vec2
from game.world import World


class SurvivalGame:
    ACTION_SCANCODES = {
        "eat": 8,
        "craft": 9,
        "cook": 21,
    }
    MOVEMENT_KEYS = {
        pygame.K_w: (0, -1),
        pygame.K_UP: (0, -1),
        pygame.K_s: (0, 1),
        pygame.K_DOWN: (0, 1),
        pygame.K_a: (-1, 0),
        pygame.K_LEFT: (-1, 0),
        pygame.K_d: (1, 0),
        pygame.K_RIGHT: (1, 0),
    }

    def __init__(self) -> None:
        pygame.init()
        if hasattr(pygame.key, "stop_text_input"):
            pygame.key.stop_text_input()
        pygame.display.set_caption(settings.TITLE)
        self.window_size = self._compute_window_size()
        self.screen = pygame.display.set_mode(self.window_size)
        self.canvas = pygame.Surface((settings.VIRTUAL_WIDTH, settings.VIRTUAL_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 10)
        self.big_font = pygame.font.SysFont("consolas", 16, bold=True)
        self.world = World()
        self.running = True
        self.held_movement: dict[int, bool] = {key: False for key in self.MOVEMENT_KEYS}
        self.held_actions = {name: False for name in self.ACTION_SCANCODES}

    def _compute_window_size(self) -> tuple[int, int]:
        display_info = pygame.display.Info()
        max_width = min(settings.SCREEN_WIDTH, max(settings.VIRTUAL_WIDTH, display_info.current_w - 80))
        max_height = min(settings.SCREEN_HEIGHT, max(settings.VIRTUAL_HEIGHT, display_info.current_h - 120))
        scale = max(1, min(max_width // settings.VIRTUAL_WIDTH, max_height // settings.VIRTUAL_HEIGHT))
        return (settings.VIRTUAL_WIDTH * scale, settings.VIRTUAL_HEIGHT * scale)

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._render()

        pygame.quit()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.WINDOWFOCUSLOST:
                self._clear_movement()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.world.interact()
                elif event.key in self.MOVEMENT_KEYS:
                    self.held_movement[event.key] = True
            elif event.type == pygame.KEYUP and event.key in self.MOVEMENT_KEYS:
                self.held_movement[event.key] = False

    def _update(self, dt: float) -> None:
        self._update_action_inputs()
        direction = Vec2()
        for key, vector in self.MOVEMENT_KEYS.items():
            if self.held_movement[key]:
                direction.x += vector[0]
                direction.y += vector[1]
        self.world.move_player(direction, dt)
        self.world.update(dt)

    def _update_action_inputs(self) -> None:
        keys = pygame.key.get_pressed()
        action_states = {
            "eat": bool(keys[pygame.K_e]),
            "craft": bool(keys[pygame.K_f]),
            "cook": bool(keys[pygame.K_r]),
        }

        if action_states["eat"] and not self.held_actions["eat"]:
            self.world.eat_food()
        if action_states["craft"] and not self.held_actions["craft"]:
            self.world.craft_stone_axe()
        if action_states["cook"] and not self.held_actions["cook"]:
            self.world.cook_food()

        self.held_actions.update(action_states)

    def _clear_movement(self) -> None:
        for key in self.held_movement:
            self.held_movement[key] = False
        for action in self.held_actions:
            self.held_actions[action] = False

    def _render(self) -> None:
        self.canvas.fill(settings.BACKGROUND_WATER)
        if self.world.scene == "world_map":
            self._draw_world_map()
        else:
            self._draw_island()
            self._draw_resources()
            self._draw_animals()
            self._draw_player()
        self._draw_ui()
        self._draw_lighting()

        scaled = pygame.transform.scale(self.canvas, self.window_size)
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def _draw_island(self) -> None:
        island = self.world.island_rect
        pygame.draw.rect(self.canvas, settings.BACKGROUND_SAND, island.inflate(12, 12), border_radius=10)
        pygame.draw.rect(self.canvas, settings.BACKGROUND_GRASS, island, border_radius=8)

        dock = self.world.dock_rect
        pier = pygame.Rect(dock.x, dock.y + 3, dock.width, dock.height - 3)
        pygame.draw.rect(self.canvas, settings.BROWN, pier, border_radius=2)
        for offset in (3, dock.width - 7):
            post = pygame.Rect(dock.x + offset, dock.bottom - 5, 3, 5)
            pygame.draw.rect(self.canvas, (86, 60, 34), post)

        house = self.world.house_rect
        pygame.draw.rect(self.canvas, (152, 104, 66), house, border_radius=4)
        roof = [(house.left - 2, house.top + 4), (house.centerx, house.top - 10), (house.right + 2, house.top + 4)]
        pygame.draw.polygon(self.canvas, (126, 52, 42), roof)
        door = pygame.Rect(house.centerx - 4, house.bottom - 11, 8, 11)
        window = pygame.Rect(house.left + 6, house.top + 8, 7, 6)
        pygame.draw.rect(self.canvas, (82, 54, 30), door)
        pygame.draw.rect(self.canvas, (212, 224, 188), window)

    def _draw_player(self) -> None:
        rect = self.world.player.rect
        pygame.draw.rect(self.canvas, (235, 214, 178), rect)
        pygame.draw.rect(self.canvas, (45, 85, 160), rect.inflate(-4, -2))

    def _draw_world_map(self) -> None:
        for index, island in enumerate(self.world.world_map_island_markers):
            color = settings.BACKGROUND_GRASS if index == self.world.current_island_index else (84, 154, 84)
            pygame.draw.ellipse(self.canvas, settings.BACKGROUND_SAND, island.inflate(14, 10))
            pygame.draw.ellipse(self.canvas, color, island)

            dock = self.world.world_map_docks[index]
            pygame.draw.rect(self.canvas, settings.BROWN, dock, border_radius=2)

        boat_center = (int(self.world.boat_pos.x), int(self.world.boat_pos.y))
        boat = [
            (boat_center[0] - 7, boat_center[1] + 4),
            (boat_center[0] + 7, boat_center[1] + 4),
            (boat_center[0] + 4, boat_center[1] + 8),
            (boat_center[0] - 4, boat_center[1] + 8),
        ]
        sail = [
            (boat_center[0], boat_center[1] - 8),
            (boat_center[0], boat_center[1] + 3),
            (boat_center[0] + 6, boat_center[1] - 2),
        ]
        pygame.draw.polygon(self.canvas, settings.BROWN, boat)
        pygame.draw.line(self.canvas, settings.BLACK, (boat_center[0], boat_center[1] - 8), (boat_center[0], boat_center[1] + 4), 1)
        pygame.draw.polygon(self.canvas, settings.WHITE, sail)

    def _draw_resources(self) -> None:
        for resource in self.world.resources:
            pygame.draw.rect(self.canvas, resource.color, resource.rect)
            if resource.kind == "tree":
                trunk = pygame.Rect(resource.rect.centerx - 2, resource.rect.bottom - 5, 4, 5)
                pygame.draw.rect(self.canvas, settings.BROWN, trunk)
            elif resource.kind == "flower":
                center = resource.rect.center
                pygame.draw.line(self.canvas, settings.GREEN, center, (center[0], center[1] + 4))

    def _draw_animals(self) -> None:
        for animal in self.world.animals:
            pygame.draw.rect(self.canvas, animal.color, animal.rect)
            eye = pygame.Rect(animal.rect.x + 2, animal.rect.y + 3, 2, 2)
            pygame.draw.rect(self.canvas, settings.BLACK, eye)

    def _draw_ui(self) -> None:
        self._draw_bar(8, 8, 72, 8, self.world.player.health / settings.MAX_HEALTH, settings.RED, "HP")
        self._draw_bar(8, 20, 72, 8, self.world.player.hunger / settings.MAX_HUNGER, settings.YELLOW, "HUNGER")

        time_text = self.font.render(self.world.time_label(), True, settings.WHITE)
        self.canvas.blit(time_text, (150, 8))

        inventory = self.world.player.inventory
        inventory_text = " ".join(
            [
                f"wood:{inventory['wood']}",
                f"stone:{inventory['stone']}",
                f"fiber:{inventory['fiber']}",
                f"flower:{inventory['flower']}",
                f"oil:{inventory['oil']}",
                f"berry:{inventory['berry']}",
                f"meat:{inventory['meat']}",
                f"cooked:{inventory['cooked_meat']}",
                f"axe:{inventory['stone_axe']}",
                f"torch:{inventory['torch']}",
            ]
        )
        inventory_surface = self.font.render(inventory_text, True, settings.WHITE)
        self.canvas.blit(inventory_surface, (8, 142))

        if self.world.scene == "world_map":
            controls_text = self.font.render("Arrows/WASD sail  SPACE land at dock", True, settings.WHITE)
        else:
            controls_text = self.font.render("SPACE interact  F craft  R roast  E eat", True, settings.WHITE)
        self.canvas.blit(controls_text, (8, 118))

        if inventory["stone_axe"] > 0:
            axe_left = settings.STONE_AXE_BREAK_KILLS - self.world.player.stone_axe_kills
            axe_text = self.font.render(f"axe durability:{axe_left} kills", True, settings.WHITE)
            self.canvas.blit(axe_text, (8, 106))

        if self.world.player_in_house():
            house_text = self.font.render("In house: hunger paused, hp regenerates", True, settings.WHITE)
            self.canvas.blit(house_text, (8, 94))

        if self.world.message_timer > 0:
            message_surface = self.font.render(self.world.message, True, settings.WHITE)
            self.canvas.blit(message_surface, (8, 130))

        if self.world.game_over:
            overlay = pygame.Surface((160, 36), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.canvas.blit(overlay, (40, 58))
            game_over = self.big_font.render("GAME OVER", True, settings.WHITE)
            self.canvas.blit(game_over, (80, 68))

    def _draw_bar(self, x: int, y: int, width: int, height: int, ratio: float, color: tuple[int, int, int], label: str) -> None:
        ratio = max(0.0, min(1.0, ratio))
        pygame.draw.rect(self.canvas, settings.BLACK, (x, y, width, height))
        pygame.draw.rect(self.canvas, color, (x + 1, y + 1, int((width - 2) * ratio), height - 2))
        label_surface = self.font.render(label, True, settings.WHITE)
        self.canvas.blit(label_surface, (x + width + 4, y - 1))

    def _draw_lighting(self) -> None:
        light = self.world.light_level()
        darkness = int((1.0 - light) * 140)
        if darkness <= 0:
            return
        overlay = pygame.Surface((settings.VIRTUAL_WIDTH, settings.VIRTUAL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*settings.NIGHT_TINT, darkness))
        self.canvas.blit(overlay, (0, 0))
