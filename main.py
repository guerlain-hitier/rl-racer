import pyray as rl
from track import Track
from car import car
import math

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
BG_COLOR = rl.Color(30, 30, 30, 255) 
TRACK_CREATE = False
START_POS = (450, 660)
ISHUMAN = True

rl.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "RL Racer")
rl.set_target_fps(60)

points = []


def draw_cursor_pos():
    x = rl.get_mouse_x()
    y = rl.get_mouse_y()
    rl.draw_circle(x, y, 10, rl.RED)
    rl.draw_text(f"({x}, {y})", x, y - 20, 20, rl.WHITE)

def draw_values():
    rl.draw_text(f"Speed: {c.speed:.2f}", 10, 10, 20, rl.WHITE)
    rl.draw_text(f"Angle: {math.degrees(c.angle):.2f}", 10, 40, 20, rl.WHITE)

def place_point():
    if rl.is_mouse_button_pressed(rl.MOUSE_LEFT_BUTTON):
        points.append((rl.get_mouse_x(), rl.get_mouse_y()))

def draw_points():
    for point in points:
        rl.draw_circle(point[0], point[1], 10, rl.RED)
        rl.draw_text(f"({point[0]}, {point[1]})", point[0], point[1] - 20, 20, rl.WHITE)


if __name__ == "__main__":

    c = car(START_POS)
    track = Track()
    while not rl.window_should_close():
        rl.begin_drawing()
        rl.clear_background(BG_COLOR)
        dt = rl.get_frame_time()

        if ISHUMAN:
            throttle = 1.0 if rl.is_key_down(rl.KEY_W) else 0.0
            steer    = -1.0 if rl.is_key_down(rl.KEY_A) else (1.0 if rl.is_key_down(rl.KEY_D) else 0.0)
            c.update(throttle, steer, dt)

        track.draw()
        track.draw_checkpoints()
        c.draw()
        c.draw_rays(track)

        c.alive = track.car_on_track(c)

        if TRACK_CREATE: 
            draw_cursor_pos()
            place_point()
            draw_points()

        draw_values()

        rl.end_drawing()
    rl.close_window() 
    if TRACK_CREATE: print(points)

