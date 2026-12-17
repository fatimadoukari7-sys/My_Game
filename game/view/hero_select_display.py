import math
import pygame

from game.model.hero_selector import HERO_STATS


class _FallbackSelector:
    """حالة احتياطية إذا لم يُمرَّر كائن selector."""

    def __init__(self) -> None:
        self.active = True
        self.current_index = 0
        self.selected_hero = None


class HeroSelectDisplay:
    """شاشة اختيار البطل بتبديل تلقائي كل 5 ثوانٍ، دوران، حجم أكبر، وإحصائيات متحركة."""

    CYCLE_SECONDS = 5.0

    def __init__(
        self,
        screen: pygame.Surface | int = 800,
        selector: object | None = None,
        hero_images: object | None = None,
        play_button: object | None = None,
        space_bg: pygame.Surface | None = None,
        *args,
        **kwargs,
    ) -> None:
        if isinstance(screen, pygame.Surface):
            self.screen: pygame.Surface | None = screen
            self.width = screen.get_width()
            self.height = screen.get_height()
        else:
            self.screen = None
            self.width = int(screen)
            self.height = int(selector) if isinstance(selector, int) else 600

        self.selector = selector if selector is not None else _FallbackSelector()
        if not hasattr(self.selector, "active"):
            self.selector.active = True
        if not hasattr(self.selector, "current_index"):
            self.selector.current_index = 0
        if not hasattr(self.selector, "selected_hero"):
            self.selector.selected_hero = None

        self.hero_images = hero_images
        self.play_button = play_button
        self.space_bg = space_bg

        self.active_index = int(getattr(self.selector, "current_index", 0) or 0)
        self.elapsed_in_slot = 0.0
        self.total_time = 0.0
        self.select_button_rect = pygame.Rect(0, 0, 220, 48)

        if not pygame.font.get_init():
            pygame.font.init()
        self.font_title = pygame.font.SysFont("arial", 32, bold=True)
        self.font_label = pygame.font.SysFont("arial", 20, bold=True)
        self.font_stat = pygame.font.SysFont("arial", 16)

        self.heroes: list[dict] = self._build_heroes_from_sources(hero_images, selector)

    def _extract_sprite(self, candidate: object) -> pygame.Surface | None:
        if isinstance(candidate, pygame.Surface):
            return candidate
        if isinstance(candidate, dict):
            for key in ("stop", "idle", "default", "stand", "image", "sprite", "right", "left"):
                val = candidate.get(key)
                if isinstance(val, pygame.Surface):
                    return val
            for val in candidate.values():
                if isinstance(val, pygame.Surface):
                    return val
        if isinstance(candidate, (list, tuple)):
            for item in candidate:
                surf = self._extract_sprite(item)
                if surf is not None:
                    return surf
        if candidate is not None:
            for attr in ("stop", "idle", "default", "image", "sprite"):
                val = getattr(candidate, attr, None)
                if isinstance(val, pygame.Surface):
                    return val
        return None

    def _build_heroes_from_sources(self, hero_images: object, selector: object) -> list[dict]:
        names = getattr(selector, "names", ())
        if names and hero_images is not None:
            labels = getattr(hero_images, "labels", {})
            previews = getattr(hero_images, "previews", {})
            return [
                {
                    "id": name,
                    "name": labels.get(name, str(name).capitalize()),
                    "sprite": previews.get(name),
                    "stats": HERO_STATS.get(
                        name, {"speed": 80, "power": 80, "agility": 80}
                    ),
                }
                for name in names
            ]

        collected: list[dict] = []

        # محاولة قراءة قائمة أبطال من selector إن وُجدت
        sel_heroes = getattr(selector, "heroes", None) or getattr(selector, "choices", None)
        if isinstance(sel_heroes, (list, tuple)) and len(sel_heroes) > 0:
            for idx, item in enumerate(sel_heroes):
                if isinstance(item, dict):
                    name = str(item.get("name") or item.get("id") or f"Hero {idx + 1}")
                    stats = item.get("stats") or {"HP": 85, "Speed": 80, "Firepower": 78}
                    sprite = self._extract_sprite(item.get("sprite") or item.get("images") or item)
                    collected.append({"id": item.get("id", name), "name": name, "sprite": sprite, "stats": stats})
                else:
                    name = str(getattr(item, "name", None) or getattr(item, "id", None) or item or f"Hero {idx + 1}")
                    collected.append(
                        {
                            "id": name,
                            "name": name,
                            "sprite": self._extract_sprite(item),
                            "stats": {"HP": 85, "Speed": 80, "Firepower": 78},
                        }
                    )

        # محاولة استخراج الصور من hero_images
        if hero_images is not None:
            raw_map = None
            for attr in ("images", "hero_sets", "sets", "by_hero", "sprites", "_images"):
                val = getattr(hero_images, attr, None)
                if isinstance(val, dict) and val:
                    raw_map = val
                    break
            if raw_map is None and isinstance(hero_images, dict):
                raw_map = hero_images

            if raw_map:
                if collected:
                    for idx, h in enumerate(collected):
                        if h["sprite"] is None:
                            key_match = raw_map.get(h["id"]) or raw_map.get(h["name"])
                            if key_match is None and idx < len(list(raw_map.values())):
                                key_match = list(raw_map.values())[idx]
                            h["sprite"] = self._extract_sprite(key_match)
                else:
                    for idx, (k, v) in enumerate(raw_map.items()):
                        sprite = self._extract_sprite(v)
                        collected.append(
                            {
                                "id": str(k),
                                "name": str(k).capitalize(),
                                "sprite": sprite,
                                "stats": {
                                    "HP": 85 if idx == 0 else 75,
                                    "Speed": 80 if idx == 0 else 92,
                                    "Firepower": 76 if idx == 0 else 88,
                                },
                            }
                        )

        if not collected:
            collected = [
                {
                    "id": "hero_1",
                    "name": "Hero 1",
                    "sprite": None,
                    "stats": {"HP": 85, "Speed": 80, "Firepower": 75},
                },
                {
                    "id": "hero_2",
                    "name": "Hero 2",
                    "sprite": None,
                    "stats": {"HP": 75, "Speed": 90, "Firepower": 88},
                },
            ]

        return collected

    def _load_space_bg(self, surface: pygame.Surface) -> pygame.Surface | None:
        if self.space_bg is not None:
            return self.space_bg
        for path in (
            "resources/images/backgrounds/space.jpg",
            "resources/images/backgrounds/space.png",
        ):
            try:
                self.space_bg = pygame.image.load(path).convert()
                return self.space_bg
            except (pygame.error, FileNotFoundError):
                continue
        return None

    def reset(self) -> None:
        self.active_index = 0
        self.elapsed_in_slot = 0.0
        self.total_time = 0.0
        if hasattr(self.selector, "index"):
            self.selector.index = 0
        if hasattr(self.selector, "elapsed_in_slot"):
            self.selector.elapsed_in_slot = 0.0

    def update(self, dt: float = 1.0 / 60.0) -> None:
        if not getattr(self.selector, "active", True):
            return
        self.total_time += dt
        self.selector.update(dt)
        self.active_index = int(getattr(self.selector, "index", 0))
        self.elapsed_in_slot = float(
            getattr(self.selector, "elapsed_in_slot", self.elapsed_in_slot)
        )

    def get_selected_hero(self) -> dict | None:
        if not self.heroes:
            return None
        return self.heroes[self.active_index]

    def _confirm_selection(self) -> dict | None:
        chosen = self.get_selected_hero()
        if chosen is not None:
            self.selector.confirm()
        return chosen

    def handle_event(self, event: pygame.event.Event) -> dict | None:
        if not getattr(self.selector, "active", True):
            return getattr(self.selector, "selected_hero", None)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.select_button_rect.collidepoint(event.pos):
                return self._confirm_selection()
            if self.play_button is not None and hasattr(self.play_button, "rect"):
                if self.play_button.rect.collidepoint(event.pos):
                    return self._confirm_selection()
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return self._confirm_selection()
        return None

    def draw(self, surface: pygame.Surface | None = None) -> None:
        if not getattr(self.selector, "active", True):
            return
        target = surface if surface is not None else self.screen
        if target is None:
            target = pygame.display.get_surface()
        if target is None:
            return

        self.width, self.height = target.get_size()

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((8, 12, 26, 105))
        target.blit(overlay, (0, 0))

        if not self.heroes:
            return

        self.active_index = int(getattr(self.selector, "index", self.active_index))
        self.active_index %= len(self.heroes)
        hero = self.heroes[self.active_index]
        hero_name = hero.get("name", f"Hero {self.active_index + 1}")
        base_sprite: pygame.Surface | None = hero.get("sprite")
        stats: dict = hero.get("stats", {"HP": 80, "Speed": 75, "Firepower": 85})

        # عنوان وشريط عداد الـ 5 ثوانٍ
        title_surf = self.font_title.render("Select your hero", True, (255, 255, 255))
        target.blit(title_surf, title_surf.get_rect(center=(self.width // 2, 45)))

        progress = min(1.0, self.elapsed_in_slot / self.CYCLE_SECONDS)
        bar_w = 240
        bar_rect = pygame.Rect((self.width - bar_w) // 2, 82, bar_w, 8)
        pygame.draw.rect(target, (45, 55, 80), bar_rect, border_radius=4)
        pygame.draw.rect(
            target,
            (88, 196, 255),
            pygame.Rect(bar_rect.x, bar_rect.y, int(bar_w * (1.0 - progress)), bar_rect.height),
            border_radius=4,
        )

        # 2. البطل بحجم أكبر من حجم اللعب + دوران حول نفسه
        center_x = self.width // 2 - 110
        center_y = self.height // 2 - 15
        poses = ("stop", "right", "up", "left")
        pose_index = int(self.total_time / 0.55) % len(poses)
        pose = poses[pose_index]
        hero_sets = getattr(self.hero_images, "sets", {})
        pose_set = hero_sets.get(hero.get("id"), {})
        base_sprite = pose_set.get(pose, base_sprite)
        center_x += (0, 24, 0, -24)[pose_index]
        if base_sprite is not None:
            scale_factor = 1.8
            w = max(1, int(base_sprite.get_width() * scale_factor))
            h = max(1, int(base_sprite.get_height() * scale_factor))
            scaled = pygame.transform.smoothscale(base_sprite, (w, h))
            target.blit(scaled, scaled.get_rect(center=(center_x, center_y)))
        else:
            pygame.draw.circle(target, (90, 180, 255), (center_x, center_y), 70, width=4)

        # 3. إحصائيات وقدرات البطل بأنيميشن
        stats_x = self.width // 2 + 45
        stats_y = self.height // 2 - 85
        panel_rect = pygame.Rect(stats_x - 15, stats_y - 15, 290, 210)
        pygame.draw.rect(target, (18, 24, 44), panel_rect, border_radius=12)
        pygame.draw.rect(target, (90, 140, 220), panel_rect, width=2, border_radius=12)

        display_stats = [
            (key, value)
            for key, value in stats.items()
            if isinstance(value, (int, float))
        ]
        for idx, (stat_name, stat_val) in enumerate(display_stats):
            row_y = stats_y + idx * 62
            lbl = self.font_stat.render(f"{stat_name}", True, (220, 235, 255))
            target.blit(lbl, (stats_x, row_y))

            anim_wave = 0.85 + 0.15 * math.sin(self.total_time * 5.0 + idx)
            clamped = max(0, min(100, int(stat_val)))
            animated_pct = max(0.0, min(1.0, (clamped / 100.0) * anim_wave))

            s_rect = pygame.Rect(stats_x, row_y + 24, 240, 14)
            pygame.draw.rect(target, (40, 50, 75), s_rect, border_radius=6)
            pygame.draw.rect(
                target,
                (255, 175, 65),
                pygame.Rect(s_rect.x, s_rect.y, int(s_rect.width * animated_pct), s_rect.height),
                border_radius=6,
            )

        # 4. زر اختيار البطل أسفل البطل
        self.select_button_rect = pygame.Rect(center_x - 150, self.height - 100, 300, 54)
        hover = self.select_button_rect.collidepoint(pygame.mouse.get_pos())
        btn_color = (235, 105, 105) if hero["id"] == "keroro" else (92, 155, 235)
        if hover:
            btn_color = tuple(min(255, component + 18) for component in btn_color)
        pygame.draw.rect(target, btn_color, self.select_button_rect, border_radius=10)
        pygame.draw.rect(target, (255, 255, 255), self.select_button_rect, width=2, border_radius=10)

        btn_text = self.font_label.render(
            f"Select Hero: {hero_name}", True, (255, 255, 255)
        )
        target.blit(btn_text, btn_text.get_rect(center=self.select_button_rect.center))