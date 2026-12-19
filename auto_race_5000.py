from ursina import *
import math
import random


class DriveGame(Entity):
    ROAD_LENGTH = 100
    ROAD_COUNT = 10
    ROAD_Z_SPAN = ROAD_LENGTH * ROAD_COUNT

    FINISH_DISTANCE = 2500
    TARGET_ORBS = 12
    STARTING_TIME = 100

    LANES = (-3.5, 0, 3.5)

    def __init__(self):
        super().__init__()

        window.title = "Neon Highway: Orb Run"
        window.color = color.rgb(120, 185, 225)
        window.fps_counter.enabled = True

        self.rng = random.Random()
        self.distance = 0.0
        self.speed = 0.0
        self.nitro = 100.0
        self.time_left = self.STARTING_TIME
        self.orbs = 0
        self.lives = 3
        self.game_over = False
        self.invulnerable = 0.0
        self.reset_was_pressed = False
        self.boost_was_pressed = False

        self.road_segments = []
        self.road_markers = []
        self.scenery = []
        self.traffic = []
        self.pickups = []

        self.make_world()
        self.make_road()
        self.make_scenery()
        self.car = self.make_player_car()
        self.make_traffic()
        self.make_pickups()
        self.make_finish_gate()
        self.make_hud()
        self.set_camera()

    def make_world(self):
        Sky()

        sun = DirectionalLight()
        sun.look_at(Vec3(1, -2, -1))
        AmbientLight(color=color.rgba(150, 160, 180, 255))

        Entity(
            model="plane",
            scale=2500,
            position=(0, -0.08, 200),
            texture="white_cube",
            texture_scale=(250, 250),
            color=color.rgb(73, 139, 76),
        )

    def make_road(self):
        for index in range(self.ROAD_COUNT):
            segment = Entity(position=(0, 0, index * self.ROAD_LENGTH))

            Entity(
                parent=segment,
                model="cube",
                scale=(12, 0.12, self.ROAD_LENGTH),
                color=color.rgb(43, 47, 59),
            )

            for side in (-1, 1):
                Entity(
                    parent=segment,
                    model="cube",
                    position=(side * 6.12, 0.08, 0),
                    scale=(0.22, 0.08, self.ROAD_LENGTH),
                    color=color.rgb(225, 235, 240),
                )

            self.road_segments.append(segment)

        for index in range(120):
            marker = Entity(
                model="cube",
                position=(0, 0.09, index * 8),
                scale=(0.14, 0.04, 3.5),
                color=color.rgb(255, 220, 100),
            )
            self.road_markers.append(marker)

    def make_scenery(self):
        for _ in range(90):
            self.scenery.append(
                self.make_scenery_item(
                    x=self.rng.choice((-1, 1)) * self.rng.uniform(14, 60),
                    z=self.rng.uniform(-80, 900),
                    height=self.rng.uniform(5, 11),
                )
            )

    def make_scenery_item(self, x, z, height):
        item = Entity(position=(x, 0, z))

        if self.rng.random() < 0.7:
            Entity(
                parent=item,
                model="cube",
                y=height / 2,
                scale=(0.45, height, 0.45),
                color=color.rgb(105, 72, 45),
            )
            Entity(
                parent=item,
                model="sphere",
                y=height + 1,
                scale=(3.5, 4, 3.5),
                color=self.rng.choice((
                    color.rgb(35, 120, 57),
                    color.rgb(45, 139, 65),
                    color.rgb(75, 145, 70),
                )),
            )
        else:
            building_height = height * 1.6
            Entity(
                parent=item,
                model="cube",
                y=building_height / 2,
                scale=(4, building_height, 4),
                color=self.rng.choice((
                    color.rgb(57, 73, 105),
                    color.rgb(84, 70, 99),
                    color.rgb(73, 94, 101),
                )),
            )

            for floor in range(max(1, int(building_height / 3))):
                Entity(
                    parent=item,
                    model="cube",
                    position=(0, 1.2 + floor * 3, -2.02),
                    scale=(1.1, 0.8, 0.05),
                    color=color.rgb(110, 205, 235),
                )

        return item

    def make_player_car(self):
        car = Entity(position=(0, 0.05, 0))

        Entity(
            parent=car,
            model="cube",
            position=(0, 0.65, 0),
            scale=(1.9, 0.5, 3.8),
            color=color.rgb(235, 48, 66),
        )
        Entity(
            parent=car,
            model="cube",
            position=(0, 0.91, 0.95),
            scale=(1.72, 0.28, 1.5),
            color=color.rgb(195, 28, 47),
        )
        Entity(
            parent=car,
            model="cube",
            position=(0, 1.0, -0.35),
            scale=(1.52, 0.62, 1.85),
            color=color.rgb(167, 25, 32),
        )
        Entity(
            parent=car,
            model="cube",
            position=(0, 1.03, -0.28),
            scale=(1.38, 0.43, 1.62),
            color=color.rgb(75, 165, 195),
        )

        for side in (-1, 1):
            Entity(
                parent=car,
                model="cube",
                position=(side * 0.62, 0.74, 1.96),
                scale=(0.38, 0.15, 0.06),
                color=color.rgb(255, 245, 190),
            )
            Entity(
                parent=car,
                model="cube",
                position=(side * 0.63, 0.74, -1.96),
                scale=(0.34, 0.15, 0.06),
                color=color.rgb(255, 35, 26),
            )

            for wheel_z in (-1.25, 1.25):
                Entity(
                    parent=car,
                    model="sphere",
                    position=(side * 0.96, 0.4, wheel_z),
                    scale=(0.37, 0.37, 0.25),
                    color=color.rgb(23, 25, 29),
                )

        return car

    def make_traffic_car(self, lane, z, paint):
        car = Entity(position=(lane, 0, z))
        car.is_traffic = True

        Entity(
            parent=car,
            model="cube",
            position=(0, 0.72, 0),
            scale=(1.8, 0.65, 3.4),
            color=paint,
        )
        Entity(
            parent=car,
            model="cube",
            position=(0, 1.08, -0.25),
            scale=(1.48, 0.45, 1.65),
            color=color.rgb(63, 112, 139),
        )

        for side in (-1, 1):
            for wheel_z in (-1.05, 1.05):
                Entity(
                    parent=car,
                    model="sphere",
                    position=(side * 0.92, 0.4, wheel_z),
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

        for index in range(9):
            car = self.make_traffic_car(
                lane=self.rng.choice(self.LANES),
                z=55 + index * 75,
                paint=self.rng.choice(paints),
            )
            car.cruise_speed = self.rng.uniform(18, 48)
            self.traffic.append(car)

    def make_pickup(self, kind, lane, z):
        pickup = Entity(position=(lane, 1.25, z))
        pickup.kind = kind
        pickup.spin = self.rng.uniform(0, 360)

        if kind == "orb":
            pickup.model = "sphere"
            pickup.scale = 0.85
            pickup.color = color.rgb(40, 230, 255)
        else:
            pickup.model = "cube"
            pickup.scale = (0.8, 0.35, 1.5)
            pickup.color = color.rgb(255, 155, 25)

        pickup.collider = "sphere"
        self.pickups.append(pickup)

    def make_pickups(self):
        for row in range(45):
            z = 35 + row * 55
            lane = self.rng.choice(self.LANES)
            self.make_pickup("orb", lane, z)

            if row % 4 == 2:
                other_lane = self.rng.choice(
                    [lane_option for lane_option in self.LANES
                     if lane_option != lane]
                )
                self.make_pickup("boost", other_lane, z + 22)

    def make_finish_gate(self):
        self.finish_gate = Entity(position=(0, 0, self.FINISH_DISTANCE))
        for side in (-1, 1):
            Entity(
                parent=self.finish_gate,
                model="cube",
                position=(side * 6, 3, 0),
                scale=(0.45, 6, 0.45),
                color=color.rgb(255, 205, 60),
            )
        Entity(
            parent=self.finish_gate,
            model="cube",
            position=(0, 6, 0),
            scale=(12, 0.45, 0.45),
            color=color.rgb(255, 205, 60),
        )
        Text(
            parent=self.finish_gate,
            text="FINISH",
            position=(-0.7, 0.55),
            scale=2,
            billboard=True,
            color=color.white,
        )

    def make_hud(self):
        self.hud = Text(
            text="",
            position=(-0.86, 0.45),
            scale=1.15,
            background=True,
        )
        self.help_text = Text(
            text="W/↑ accelerate  S/↓/SPACE brake  A/D or ←/→ steer  SHIFT boost  R restart",
            position=(-0.86, -0.46),
            scale=0.75,
            background=True,
        )
        self.status_text = Text(
            text="",
            origin=(0, 0),
            position=(0, 0.1),
            scale=2.3,
            background=True,
            enabled=False,
        )

    def set_camera(self):
        camera.position = (0, 6.2, -13)
        camera.rotation = (14, 0, 0)
        camera.fov = 85

    def reset_game(self):
        self.distance = 0
        self.speed = 0
        self.nitro = 100
        self.time_left = self.STARTING_TIME
        self.orbs = 0
        self.lives = 3
        self.game_over = False
        self.invulnerable = 0

        self.car.position = (0, 0.05, 0)
        self.car.rotation = (0, 0, 0)

        for index, vehicle in enumerate(self.traffic):
            vehicle.x = self.rng.choice(self.LANES)
            vehicle.z = 55 + index * 75
            vehicle.cruise_speed = self.rng.uniform(18, 48)

        for pickup in self.pickups:
            destroy(pickup)
        self.pickups.clear()
        self.make_pickups()

        self.finish_gate.z = self.FINISH_DISTANCE
        self.status_text.enabled = False

    def end_game(self, won):
        self.game_over = True
        self.speed = 0
        self.status_text.text = (
            "HIGHWAY CLEARED!\nYou made it!" if won
            else "RUN OVER\nPress R to try again"
        )
        self.status_text.enabled = True

    def update(self):
        dt = min(time.dt, 0.04)

        if held_keys["r"] and not self.reset_was_pressed:
            self.reset_game()
        self.reset_was_pressed = held_keys["r"]

        if self.game_over:
            return

        self.time_left -= dt
        self.invulnerable = max(0, self.invulnerable - dt)

        accelerating = held_keys["w"] or held_keys["up arrow"]
        braking = held_keys["s"] or held_keys["down arrow"] or held_keys["space"]
        steering = (
            float(held_keys["d"] or held_keys["right arrow"])
            - float(held_keys["a"] or held_keys["left arrow"])
        )

        boosting = (
            held_keys["shift"] and self.nitro > 0 and self.speed > 8
        )

        if accelerating:
            self.speed += 32 * dt
        else:
            self.speed -= 8 * dt

        if braking:
            self.speed -= 48 * dt

        if boosting:
            self.speed += 40 * dt
            self.nitro = max(0, self.nitro - 30 * dt)
        else:
            self.nitro = min(100, self.nitro + 4 * dt)

        self.speed = max(0, min(95 if boosting else 65, self.speed))

        self.car.x += steering * (2.8 + self.speed * 0.05) * dt
        self.car.x = max(-4.7, min(4.7, self.car.x))

        self.car.rotation_y = -steering * 7
        self.car.rotation_z = -steering * 5

        travel = self.speed * dt
        self.distance += travel
        self.car.blink = self.invulnerable > 0
        self.car.visible = (
            self.invulnerable <= 0 or int(self.invulnerable * 12) % 2 == 0
        )

        for segment in self.road_segments:
            segment.z -= travel
            if segment.z < -self.ROAD_LENGTH:
                segment.z += self.ROAD_Z_SPAN

        for marker in self.road_markers:
            marker.z -= travel
            if marker.z < -10:
                marker.z += 960

        for item in self.scenery:
            item.z -= travel
            if item.z < -90:
                item.z += 1000
                item.x = self.rng.choice((-1, 1)) * self.rng.uniform(14, 60)

        for vehicle in self.traffic:
            vehicle.z -= (self.speed - vehicle.cruise_speed) * dt
            if vehicle.z < -18:
                vehicle.z += self.rng.uniform(650, 900)
                vehicle.x = self.rng.choice(self.LANES)
                vehicle.cruise_speed = self.rng.uniform(18, 48)

            if (
                self.invulnerable <= 0
                and abs(vehicle.z) < 3.1
                and abs(vehicle.x - self.car.x) < 2.0
            ):
                self.lives -= 1
                self.speed *= 0.45
                self.invulnerable = 1.6
                vehicle.z += 100
                if self.lives <= 0:
                    self.end_game(False)

        for pickup in self.pickups[:]:
            pickup.z -= travel
            pickup.rotation_y += 100 * dt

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

        self.finish_gate.z = self.FINISH_DISTANCE - self.distance

        if self.time_left <= 0:
            self.end_game(False)
        elif self.distance >= self.FINISH_DISTANCE:
            if self.orbs >= self.TARGET_ORBS:
                self.end_game(True)
            else:
                self.end_game(False)

        self.hud.text = (
            f" SPEED  {int(self.speed * 5)} km/h"
            f"     DISTANCE  {int(self.distance)}/{self.FINISH_DISTANCE} m"
            f"\n ORBS  {self.orbs}/{self.TARGET_ORBS}"
            f"     LIVES  {self.lives}"
            f"     NITRO  {int(self.nitro)}%"
            f"     TIME  {max(0, int(self.time_left))} s"
        )


if __name__ == "__main__":
    app = Ursina()
    game = DriveGame()
    app.run()
