import cplex
from collections import defaultdict

# Node supply/demand
balance = {
    1: 40,
    4: 10,
    3: -20,
    7: -30
}

# Edges: (from, to, cost)
edges = [
    (1, 2, 5),
    (1, 4, 2),
    (1, 6, 8),
    (2, 3, 10),
    (3, 1, 3),
    (3, 5, 5),
    (3, 7, 7),
    (4, 5, 6),
    (5, 1, 12),
    (5, 6, 12),
    (5, 3, 5),
    (6, 3, 9),
    (6, 7, 20),
]

# Create model
problem = cplex.Cplex()
problem.set_problem_type(cplex.Cplex.problem_type.LP)
problem.objective.set_sense(problem.objective.sense.minimize)

# Add integer flow variables
var_names = [f"x_{i}" for i in range(len(edges))]
costs = [c for (_, _, c) in edges]
problem.variables.add(
    obj=costs,
    lb=[0.0] * len(edges),
    ub=[cplex.infinity] * len(edges),
    names=var_names,
    types=[problem.variables.type.integer] * len(edges)
)

# Flow constraints
node_expr = defaultdict(list)
for i, (u, v, _) in enumerate(edges):
    node_expr[u].append((var_names[i], 1.0))   # Outflow
    node_expr[v].append((var_names[i], -1.0))  # Inflow

for node in range(1, 8):
    expr = node_expr[node]
    if expr:
        names = [v for v, _ in expr]
        coefs = [c for _, c in expr]
        rhs = balance.get(node, 0)
        problem.linear_constraints.add(
            lin_expr=[cplex.SparsePair(names, coefs)],
            senses=["E"],
            rhs=[rhs]
        )

# Solve

problem.set_log_stream(None)
problem.set_warning_stream(None)
problem.set_error_stream(None)
problem.set_results_stream(None)

problem.solve()

# Output results
print("\n\tFrom\tTo\tQuantity\tCost/Unit\tTotal Cost")
total = 0
for i, (u, v, cost) in enumerate(edges):
    q = int(round(problem.solution.get_values(var_names[i])))
    if q > 0:
        t = q * cost
        total += t
        print(f"\t{u}\t{v}\t{q}\t\t{cost}\t\t{t}")
print(f"\n\tThe total cost of shipment is: {total}")
