import pyray as rl
import math

MAX_SPEED       = 300
ACCEL           = 250    # px/s^2
BRAKE           = 600    # px/s^2
FRICTION        = 0.99   # passive speed decay per frame
TURN_RATE       = 3      # radians/second at max speed
THROTTLE_SMOOTH = 8.0    # throttle ramp rate — higher = snappier
GRIP            = 6.0    # move_angle lerp rate — lower = more drift, higher = grippy
TURN_CURVE      = 0.5    # exponent on speed→turn scaling — lower = more low-speed authority

# generator that yields the four rotated corners of the car, angle in radians
def car_corners(x, y, angle, w=30, h=15):
    hw, hh = w / 2, h / 2
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    for dx, dy in [(hw, hh), (-hw, hh), (-hw, -hh), (hw, -hh)]:
        yield (x + dx * cos_a - dy * sin_a, y + dx * sin_a + dy * cos_a)

class car:
    def __init__(self, pos):
        self.pos        = rl.Vector2(*pos)
        self.size       = rl.Vector2(30, 15)
        self.rect       = rl.Rectangle(self.pos.x, self.pos.y, self.size.x, self.size.y)
        self.angle      = 0.0  # heading, radians
        self.move_angle = 0.0  # actual movement direction — lags behind heading when drifting
        self.speed      = 0.0
        self.throttle   = 0.0  # smoothed throttle, persists between frames
        self.alive      = True
        self.fitness    = 0
        self.time_alive = 0.0
        self.color      = rl.RED

    def update(self, throttle_input, steer, dt):
        self.throttle += (throttle_input - self.throttle) * THROTTLE_SMOOTH * dt

        if self.throttle >= 0:
            self.speed += self.throttle * ACCEL * dt
        else:
            self.speed += self.throttle * BRAKE * dt

        self.speed *= FRICTION
        self.speed = max(0.0, min(MAX_SPEED, self.speed))

        self.angle += steer * TURN_RATE * (self.speed / MAX_SPEED) ** TURN_CURVE * dt

        # move_angle chases heading — the lag is the drift
        self.move_angle += (self.angle - self.move_angle) * GRIP * dt

        self.pos.x += math.cos(self.move_angle) * self.speed * dt
        self.pos.y += math.sin(self.move_angle) * self.speed * dt

        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.time_alive += dt

    def draw(self):
        if self.alive:
            self.color = rl.RED
        else:
            self.color = rl.GRAY

        rl.draw_rectangle_pro(self.rect, (self.size.x/2, self.size.y/2), math.degrees(self.angle), self.color)
        for cx, cy in car_corners(self.pos.x, self.pos.y, self.angle):
            rl.draw_circle(int(cx), int(cy), 5, rl.GREEN)

    def cast_ray(self, angle, track, max_dist=500, step=3):
        # march along the ray until the point leaves the track
        ox, oy = self.pos.x, self.pos.y
        dx, dy = math.cos(angle), math.sin(angle)
        dist = 0.0
        while dist < max_dist:
            if not track.point_on_track(ox + dx * dist, oy + dy * dist):
                return dist
            dist += step
        return max_dist

    def raycast(self, track):
        ray_offsets = [-90, -60, -30, 0, 30, 60, 90]
        distances = []
        for offset_deg in ray_offsets:
            world_angle = self.angle + math.radians(offset_deg)
            distances.append(self.cast_ray(world_angle, track))
        return distances

    def draw_rays(self, track):
        ray_offsets = [-90, -60, -30, 0, 30, 60, 90]
        for offset_deg in ray_offsets:
            world_angle = self.angle + math.radians(offset_deg)
            dist = self.cast_ray(world_angle, track)
            end_x = self.pos.x + math.cos(world_angle) * dist
            end_y = self.pos.y + math.sin(world_angle) * dist
            rl.draw_line_v(
                rl.Vector2(self.pos.x, self.pos.y),
                rl.Vector2(end_x, end_y),
                rl.YELLOW,
            )
    
    def get_inputs(self, track):
        return self.raycast(track) + [self.speed / MAX_SPEED, self.throttle]


def _ray_seg_intersect(ox, oy, dx, dy, ax, ay, bx, by):
    ex, ey = bx - ax, by - ay
    denom = dx * ey - dy * ex
    if abs(denom) < 1e-10:
        return None  # parallel
    t = ((ax - ox) * ey - (ay - oy) * ex) / denom
    s = ((ax - ox) * dy - (ay - oy) * dx) / denom
    if t >= 0 and 0 <= s <= 1:
        return t
    return None

def _ray_circle_intersect(ox, oy, dx, dy, cx, cy, r):
    # ray O+t*D vs circle center C radius r — returns smallest t >= 0, or None
    fx, fy = ox - cx, oy - cy
    # skip if origin is inside this circle (car is on the track here)
    if fx * fx + fy * fy < r * r:
        return None
    a = dx * dx + dy * dy
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r * r
    disc = b * b - 4 * a * c
    if disc < 0:
        return None
    sqrt_disc = math.sqrt(disc)
    t1 = (-b - sqrt_disc) / (2 * a)
    t2 = (-b + sqrt_disc) / (2 * a)
    # return nearest positive t
    if t1 >= 0:
        return t1
    if t2 >= 0:
        return t2
    return None
