from ursina import *
import math
import random


class HighwayAdventure(Entity):
    COURSES = [
        {
            "name": "Sunset City",
            "sky": (230, 145, 105),
            "ground": (65, 88, 78),
            "road": (43, 45, 54),
            "edge": (235, 235, 220),
            "marker": (255, 220, 105),
            "bend": 1.4,
            "wave": 330,
            "theme": "city",
            "night": False,
        },
        {
            "name": "Redstone Desert",
            "sky": (239, 171, 104),
            "ground": (190, 139, 81),
            "road": (82, 64, 54),
            "edge": (245, 220, 180),
            "marker": (255, 205, 110),
            "bend": 2.7,
            "wave": 280,
            "theme": "desert",
            "night": False,
        },
        {
            "name": "Emerald Jungle",
            "sky": (127, 190, 174),
            "ground": (38, 103, 61),
            "road": (42, 48, 47),
            "edge": (220, 235, 200),
            "marker": (255, 225, 110),
            "bend": 3.1,
            "wave": 260,
            "theme": "jungle",
            "night": False,
        },
        {
            "name": "Midnight Neon",
            "sky": (12, 17, 48),
            "ground": (20, 35, 48),
            "road": (30, 32, 54),
            "edge": (45, 230, 240),
            "marker": (255, 50, 210),
            "bend": 2.0,
            "wave": 310,
            "theme": "night",
            "night": True,
        },
    ]

    ROAD_LENGTH = 12
    ROAD_COUNT = 100
    ROAD_SPAN = ROAD_LENGTH * ROAD_COUNT
    LANES = (-3.5, 0, 3.5)

    def __init__(self):
        super().__init__()

        window.title = "Highway Adventure"
        window.fps_counter.enabled = True
        window.color = color.rgb(*self.COURSES[0]["sky"])

        self.rng = random.Random()
        self.course_index = 0
        self.level = 1
        self.distance = 0.0
        self.player_offset = 0.0
        self.speed = 0.0
        self.nitro = 100.0
        self.time_left = 105.0
        self.orbs = 0
        self.lives = 3
        self.invulnerable = 0.0

        self.started = False
        self.paused = False
        self.game_over = False
        self.reset_was_pressed = False
        self.course_was_pressed = False
        self.pause_was_pressed = False

        self.road_segments = []
        self.markers = []
        self.scenery = []
        self.traffic = []
        self.pickups = []

        self.make_world()
        self.make_road()
        self.make_scenery()
        self.car = self.make_player_car()
        self.make_traffic()
        self.make_pickups()
        self.make_ui()
        self.set_camera()
        self.update_hud()

    @property
    def course(self):
        return self.COURSES[self.course_index]

    @property
    def finish_distance(self):
        return 1800 + self.level * 350

    @property
    def orb_goal(self):
        return 8 + self.level * 2

    def road_center(self, progress):
        wave = self.course["wave"]
        bend = self.course["bend"] * (0.85 + self.level * 0.15)
        return (
            bend * math.sin(progress / wave)
            + bend * 0.25 * math.sin(progress / (wave * 0.52))
        )

    def road_heading(self, progress):
        # The road's local forward direction follows its changing center.
        ahead = self.road_center(progress + 2)
        behind = self.road_center(progress - 2)
        return math.degrees(math.atan2(ahead - behind, 4))

    def make_world(self):
        self.sky = Sky()
        self.sky.color = color.rgb(*self.course["sky"])

        self.sun = DirectionalLight()
        self.sun.look_at(Vec3(1, -2, -1))
        self.ambient = AmbientLight()

        self.ground = Entity(
            model="plane",
            scale=2500,
            position=(0, -0.08, 300),
            texture="white_cube",
            texture_scale=(250, 250),
            color=color.rgb(*self.course["ground"]),
        )
        self.set_lighting()

    def set_lighting(self):
        if self.course["night"]:
            self.ambient.color = color.rgba(50, 60, 115, 255)
            self.sun.color = color.rgb(100, 110, 180)
        else:
            self.ambient.color = color.rgba(155, 165, 185, 255)
            self.sun.color = color.white

    def make_road(self):
        for i in range(self.ROAD_COUNT):
            segment = Entity(position=(0, 0, i * self.ROAD_LENGTH))
            segment.surface = Entity(
                parent=segment,
                model="cube",
                scale=(12, 0.12, self.ROAD_LENGTH + 0.15),
                color=color.rgb(*self.course["road"]),
            )

            for side in (-1, 1):
                Entity(
                    parent=segment,
                    model="cube",
                    position=(side * 6.12, 0.08, 0),
                    scale=(0.22, 0.08, self.ROAD_LENGTH + 0.15),
                    color=color.rgb(*self.course["edge"]),
                )

            self.road_segments.append(segment)

        for i in range(360):
            marker = Entity(
                model="cube",
                position=(0, 0.09, i * 4),
                scale=(0.14, 0.04, 1.8),
                color=color.rgb(*self.course["marker"]),
            )
            self.markers.append(marker)

    def make_scenery_item(self, side, z):
        item = Entity(position=(0, 0, z))
        item.road_side = side
        theme = self.course["theme"]

        if theme == "city":
            height = self.rng.uniform(9, 26)
            building_color = self.rng.choice((
                color.rgb(55, 65, 91),
                color.rgb(87, 70, 83),
                color.rgb(70, 86, 92),
            ))
            Entity(
                parent=item,
                model="cube",
                position=(0, height / 2, 0),
                scale=(self.rng.uniform(4, 8), height, 5),
                color=building_color,
            )
            for floor in range(int(height / 3)):
                for window_side in (-1, 1):
                    Entity(
                        parent=item,
                        model="cube",
                        position=(window_side * 1.4, 1.3 + floor * 3, -2.54),
                        scale=(0.8, 1.0, 0.05),
                        color=color.rgb(255, 205, 105),
                    )

        elif theme == "desert":
            if self.rng.random() < 0.55:
                Entity(
                    parent=item,
                    model="sphere",
                    position=(0, 1.2, 0),
                    scale=(
                        self.rng.uniform(2, 5),
                        self.rng.uniform(1.5, 3),
                        3,
                    ),
                    color=color.rgb(124, 104, 91),
                )
            else:
                green = color.rgb(45, 132, 74)
                Entity(
                    parent=item, model="cube", y=2.3,
                    scale=(0.7, 4.6, 0.7), color=green,
                )
                for arm in (-1, 1):
                    Entity(
                        parent=item,
                        model="cube",
                        position=(arm * 0.8, 2.4, 0),
                        scale=(1.4, 0.4, 0.4),
                        color=green,
                    )
                    Entity(
                        parent=item,
                        model="cube",
                        position=(arm * 1.4, 3.0, 0),
                        scale=(0.4, 1.2, 0.4),
                        color=green,
                    )

        elif theme == "jungle":
            height = self.rng.uniform(8, 15)
            Entity(
                parent=item,
                model="cube",
                y=height / 2,
                scale=(0.7, height, 0.7),
                color=color.rgb(95, 64, 39),
            )
            for tier in range(3):
                Entity(
                    parent=item,
                    model="sphere",
                    position=(0, height * 0.65 + tier * 1.5, 0),
                    scale=(5 - tier * 0.8, 3.6, 5 - tier * 0.8),
                    color=self.rng.choice((
                        color.rgb(26, 96, 48),
                        color.rgb(38, 125, 55),
                        color.rgb(47, 143, 68),
                    )),
                )
            for side_leaf in (-1, 1):
                Entity(
                    parent=item,
                    model="cube",
                    position=(side_leaf * 2.2, height * 0.6, 0),
                    rotation_z=side_leaf * 25,
                    scale=(3, 0.22, 0.45),
                    color=color.rgb(40, 145, 73),
                )

        else:
            height = self.rng.uniform(10, 24)
            Entity(
                parent=item,
                model="cube",
                y=height / 2,
                scale=(5, height, 5),
                color=color.rgb(31, 39, 78),
            )
            for floor in range(int(height / 3)):
                Entity(
                    parent=item,
                    model="cube",
                    position=(0, 1.4 + floor * 3, -2.54),
                    scale=(1.3, 0.8, 0.05),
                    color=self.rng.choice((
                        color.rgb(30, 220, 255),
                        color.rgb(255, 45, 210),
                        color.rgb(255, 215, 65),
                    )),
                )

        return item

    def make_scenery(self):
        for _ in range(100):
            side = self.rng.choice((-1, 1)) * self.rng.uniform(14, 60)
            z = self.rng.uniform(-80, 1050)
            self.scenery.append(self.make_scenery_item(side, z))

    def make_player_car(self):
        car = Entity(position=(0, 0.05, 0))
        Entity(
            parent=car, model="cube", position=(0, 0.65, 0),
            scale=(1.9, 0.5, 3.8), color=color.rgb(235, 42, 58),
        )
        Entity(
            parent=car, model="cube", position=(0, 0.95, -0.2),
            scale=(1.5, 0.58, 1.8), color=color.rgb(70, 150, 180),
        )
        Entity(
            parent=car, model="cube", position=(0, 0.9, 1.0),
            scale=(1.7, 0.25, 1.3), color=color.rgb(190, 25, 35),
        )

        for side in (-1, 1):
            for z in (-1.25, 1.25):
                Entity(
                    parent=car, model="sphere",
                    position=(side * 0.96, 0.4, z),
                    scale=(0.37, 0.37, 0.25),
                    color=color.rgb(22, 24, 28),
                )
            Entity(
                parent=car, model="cube",
                position=(side * 0.63, 0.75, 1.96),
                scale=(0.35, 0.14, 0.06),
                color=color.rgb(255, 245, 190),
            )
        return car

    def make_traffic_car(self, lane, z, paint):
        car = Entity(position=(0, 0, z))
        car.lane = lane
        car.cruise_speed = self.rng.uniform(18, 45)
        Entity(
            parent=car, model="cube", y=0.72,
            scale=(1.8, 0.65, 3.4), color=paint,
        )
        Entity(
            parent=car, model="cube", position=(0, 1.08, -0.25),
            scale=(1.48, 0.45, 1.65), color=color.rgb(65, 120, 145),
        )
        for side in (-1, 1):
            for wz in (-1.05, 1.05):
                Entity(
                    parent=car, model="sphere",
                    position=(side * 0.92, 0.4, wz),
                    scale=(0.34, 0.34, 0.23),
                    color=color.rgb(22, 24, 28),
                )
        return car

    def make_traffic(self):
        paints = (
            color.rgb(38, 92, 181),
            color.rgb(225, 219, 198),
            color.rgb(40, 145, 100),
            color.rgb(221, 130, 34),
            color.rgb(128, 75, 164),
        )
        for i in range(9):
            self.traffic.append(self.make_traffic_car(
                self.rng.choice(self.LANES),
                65 + i * 85,
                self.rng.choice(paints),
            ))

    def make_pickup(self, kind, lane, z):
        pickup = Entity(position=(0, 1.25, z))
        pickup.kind = kind
        pickup.lane = lane
        if kind == "orb":
            pickup.model = "sphere"
            pickup.scale = 0.8
            pickup.color = color.rgb(40, 230, 255)
        else:
            pickup.model = "cube"
            pickup.scale = (0.85, 0.35, 1.5)
            pickup.color = color.rgb(255, 155, 25)
        self.pickups.append(pickup)

    def make_pickups(self):
        for row in range(55):
            z = 40 + row * 48
            lane = self.rng.choice(self.LANES)
            self.make_pickup("orb", lane, z)
            if row % 3 == 1:
                other = self.rng.choice([x for x in self.LANES if x != lane])
                self.make_pickup("boost", other, z + 20)

    def make_ui(self):
        self.hud = Text(
            position=(-0.86, 0.45),
            scale=0.9,
            background=True,
            color=color.white,
        )
        self.controls = Text(
            text=(
                "W/↑ drive   S/↓/SPACE brake   A/D or ←/→ steer   "
                "SHIFT boost   P pause   C course   R restart"
            ),
            position=(-0.86, -0.46),
            scale=0.62,
            background=True,
        )
        self.title = Text(
            text="HIGHWAY ADVENTURE\nPress ENTER to race",
            origin=(0, 0),
            position=(0, 0.16),
            scale=2.2,
            background=True,
        )
        self.pause_label = Text(
            text="PAUSED\nPress P to resume",
            origin=(0, 0),
            position=(0, 0.12),
            scale=2,
            background=True,
            enabled=False,
        )
        self.message = Text(
            text="",
            origin=(0, 0),
            position=(0, 0.12),
            scale=2,
            background=True,
            enabled=False,
        )

    def set_camera(self):
        camera.position = (0, 6.2, -13)
        camera.rotation = (14, 0, 0)
        camera.fov = 85

    def update_hud(self):
        self.hud.text = (
            f"  {self.course['name']}  |  LEVEL {self.level}"
            f"\n  SPEED  {int(self.speed * 5)} km/h"
            f"     DISTANCE  {int(self.distance)} / {self.finish_distance} m"
            f"\n  ORBS  {self.orbs} / {self.orb_goal}"
            f"     LIVES  {self.lives}     NITRO  {int(self.nitro)}%"
            f"     TIME  {max(0, int(self.time_left))} s"
        )

    def reset_level(self):
        self.distance = 0
        self.player_offset = 0
        self.speed = 0
        self.nitro = 100
        self.time_left = 105
        self.orbs = 0
        self.lives = 3
        self.invulnerable = 0
        self.game_over = False
        self.paused = False
        self.pause_label.enabled = False
        self.message.enabled = False
        self.car.visible = True

        for i, vehicle in enumerate(self.traffic):
            vehicle.z = 65 + i * 85
            vehicle.lane = self.rng.choice(self.LANES)
            vehicle.cruise_speed = self.rng.uniform(18, 45)

        for pickup in self.pickups:
            destroy(pickup)
        self.pickups.clear()
        self.make_pickups()
        self.update_hud()

    def set_course(self, index):
        self.course_index = index % len(self.COURSES)
        self.ground.color = color.rgb(*self.course["ground"])
        self.sky.color = color.rgb(*self.course["sky"])
        window.color = color.rgb(*self.course["sky"])
        self.set_lighting()

        for segment in self.road_segments:
            segment.surface.color = color.rgb(*self.course["road"])
            for child in segment.children:
                if child != segment.surface:
                    child.color = color.rgb(*self.course["edge"])

        for marker in self.markers:
            marker.color = color.rgb(*self.course["marker"])

        for item in self.scenery:
            destroy(item)
        self.scenery.clear()
        self.make_scenery()
        self.reset_level()

    def end_run(self, won):
        self.game_over = True
        self.speed = 0

        if won and self.level < 5:
            self.level += 1
            self.set_course(self.course_index + 1)
            self.message.text = (
                f"LEVEL CLEARED!\n{self.course['name']}\n"
                f"Level {self.level} — press R to start"
            )
            self.game_over = True
        elif won:
            self.message.text = "HIGHWAY CHAMPION!\nAll five levels cleared!"
        else:
            self.message.text = "RUN OVER\nPress R to retry"

        self.message.enabled = True
        self.update_hud()

    def update(self):
        dt = min(time.dt, 0.04)

        if not self.started:
            if held_keys["enter"]:
                self.started = True
                self.title.enabled = False
            else:
                return

        if held_keys["r"] and not self.reset_was_pressed:
            self.reset_level()
        self.reset_was_pressed = held_keys["r"]

        if held_keys["c"] and not self.course_was_pressed:
            self.set_course(self.course_index + 1)
        self.course_was_pressed = held_keys["c"]

        if held_keys["p"] and not self.pause_was_pressed:
            if not self.game_over:
                self.paused = not self.paused
                self.pause_label.enabled = self.paused
        self.pause_was_pressed = held_keys["p"]

        if self.game_over or self.paused:
            return

        self.time_left -= dt
        self.invulnerable = max(0, self.invulnerable - dt)

        accelerate = held_keys["w"] or held_keys["up arrow"]
        brake = (
            held_keys["s"]
            or held_keys["down arrow"]
            or held_keys["space"]
        )
        steer = (
            float(held_keys["d"] or held_keys["right arrow"])
            - float(held_keys["a"] or held_keys["left arrow"])
        )
        boosting = held_keys["shift"] and self.nitro > 0 and self.speed > 8

        self.speed += 32 * dt if accelerate else -8 * dt
        if brake:
            self.speed -= 48 * dt

        if boosting:
            self.speed += 40 * dt
            self.nitro = max(0, self.nitro - 30 * dt)
        else:
            self.nitro = min(100, self.nitro + 4 * dt)

        self.speed = max(0, min(95 if boosting else 65, self.speed))
        self.player_offset += steer * (2.8 + self.speed * 0.05) * dt
        self.player_offset = max(-4.6, min(4.6, self.player_offset))

        travel = self.speed * dt
        self.distance += travel
        self.car.x = self.road_center(self.distance) + self.player_offset
        self.car.rotation_y = self.road_heading(self.distance) - steer * 6
        self.car.rotation_z = -steer * 4
        self.car.visible = (
            self.invulnerable <= 0
            or int(self.invulnerable * 12) % 2 == 0
        )

        camera.x = lerp(camera.x, self.car.x, min(1, dt * 3))
        camera.rotation = (14, 0, 0)

        for segment in self.road_segments:
            segment.z -= travel
            if segment.z < -self.ROAD_LENGTH:
                segment.z += self.ROAD_SPAN
            progress = self.distance + segment.z
            segment.x = self.road_center(progress)
            segment.rotation_y = self.road_heading(progress)

        for marker in self.markers:
            marker.z -= travel
            if marker.z < -10:
                marker.z += 1440
            progress = self.distance + marker.z
            marker.x = self.road_center(progress)
            marker.rotation_y = self.road_heading(progress)

        for item in self.scenery:
            item.z -= travel
            if item.z < -90:
                item.z += 1000
                item.road_side = (
                    self.rng.choice((-1, 1)) * self.rng.uniform(14, 60)
                )
            item.x = self.road_center(self.distance + item.z) + item.road_side

        for vehicle in self.traffic:
            vehicle.z -= (self.speed - vehicle.cruise_speed) * dt
            if vehicle.z < -18:
                vehicle.z += self.rng.uniform(650, 900)
                vehicle.lane = self.rng.choice(self.LANES)
                vehicle.cruise_speed = self.rng.uniform(18, 45)

            vehicle.x = (
                self.road_center(self.distance + vehicle.z) + vehicle.lane
            )
            vehicle.rotation_y = self.road_heading(self.distance + vehicle.z)

            if (
                self.invulnerable <= 0
                and abs(vehicle.z) < 3
                and abs(vehicle.x - self.car.x) < 2
            ):
                self.lives -= 1
                self.speed *= 0.45
                self.invulnerable = 1.6
                vehicle.z += 100
                if self.lives <= 0:
                    self.end_run(False)
                    break

        for pickup in self.pickups[:]:
            pickup.z -= travel
            pickup.rotation_y += 100 * dt
            pickup.x = self.road_center(self.distance + pickup.z) + pickup.lane

            if pickup.z < -15:
                self.pickups.remove(pickup)
                destroy(pickup)
                continue

            if abs(pickup.z) < 2.5 and abs(pickup.x - self.car.x) < 1.8:
                if pickup.kind == "orb":
                    self.orbs += 1
                else:
                    self.nitro = min(100, self.nitro + 45)
                self.pickups.remove(pickup)
                destroy(pickup)

        if not self.game_over:
            if self.time_left <= 0:
                self.end_run(False)
            elif self.distance >= self.finish_distance:
                self.end_run(self.orbs >= self.orb_goal)

        self.update_hud()


if __name__ == "__main__":
    app = Ursina()
    game = HighwayAdventure()
    app.run()
