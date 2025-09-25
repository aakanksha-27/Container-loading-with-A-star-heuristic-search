#environment for container loading (1-d yard, 1-d ship)

from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class Container:
    id: str
    weight: int
    dest: int  #destination priority: smaller = unload earlier

class ContainerEnv:
    def __init__(self, yard: List[Container], ship_size: int):
        self.init_yard = tuple(yard)
        self.ship_size = ship_size
        #state = (yard_remaining, ship_slots)
        #yard_remaining: tuple of containers not yet loaded
        #ship_slots: tuple (length = ship_size), each entry = Container or None
    
    def initial_state(self):
        return (self.init_yard, tuple([None] * self.ship_size))
    
    def is_goal(self, state) -> bool:
        yard, ship = state
        return len(yard) == 0  #all containers loaded
    
    def successors(self, state):
        yard, ship = state
        actions = []
        #pick a container from yard
        for i, cont in enumerate(yard):
            #pick a free slot in ship
            for j, slot in enumerate(ship):
                if slot is None:
                    new_yard = list(yard)
                    new_yard.pop(i)
                    new_ship = list(ship)
                    new_ship[j] = cont
                    actions.append(((i, j), (tuple(new_yard), tuple(new_ship))))
        return actions
    
    #----Cost model----
    def imbalance(self, ship) -> float:
        half = self.ship_size // 2
        left = sum(c.weight for c in ship[:half] if c is not None)
        right = sum(c.weight for c in ship[half:] if c is not None)
        return abs(left - right)
    
    def unloading_penalty(self, ship) -> float:
        penalty = 0
        #if container with smaller dest is placed to the right of a larger dest → blocked
        for i in range(len(ship)):
            ci = ship[i]
            if ci is None: 
                continue
            for j in range(i+1, len(ship)):
                cj = ship[j]
                if cj is None: 
                    continue
                if ci.dest > cj.dest:  #later destination left of earlier destination
                    penalty += 1
        return penalty
    
    def cost(self, state) -> float:
        yard, ship = state
        imb = self.imbalance(ship)
        block = self.unloading_penalty(ship)
        return imb + block  #sum