import pyray as rl
import math

MAX_SPEED = 100
ACCEL     = 50
FRICTION  = 0.99  # multiply speed by this each frame
TURN_RATE = 0.035 # radians/frame at max speed (~2 deg/frame, ~120 deg/s at 60fps)

# generator that yields the four rotated corners of the car
# angle is in radians
def car_corners(x, y, angle, w=30, h=15):
    hw, hh = w / 2, h / 2
    offsets = [
        ( hw,  hh),
        (-hw,  hh),
        (-hw, -hh),
        ( hw, -hh),
    ]
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    for dx, dy in offsets:
        yield (x + dx * cos_a - dy * sin_a, y + dx * sin_a + dy * cos_a)

class car:
    def __init__(self, pos):
        self.pos = rl.Vector2(*pos)
        self.size = rl.Vector2(30, 15)
        self.rect = rl.Rectangle(self.pos.x, self.pos.y, self.size.x, self.size.y)
        self.angle = 0.0  # radians
        self.speed = 0
        self.alive = True
        self.fitness = 0
        self.time_alive = 0.0

    def update(self, throttle, steer, dt):
        self.speed += throttle * ACCEL * dt
        self.speed *= FRICTION
        self.speed = max(0.0, min(MAX_SPEED, self.speed))

        # turn rate scales with speed so car doesn't spin at low velocity
        self.angle += steer * TURN_RATE * (self.speed / MAX_SPEED) * dt
        self.pos.x += math.cos(self.angle) * self.speed * dt
        self.pos.y += math.sin(self.angle) * self.speed * dt

        # keep rect in sync so draw() uses current position
        # draw_rectangle_pro with origin=(w/2,h/2) centers at (rect.x, rect.y)
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

        self.time_alive += dt

    def draw(self):
        # convert to degrees only at draw time — raylib expects degrees
        rl.draw_rectangle_pro(self.rect, (self.size.x/2, self.size.y/2), math.degrees(self.angle), rl.RED)
        for cx, cy in car_corners(self.pos.x, self.pos.y, self.angle):
            rl.draw_circle(int(cx), int(cy), 5, rl.GREEN)
