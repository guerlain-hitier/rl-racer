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

    def cast_ray(self, angle, track, max_dist=500):
        ox, oy = self.pos.x, self.pos.y # origin of the ray 
        dx, dy = math.cos(angle), math.sin(angle) # direction of the ray
        nearest = max_dist 
        half_w = track.width / 2

        for (ax, ay), (bx, by) in track.segments:
            # segment direction and length
            sx, sy = bx - ax, by - ay
            seg_len = math.hypot(sx, sy)
            if seg_len < 1e-10:
                continue
            # perpendicular unit normal
            nx, ny = -sy / seg_len, sx / seg_len

            # left and right border segments
            for sign in (1, -1):
                bax, bay = ax + sign * nx * half_w, ay + sign * ny * half_w
                bbx, bby = bx + sign * nx * half_w, by + sign * ny * half_w
                t = _ray_seg_intersect(ox, oy, dx, dy, bax, bay, bbx, bby)
                if t is not None and t < nearest:
                    nearest = t

        return nearest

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
