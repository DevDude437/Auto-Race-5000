from ursina import *
import math
import random


class DriveGame(Entity):
    ROAD_LENGTH = 100
    ROAD_COUNT = 10
    ROAD_Z_SPAN = ROAD_LENGTH * ROAD_COUNT
    MAX_SPEED = 80.0

    def __init__(self):
        super().__init__()

        window.title = "Open Road"
        window.color = color.rgb(135, 190, 235)
        window.fps_counter.enabled = True

        self.rng = random.Random()
        self.speed = 0.0
        self.reset_was_pressed = False

        self.road_segments = []
        self.road_markers = []
        self.scenery = []
        self.traffic = []

        self.make_lighting()
        self.make_road()
        self.make_scenery()
        self.car = self.make_player_car()
        self.make_traffic()
        self.make_hud()
        self.set_camera()

    def make_lighting(self):
        self.sky = Sky()

        self.sun = DirectionalLight()
        self.sun.look_at(Vec3(1, -2, -1))

        self.ambient = AmbientLight(color=color.rgba(130, 140, 160, 255))

        self.ground = Entity(
            model="plane",
            scale=2500,
            position=(0, -0.08, 200),
            texture="white_cube",
            texture_scale=(250, 250),
            color=color.rgb(79, 132, 73),
        )

    def make_road(self):
        for index in range(self.ROAD_COUNT):
            segment = Entity(position=(0, 0, index * self.ROAD_LENGTH))

            Entity(
                parent=segment,
                model="cube",
                scale=(12, 0.12, self.ROAD_LENGTH),
                color=color.rgb(52, 55, 63),
            )

            for side in (-1, 1):
                Entity(
                    parent=segment,
                    model="cube",
                    position=(side * 6.12, 0.08, 0),
                    scale=(0.22, 0.08, self.ROAD_LENGTH),
                    color=color.rgb(240, 240, 230),
                )

            self.road_segments.append(segment)

        for index in range(120):
            marker = Entity(
                model="cube",
                position=(0, 0.09, index * 8),
                scale=(0.14, 0.04, 3.5),
                color=color.rgb(240, 214, 120),
            )
            self.road_markers.append(marker)

    def make_scenery(self):
        for _ in range(100):
            item = self.make_scenery_item(
                kind=self.rng.choice(("tree", "pine", "rock", "building")),
                x=self.rng.choice((-1, 1)) * self.rng.uniform(14, 65),
                z=self.rng.uniform(-70, 900),
                height=self.rng.uniform(5, 11),
            )
            self.scenery.append(item)

    def make_scenery_item(self, kind, x, z, height):
        item = Entity(position=(x, 0, z))

        if kind == "tree":
            # Cube trunk and sphere canopy.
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
                    color.rgb(43, 125, 58),
                    color.rgb(53, 137, 65),
                    color.rgb(73, 145, 70),
                )),
            )

        elif kind == "pine":
            # Stacked, progressively smaller spheres make a simple pine shape.
            Entity(
                parent=item,
                model="cube",
                y=height / 2,
                scale=(0.35, height, 0.35),
                color=color.rgb(105, 72, 45),
            )
            for tier in range(3):
                size = 3.5 - tier * 0.65
                Entity(
                    parent=item,
                    model="sphere",
                    y=height * 0.45 + tier * 1.7,
                    scale=(size, 3.1, size),
                    color=color.rgb(32, 91 + tier * 10, 53),
                )

        elif kind == "rock":
            Entity(
                parent=item,
                model="sphere",
                y=0.9,
                scale=(height * 0.7, height * 0.5, height * 0.8),
                color=color.rgb(105, 105, 111),
            )

        else:
            building_height = height * 1.6
            Entity(
                parent=item,
                model="cube",
                y=building_height / 2,
                scale=(4, building_height, 4),
                color=self.rng.choice((
                    color.rgb(71, 78, 103),
                    color.rgb(91, 79, 96),
                    color.rgb(89, 99, 105),
                )),
            )

            for floor in range(max(1, int(building_height / 3))):
                Entity(
                    parent=item,
                    model="cube",
                    position=(0, 1.2 + floor * 3, -2.02),
                    scale=(1.1, 0.8, 0.05),
                    color=color.rgb(143, 205, 225),
                )

        return item

    def make_player_car(self):
        car = Entity(position=(0, 0.05, 0))

        Entity(
            parent=car,
            model="cube",
            position=(0, 0.65, 0),
            scale=(1.9, 0.5, 3.8),
            color=color.rgb(194, 31, 38),
        )
        Entity(
            parent=car,
            model="cube",
            position=(0, 0.91, 0.95),
            scale=(1.72, 0.28, 1.5),
            color=color.rgb(174, 25, 33),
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
            color=color.rgb(72, 132, 157),
        )
        Entity(
            parent=car,
            model="cube",
            position=(0, 0.46, -1.95),
            scale=(1.72, 0.22, 0.2),
            color=color.rgb(110, 20, 25),
        )

        for side in (-1, 1):
            Entity(
                parent=car,
                model="cube",
                position=(side * 0.62, 0.74, 1.96),
                scale=(0.38, 0.15, 0.06),
                color=color.rgb(255, 240, 185),
            )
            Entity(
                parent=car,
                model="cube",
                position=(side * 0.63, 0.74, -1.96),
                scale=(0.34, 0.15, 0.06),
                color=color.rgb(240, 35, 26),
            )

            for wheel_z in (-1.25, 1.25):
                Entity(
                    parent=car,
                    model="sphere",
                    position=(side * 0.96, 0.4, wheel_z),
                    scale=(0.37, 0.37, 0.25),
                    color=color.rgb(23, 25, 29),
                )

                Entity(
                    parent=car,
                    model="sphere",
                    position=(side * 1.08, 0.4, wheel_z),
                    scale=(0.19, 0.19, 0.26),
                    color=color.rgb(132, 137, 143),
                )

        return car

    def make_traffic(self):
        paint_colors = (
            color.rgb(38, 92, 181),
            color.rgb(225, 219, 198),
            color.rgb(40, 145, 100),
            color.rgb(221, 130, 34),
            color.rgb(128, 75, 164),
        )

        for index in range(8):
            car = self.make_traffic_car(
                lane=self.rng.choice((-3.5, 0, 3.5)),
                z=55 + index * 65,
                paint=self.rng.choice(paint_colors),
            )
            car.cruise_speed = self.rng.uniform(18, 65)
            car.lane_center = car.x
            car.lane_phase = self.rng.uniform(0, math.tau)
            car.lane_amplitude = self.rng.uniform(0.15, 0.65)
            car.lane_rate = self.rng.uniform(0.25, 0.7)
            self.traffic.append(car)

    def make_traffic_car(self, lane, z, paint):
        car = Entity(position=(lane, 0, z))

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

    def make_hud(self):
        self.speed_text = Text(
            text="0 km/h",
            position=(-0.86, 0.44),
            scale=1.8,
            background=True,
        )
        Text(
            text="Arrows: drive    SPACE: brake    R: reset",
            position=(-0.86, 0.39),
            scale=0.8,
            background=True,
        )

    def set_camera(self):
        camera.position = (0, 5.8, -12)
        camera.rotation = (13, 0, 0)
        camera.fov = 85

    def reset_game(self):
        self.speed = 0
        self.car.position = (0, 0.05, 0)
        self.car.rotation = (0, 0, 0)

        for index, vehicle in enumerate(self.traffic):
            vehicle.x = self.rng.choice((-3.5, 0, 3.5))
            vehicle.z = 55 + index * 65
            vehicle.lane_center = vehicle.x
            vehicle.lane_phase = self.rng.uniform(0, math.tau)
            vehicle.cruise_speed = self.rng.uniform(18, 65)

    def update(self):
        dt = min(time.dt, 0.04)

        accelerating = held_keys["w"] or held_keys["up arrow"]
        braking = (
            held_keys["s"]
            or held_keys["down arrow"]
            or held_keys["space"]
        )
        steering = (
            float(held_keys["d"] or held_keys["right arrow"])
            - float(held_keys["a"] or held_keys["left arrow"])
        )

        if accelerating:
            self.speed += 30 * dt
        else:
            self.speed -= 7 * dt

        if braking:
            self.speed -= 45 * dt

        self.speed = max(0, min(self.MAX_SPEED, self.speed))

        self.car.x += steering * (2.4 + self.speed * 0.045) * dt
        self.car.x = max(-4.6, min(4.6, self.car.x))
        self.car.rotation_y = -steering * min(self.speed * 0.35, 13)

        travel = self.speed * dt

        for segment in self.road_segments:
            segment.z -= travel
            if segment.z < -self.ROAD_LENGTH:
                segment.z += self.ROAD_Z_SPAN

        for marker in self.road_markers:
            marker.z -= travel
            if marker.z < -10:
                marker.z += 960

        for index, item in enumerate(self.scenery):
            item.z -= travel

            if item.z < -90:
                old_z = item.z
                destroy(item)
                self.scenery[index] = self.make_scenery_item(
                    kind=self.rng.choice(("tree", "pine", "rock", "building")),
                    x=self.rng.choice((-1, 1)) * self.rng.uniform(14, 65),
                    z=old_z + 1000,
                    height=self.rng.uniform(5, 11),
                )

        for vehicle in self.traffic:
            relative_speed = self.speed - vehicle.cruise_speed
            vehicle.z -= relative_speed * dt

            vehicle.lane_phase += vehicle.lane_rate * dt
            vehicle.x = vehicle.lane_center + math.sin(
                vehicle.lane_phase
            ) * vehicle.lane_amplitude

            if vehicle.z < -14:
                vehicle.z += self.rng.uniform(430, 650)
                vehicle.lane_center = self.rng.choice((-3.5, 0, 3.5))
                vehicle.x = vehicle.lane_center
                vehicle.cruise_speed = self.rng.uniform(18, 65)
                vehicle.lane_phase = self.rng.uniform(0, math.tau)

            if abs(vehicle.z) < 2.6 and abs(vehicle.x - self.car.x) < 1.8:
                self.speed = min(self.speed, 8)

        camera_target = self.car.position + Vec3(0, 5.8, -12)
        camera.position = lerp(camera.position, camera_target, min(1, dt * 4))
        camera.look_at(self.car.position + Vec3(0, 1, 8))

        self.speed_text.text = f"{int(self.speed * 5)} km/h"

        reset_pressed = held_keys["r"]
        if reset_pressed and not self.reset_was_pressed:
            self.reset_game()
        self.reset_was_pressed = reset_pressed


if __name__ == "__main__":
    app = Ursina()
    game = DriveGame()
    app.run()
