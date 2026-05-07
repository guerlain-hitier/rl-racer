import neat 
from car import Car 

class Trainer:
    def __init__(self, config, pop, track):
        self.config = config
        self.pop = pop
        self.track = track
        self.generation = 0
        self.history = {"gen": [], "best": [], "avg": [], "species": []}
        self._new_generation()

    def _new_generation(self):
        self.genomes = list(self.pop.species.items()) # get genomes of each species
        self.nets = []
        self.cars = []
        
        for gid, genome in self.genomes:
            genome.fitness = 0.0
            self.nets.append(neat.nn.FeedForwardNetwork.create(genome, self.config))
            self.cars.append(Car(self.track.get_start_pos()))
        