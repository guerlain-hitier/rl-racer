import pyray as rl
from track import Track
from car import car
import math
import neat 

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
BG_COLOR = rl.Color(30, 30, 30, 255) 
TRACK_CREATE = False
ISHUMAN = False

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


config = neat.Config(
    neat.DefaultGenome,
    neat.DefaultReproduction,
    neat.DefaultSpeciesSet,
    neat.DefaultStagnation,
    'neat.cfg'
)
if __name__ == "__main__":
    pop = neat.Population(config)
    pop.add_reporter(neat.StdOutReporter(True))

    # get one genome from gen 0
    test_genome = list(pop.population.values())[0]
    test_genome.fitness = 0.0
    net = neat.nn.FeedForwardNetwork.create(test_genome, config)
    
    
    
    
    track = Track()
    c = car(track.start)
    while not rl.window_should_close():

        dt = rl.get_frame_time()

        # R to reset
        if rl.is_key_pressed(rl.KEY_R):
            c = car(track.start)

        if c.alive:
            if ISHUMAN:
                throttle = 1.0 if rl.is_key_down(rl.KEY_W) else 0.0
                steer    = -1.0 if rl.is_key_down(rl.KEY_A) else (1.0 if rl.is_key_down(rl.KEY_D) else 0.0)
            else:
                inputs = c.get_inputs(track)
                outputs = net.activate(inputs)
                throttle = max(-1.0, min(1.0, outputs[0]))
                steer = max(-1.0, min(1.0, outputs[1]))

            c.update(throttle, steer, dt)
            c.alive = track.car_on_track(c)

        rl.begin_drawing()
        rl.clear_background(BG_COLOR)

        track.draw()
        track.draw_checkpoints()
        c.draw()
        c.draw_rays(track)

        if TRACK_CREATE: 
            draw_cursor_pos()
            place_point()
            draw_points()

        draw_values()
        status = "ALIVE" if c.alive else "DEAD (R to reset)"
        rl.draw_text(status, 10, 70, 20, rl.GREEN if c.alive else rl.RED)

        rl.end_drawing()
    rl.close_window() 
    if TRACK_CREATE: print(points)
