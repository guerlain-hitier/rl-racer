import pyray as rl
import math
from car import car_corners

DEFAULT_PTS = [(176, 306), (196, 188), (307, 137), (483, 121), (574, 183), (637, 233), (701, 208), (684, 131), (766, 86), (894, 59), (1038, 89), (1092, 152), (1140, 251), (1158, 351), (1170, 500), (1127, 594), (959, 518), (843, 454), (801, 621), (576, 657), (354, 656), (189, 652), (59, 541), (36, 380)]
START = (450, 660)
def dist_to_seg(px, py, ax, ay, bx, by):
    # returns the distance from a point (px, py) to a segment (ax, ay) -> (bx, by)
    # segment vector -> a to b 
    dx, dy = bx - ax, by - ay
    # t is the normalized projection of (p-a) onto the segment vector 
    t = ((px-ax) * dx + (py-ay) * dy) / (dx*dx + dy*dy + 1e-10) 
    t = max(0.0, min(1.0, t)) # clamp: don't walk past the endpoints
    cx, cy = ax + t*dx, ay + t*dy # nearest point on segment 
    return math.hypot(px - cx, py - cy) # distance from p to that point 


class Track:
    def __init__(self, waypoints=None, width=80):
        self.waypoints = waypoints or DEFAULT_PTS
        self.start = START
        self.width = width
        self.segments = self._build_segments()
        self.checkpoints = self._build_checkpoints()

    def _build_segments(self):
        n = len(self.waypoints)
        return [(self.waypoints[i], self.waypoints[(i + 1) % n]) for i in range(n)]

    def _build_checkpoints(self):
        # to get checkpoint perpendicaular to track at a point we need 
        # the bisection of the segments linked by the point 
        checkpoints = []
        n = len(self.waypoints)
        # for all defined points of the track
        for i in range(n):
            prev = self.waypoints[(i - 1) % n]
            curr = self.waypoints[i]
            nxt  = self.waypoints[(i + 1) % n]

            # incoming direction (prev -> curr)
            dx0, dy0 = curr[0] - prev[0], curr[1] - prev[1]
            d0 = math.hypot(dx0, dy0)
            dx0, dy0 = dx0 / d0, dy0 / d0

            # outgoing direction (curr -> next)
            dx1, dy1 = nxt[0] - curr[0], nxt[1] - curr[1]
            d1 = math.hypot(dx1, dy1)
            dx1, dy1 = dx1 / d1, dy1 / d1

            # bisector (average of the two unit directions)
            bx, by = dx0 + dx1, dy0 + dy1
            bd = math.hypot(bx, by) or 1e-10
            bx, by = bx / bd, by / bd

            # perpendicular to the bisector
            nx, ny = -by, bx
            half = self.width / 2 + 10       # slightly wider than track
            a = (curr[0] - nx*half, curr[1] - ny*half)
            b = (curr[0] + nx*half, curr[1] + ny*half)
            checkpoints.append((a, b))
        return checkpoints

    def draw(self):
        # segments
        for p0, p1 in self.segments:
            t = rl.Vector2(p0[0], p0[1])
            u = rl.Vector2(p1[0], p1[1])
            rl.draw_line_ex(t, u, self.width, rl.DARKGRAY) 

        # corners (circles at intersections of segments)
        for p in self.waypoints:
            rl.draw_circle_v(rl.Vector2(p[0], p[1]), self.width / 2, rl.DARKGRAY)

    def draw_checkpoints(self):
        for a, b in self.checkpoints:
            rl.draw_line_v(rl.Vector2(*a), rl.Vector2(*b), rl.GREEN)

    def point_on_track(self, px, py):
        half = self.width / 2
        for seg_p0, seg_p1 in self.segments:
            if dist_to_seg(px, py, *seg_p0, *seg_p1) <= half:
                return True
        return False

    def car_on_track(self, car):
        return all(self.point_on_track(cx, cy) for cx, cy in car_corners(car.pos.x, car.pos.y, car.angle))
