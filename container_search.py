#search algorithms for ContainerEnv

import heapq
import itertools
from container_env import Container, ContainerEnv

def h_futuristic_blocking(state, env):
    yard, ship = state
    ship_filled = list(ship)
    yard_sorted = sorted(yard, key=lambda c: c.dest)
    yard_idx = 0

    #fill empty slots with lowest-destination containers
    for i in range(len(ship_filled)):
        if ship_filled[i] is None and yard_idx < len(yard_sorted):
            ship_filled[i] = yard_sorted[yard_idx]
            yard_idx += 1

    #check blocking in current best-case arrangement
    penalty = 0
    for i in range(len(ship_filled)):
            ci = ship_filled[i]
            if ci is None: 
                continue
            for j in range(i+1, len(ship_filled)):
                cj = ship_filled[j]
                if cj is None: 
                    continue
                if ci.dest > cj.dest:  #later destination left of earlier destination
                    penalty += 1
    return penalty

def h_futuristic_balance(state, env):
    yard, ship = state
    weights = [c.weight for c in yard]
    weights.sort(reverse=True)  #place heaviest containers first

    half = env.ship_size // 2
    left = sum(c.weight for c in ship[:half] if c is not None)
    right = sum(c.weight for c in ship[half:] if c is not None)

    left_empty = sum(1 for i in range(half) if ship[i] is None)
    right_empty = sum(1 for i in range(half, env.ship_size) if ship[i] is None)

    for idx in range(len(weights)):
        if left <= right and left_empty > 0:
            left += weights[idx]
            left_empty -= 1
        elif right <= left and right_empty > 0:
            right += weights[idx]
            right_empty -= 1
        elif left_empty > 0:
            left += weights[idx]
            left_empty -= 1
        elif right_empty > 0:
            right += weights[idx]
            right_empty -= 1

    return abs(left - right)

def h_futuristic(state, env):
    return h_futuristic_blocking(state, env) + h_futuristic_balance(state, env)

def astar_search(env, heuristic=None):
    #returns path and total cost if found

    start = env.initial_state()
    open_list = []
    counter = itertools.count()  #to break ties when two containers have same f value
    
    g_start = 0
    f_start = g_start + (heuristic(start,env) if heuristic else 0)
    heapq.heappush(open_list, (f_start, next(counter), [start]))
    
    visited = set()
    cost_so_far = {start: g_start}#f_start}
    vcount = 0
    
    while open_list:
        f, _, path = heapq.heappop(open_list)
        last_state = path[-1]
        
        if env.is_goal(last_state):
            print(f"A*: Path found with cost {cost_so_far[last_state]} and length {len(path)} after visiting {vcount} nodes")
            return path, cost_so_far[last_state] #f
        
        if last_state in visited:
            continue
        visited.add(last_state)
        vcount += 1
        
        for _, neighbor in env.successors(last_state):
            #print(neighbor)
            step_cost = env.cost(neighbor) - env.cost(last_state)
            g_new = cost_so_far[last_state] + step_cost #f + step_cost 
            #g_new = env.cost(neighbor)
            #f_new = g_new + (heuristic(neighbor,env) if heuristic else 0)
            if neighbor not in cost_so_far or g_new < cost_so_far[neighbor]:  #g_new -> f_new
                cost_so_far[neighbor] = g_new #f_new
                f_new = g_new + (heuristic(neighbor,env) if heuristic else 0)
                new_path = path + [neighbor]
                heapq.heappush(open_list, (f_new, next(counter), new_path))
                #print(f"Adding to open: f={f_new}, g={g_new}, h={f_new-g_new}, {neighbor}")
    
    return None

#---greedy search----
def greedy_loader(env: ContainerEnv):
    state = env.initial_state()
    steps = []
    while not env.is_goal(state):
        best = None
        best_cost = float('inf')
        for action, next_state in env.successors(state):
            c = env.cost(next_state)
            if c < best_cost:
                best_cost = c
                best = (action, next_state)
        if best is None:
            break
        action, state = best
        steps.append((action, state, best_cost))
    return steps, env.cost(state)

#----testing----
if __name__ == "__main__":

    #sample test cases  
    '''yard1 = [
        Container("C1", 10, 1),
        Container("C2", 15, 2)
    ]
    env1 = ContainerEnv(yard1, ship_size=2)

    yard2 = [
        Container("C1", 10, 1),
        Container("C2", 15, 2),
        Container("C3", 8, 1),
        Container("C4", 20, 3),
    ]
    env2 = ContainerEnv(yard2, ship_size=4)

    yard3 = [
        Container("C1", 10, 1),
        Container("C2", 15, 2),
        Container("C3", 8, 1),
        Container("C4", 20, 3),
        Container("C5", 12, 2),
        Container("C6", 7, 1),
    ]
    env3 = ContainerEnv(yard3, ship_size=6)

    yard4 = [
        Container(f"C{i+1}", i+5, (i%4)+1)
        for i in range(8)
    ]
    env4 = ContainerEnv(yard4, ship_size=8)'''

    n = int(input("Enter number of containers: "))

    yard = []
    for i in range(n):
        name = input(f"Enter name for container {i+1}: ")
        weight = int(input(f"Enter weight for {name}: "))
        destination = int(input(f"Enter destination for {name}: "))
        yard.append(Container(name, weight, destination))

    ship_size = int(input("Enter ship size (capacity): "))

    env = ContainerEnv(yard, ship_size=ship_size)
    print("Environment initialized with user input.")

    path, final_cost = astar_search(env,h_futuristic)
    for p in path:
        print(p)

    #testing neighbors
    '''for a,s in env.successors(env.initial_state()):
        print(a," ",s)'''
    
    #sample test cases testing
    '''# Run greedy
    steps, cost = greedy_loader(env2)
    print("Greedy solution cost:", cost)
    for s in steps:
        print(s)
    
    # Run A*
    path, final_cost = astar_search(env2)
    print("A* final cost:", final_cost)
    for p in path:
        print(p)

    # Run A* - h_futuristic
    print("Test case 1")
    #path, final_cost = astar_search(env1,h_futuristic)
    path, final_cost = astar_search(env1)
    #for p in path:
     #  print(p)

    #print("Test case 2")
    steps, cost = greedy_loader(env2)
    print("Greedy solution cost:", cost)
    path, final_cost = astar_search(env2,h_futuristic)
    for p in path:
        print(p)
    #path, final_cost = astar_search(env2)

    print("Test case 3")
    #path, final_cost = astar_search(env3, h_futuristic)
    path, final_cost = astar_search(env3)

    print("Test case 4")
    #path, final_cost = astar_search(env4, h_futuristic)
    path, final_cost = astar_search(env4)'''