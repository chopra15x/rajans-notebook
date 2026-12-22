"""Builds the workshop project notebooks.
  python build_notebooks.py OUT_DIR [--solved]
--solved fills every TODO with its solution (used only for testing)."""
import os, sys
import nbformat as nbf

OUT = sys.argv[1]; SOLVED = "--solved" in sys.argv
LEARN = "https://blackholeacademy.com/learn/quantum-computing/"
REPO = "chopra15x/rajans-notebook/blob/main/workshop/"

def md(s): return ("md", s.strip())
def code(s): return ("code", s.strip())
def todo(starter, solution): return ("todo", starter.strip(), solution.strip())

def nb(name, title, day, mins, lesson, slug, goal, pip, cells):
    c = [nbf.v4.new_markdown_cell(
        f"# {title}\n\n[Open in Google Colab](https://colab.research.google.com/github/{REPO}{name}.ipynb)\n\n"
        f"**{f'Day {day}' if day else 'Extra project'} · about {mins} minutes · Black Hole Academy**\n\n{goal}\n\n"
        f"Do this first: [{lesson}]({LEARN}{slug}/)\n\n"
        "Run the cells from top to bottom with Shift + Enter. Cells marked TODO are yours. "
        "The check under each TODO tells you if you got it. Solutions are at the end: try first.")]
    if pip:
        c.append(nbf.v4.new_code_cell(f"# Installs the libraries. Takes about a minute in Colab.\n%pip install -q {pip}"))
    sols = []
    for x in cells:
        if x[0] == "md": c.append(nbf.v4.new_markdown_cell(x[1]))
        elif x[0] == "code": c.append(nbf.v4.new_code_cell(x[1]))
        else:
            c.append(nbf.v4.new_code_cell(x[2] if SOLVED else x[1])); sols.append(x[2])
    body = "\n\n".join(f"**TODO {i}**\n\n```python\n{s}\n```" for i, s in enumerate(sols, 1))
    c.append(nbf.v4.new_markdown_cell(f"<details>\n<summary>Solutions (open after you have tried)</summary>\n\n{body}\n\n</details>"))
    for i, k in enumerate(c): k["id"] = f"cell-{i:02d}"
    n = nbf.v4.new_notebook(cells=c, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
    nbf.write(n, os.path.join(OUT, name + ".ipynb"))

CHECK = code('''
def check(label, ok):
    """Prints a friendly result for each TODO."""
    print(label, "-> correct" if ok else "-> not yet, try again")
''')

# ------------------------------------------------------------------ 01
nb("01_two_lines_one_matrix", "Project 1: Two lines, one matrix", 3, 20, "07 Linear algebra for everyone", "linear-algebra",
   "You will solve two equations with one matrix, and see what happens when the two lines never meet.", "", [
CHECK,
code('''
import numpy as np
import matplotlib.pyplot as plt

# x + y = 5  and  x - y = 1, written as one matrix A and one vector b
A = np.array([[1, 1], [1, -1]])
b = np.array([5, 1])
print("solution [x, y] =", np.linalg.solve(A, b))
'''),
code('''
def draw(A, b):
    """Draws the line a*x + c*y = d for each row."""
    x = np.linspace(-2, 8, 100)
    for (a, c), d in zip(A, b):
        plt.plot(x, (d - a * x) / c, label=f"{a}x + {c}y = {d}")
    plt.grid(True); plt.legend(); plt.show()

draw(A, b)
'''),
md("The lines cross at one point. That point is the solution."),
md("## TODO 1\nSolve 2x + y = 7 and x - 3y = 0. Fill in the matrix and the vector."),
todo("A2 = np.array([[0, 0], [0, 0]])   # TODO: put the four numbers here\nb2 = np.array([0, 0])             # TODO: put the right-hand sides here",
     "A2 = np.array([[2, 1], [1, -3]])\nb2 = np.array([7, 0])"),
code('''
if abs(np.linalg.det(A2)) > 1e-9:
    answer = np.linalg.solve(A2, b2)
    print("your solution:", answer)
    check("TODO 1", np.allclose(answer, [3, 1]))
else:
    check("TODO 1", False)
'''),
md("## When there is no single answer\nThe determinant is 0 when the two lines are parallel. Then the matrix cannot be undone.\n\nQuantum gates never have this problem: every gate can be undone."),
md("## TODO 2\nChoose k so that x + 2y = 3 and 2x + ky = 1 are parallel lines."),
todo("k = 1   # TODO: change this number", "k = 4"),
code('''
B = np.array([[1, 2], [2, k]])
print("determinant:", round(np.linalg.det(B), 6))
draw(B, [3, 1])
check("TODO 2", abs(np.linalg.det(B)) < 1e-9)
'''),
md("## Homework\n1. Write two equations of your own that have no solution. Draw them.\n2. In one sentence: why can a matrix with determinant 0 not be a quantum gate?"),
])

# ------------------------------------------------------------------ 02
nb("02_move_a_house_with_matrices", "Project 2: Move a house with matrices", 6, 25, "10 Linear transformations and matrix multiplication", "linear-transformations",
   "You will turn, stretch and mirror a small drawing, and see that the order of two matrices matters.", "", [
CHECK,
code('''
import numpy as np
import matplotlib.pyplot as plt

# Each column is one corner of a house
house = np.array([[0, 2, 2, 1, 0, 0],
                  [0, 0, 2, 3, 2, 0]])

def show(*shapes):
    for name, s in shapes:
        plt.plot(s[0], s[1], marker="o", label=name)
    plt.axis("equal"); plt.grid(True); plt.legend(); plt.show()

turn = np.array([[0, -1], [1, 0]])    # quarter turn, anticlockwise
shear = np.array([[1, 1], [0, 1]])    # pushes the top to the right
show(("start", house), ("turned", turn @ house), ("sheared", shear @ house))
'''),
md("## Does the order matter?\n`shear @ turn` means: turn first, then shear. Read it from right to left. Gates in quantum maths are read the same way."),
code('''
print("turn first, then shear:\\n", shear @ turn)
print("shear first, then turn:\\n", turn @ shear)
show(("turn, then shear", shear @ turn @ house), ("shear, then turn", turn @ shear @ house))
'''),
md("## TODO 1\nWrite the matrix that mirrors the house left to right: (x, y) becomes (-x, y)."),
todo("mirror = np.array([[1, 0], [0, 1]])   # TODO: change this matrix", "mirror = np.array([[-1, 0], [0, 1]])"),
code('''
show(("start", house), ("your mirror", mirror @ house))
check("TODO 1", np.array_equal(mirror @ house, house * np.array([[-1], [1]])))
'''),
md("## TODO 2\nWrite a matrix that undoes the quarter turn. Do not use `np.linalg.inv`."),
todo("undo = np.array([[1, 0], [0, 1]])   # TODO: change this matrix", "undo = np.array([[0, 1], [-1, 0]])"),
code('''
print("undo @ turn =\\n", undo @ turn)
check("TODO 2", np.array_equal(undo @ turn, np.eye(2)))
'''),
md("## Homework\n1. Compare `undo` with `turn.T`. What do you notice? Matrices like this keep every length the same.\n2. Which of turn, shear and mirror keep lengths the same? Only those could be real-valued quantum gates."),
])

# ------------------------------------------------------------------ 03
nb("03_see_a_hidden_phase", "Project 3: See a hidden phase", 8, 20, "14 See a phase you cannot measure", "phase-in-the-lab",
   "You will draw the curve that turns a hidden phase into a chance you can measure.", "", [
CHECK,
code('''
import numpy as np
import matplotlib.pyplot as plt

H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)

def P(phi):
    """Phase gate: turns only the |1> amplitude by the angle phi."""
    return np.array([[1, 0], [0, np.exp(1j * phi)]])

zero = np.array([1, 0])
'''),
md("## The phase is hidden\nAfter H and P, the chance of reading 1 is always 50%, whatever the angle."),
code('''
for phi in [0, np.pi / 4, np.pi / 2, np.pi]:
    state = P(phi) @ H @ zero
    print(f"phi = {phi:.2f}   chance of 1 = {abs(state[1])**2:.3f}")
'''),
md("## One more H makes it visible"),
code('''
def chance_of_one(phi):
    state = H @ P(phi) @ H @ zero
    return abs(state[1]) ** 2

angles = np.linspace(0, 2 * np.pi, 200)
plt.plot(angles, [chance_of_one(a) for a in angles])
plt.xlabel("phase angle (radians)"); plt.ylabel("chance of reading 1"); plt.grid(True); plt.show()
print("eighth turn (pi/4):", round(chance_of_one(np.pi / 4), 3), " Quantum Lab shows 14.6%")
'''),
md("## TODO 1\nFind an angle between 0 and pi that gives exactly a 25% chance of reading 1. The curve is sin²(phi/2)."),
todo("my_angle = 0.0   # TODO", "my_angle = np.pi / 3"),
code('''
print("chance:", round(chance_of_one(my_angle), 4))
check("TODO 1", 0 < my_angle < np.pi and abs(chance_of_one(my_angle) - 0.25) < 1e-3)
'''),
md("## TODO 2\nWhat is the chance of reading 1 after H, P(pi/2), P(pi/2), H? Write your prediction as a number before you run the check."),
todo("prediction = None   # TODO: a number from 0 to 1", "prediction = 1.0"),
code('''
result = abs((H @ P(np.pi/2) @ P(np.pi/2) @ H @ zero)[1]) ** 2
check("TODO 2", prediction is not None and abs(prediction - result) < 1e-6)
'''),
md("## Homework\n1. In [Quantum Lab](https://blackholeacademy.com/lab/), build H, T, H and then H, S, H. T turns the phase by pi/4 and S by pi/2. Compare both chances with your curve.\n2. Explain to a friend in two sentences: how can something you cannot measure still change the answer?"),
])

# ------------------------------------------------------------------ 04
nb("04_inner_product_toolkit", "Project 4: Your inner product toolkit", 11, 25, "15 The language of quantum physics", "dirac-notation",
   "You will write the small functions that every quantum program uses: length, inner product and change of basis.", "", [
CHECK,
code('''
import numpy as np

ket0 = np.array([1, 0], dtype=complex)
ket1 = np.array([0, 1], dtype=complex)
plus = (ket0 + ket1) / np.sqrt(2)
minus = (ket0 - ket1) / np.sqrt(2)

def inner(a, b):
    """<a|b>. np.vdot takes the complex conjugate of the first vector: that makes it a bra."""
    return np.vdot(a, b)

print("<0|1> =", inner(ket0, ket1))
print("<+|+> =", round(inner(plus, plus).real, 3))
print("<0|+> =", round(inner(ket0, plus).real, 3))
'''),
md("## TODO 1\nWrite `normalise`. It should return the same state with length 1."),
todo('''
def normalise(v):
    return v   # TODO: divide by the length. The length is the square root of <v|v>
''', '''
def normalise(v):
    return v / np.sqrt(inner(v, v).real)
'''),
code('''
s = normalise(np.array([3, 4j]))
print(s)
check("TODO 1", np.allclose(s, [0.6, 0.8j]))
'''),
md("## TODO 2\nWrite `is_basis`. Two states make an orthonormal basis of one qubit when both have length 1 and their inner product is 0."),
todo('''
def is_basis(a, b):
    return True   # TODO: test the three conditions
''', '''
def is_basis(a, b):
    return bool(np.isclose(inner(a, a), 1) and np.isclose(inner(b, b), 1) and np.isclose(inner(a, b), 0))
'''),
code('''
check("TODO 2", is_basis(plus, minus) and not is_basis(ket0, plus) and not is_basis(2 * ket0, ket1))
'''),
md("## TODO 3\nWrite 0.6|0> + 0.8|1> in the |+>, |-> basis. Each coefficient is one inner product."),
todo('''
state = 0.6 * ket0 + 0.8 * ket1
c_plus = 0    # TODO
c_minus = 0   # TODO
''', '''
state = 0.6 * ket0 + 0.8 * ket1
c_plus = inner(plus, state)
c_minus = inner(minus, state)
'''),
code('''
print("coefficients:", c_plus, c_minus, "  squares add up to", abs(c_plus)**2 + abs(c_minus)**2)
check("TODO 3", np.allclose(c_plus * plus + c_minus * minus, state))
'''),
md("## Homework\n1. Do the same for the basis |i> = (|0> + i|1>)/√2 and |-i> = (|0> - i|1>)/√2. Use `is_basis` first.\n2. Keep this notebook. You will use these functions again."),
])

# ------------------------------------------------------------------ 05
nb("05_measurement_simulator", "Project 5: Build a measurement simulator", 14, 30, "20 Linear operators and eigenvalues", "operators-eigenvalues",
   "You will write a program that measures a qubit many times, and compare the average with the theory.", "", [
CHECK,
code('''
import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)     # a fixed seed: everyone gets the same random numbers

def measure(state, shots):
    """Born rule: the chance of a result is the squared size of its amplitude."""
    p1 = abs(state[1]) ** 2
    ones = int((rng.random(shots) < p1).sum())
    return {"0": shots - ones, "1": ones}

state = np.array([0.6, 0.8])
print(measure(state, 10))
print(measure(state, 1000))
'''),
md("## More shots, better estimate"),
code('''
shots_list = [10, 30, 100, 300, 1000, 3000, 10000]
estimates = [measure(state, n)["1"] / n for n in shots_list]
plt.semilogx(shots_list, estimates, marker="o", label="measured")
plt.axhline(0.64, linestyle="--", color="gray", label="theory 0.64")
plt.xlabel("shots"); plt.ylabel("share of 1"); plt.legend(); plt.grid(True); plt.show()
'''),
md("## TODO 1\nThe observable Z gives +1 for the result 0 and -1 for the result 1. Write a function that finds the average of Z from the counts."),
todo('''
def average_z(counts):
    return 0   # TODO: (number of 0s - number of 1s) / total
''', '''
def average_z(counts):
    total = counts["0"] + counts["1"]
    return (counts["0"] - counts["1"]) / total
'''),
code('''
Z = np.array([[1, 0], [0, -1]])
theory = state @ Z @ state
measured = average_z(measure(state, 20000))
print("theory <Z> =", round(theory, 3), "  from counts =", measured)
check("TODO 1", abs(theory - measured) < 0.03)
'''),
md("## TODO 2\nThe possible results of a measurement are the eigenvalues of its operator. What are the eigenvalues of X? Work them out by hand first."),
todo("my_eigenvalues = []   # TODO: two numbers, smallest first", "my_eigenvalues = [-1, 1]"),
code('''
X = np.array([[0, 1], [1, 0]])
values, vectors = np.linalg.eigh(X)
check("TODO 2", len(my_eigenvalues) == 2 and np.allclose(my_eigenvalues, values))
print("eigenvectors (columns):\\n", vectors.round(3))
'''),
md("## Homework\n1. The eigenvectors are |-> and |+>, up to a sign. Why does the sign not matter?\n2. Quantum dice: use `measure` on |+> three times to make a number from 0 to 7. Make 800 numbers and draw a bar chart."),
])

# ------------------------------------------------------------------ 07
nb("07_two_qubit_simulator", "Project 7: Write your own two-qubit simulator", 19, 35, "29 Make an entangled pair", "entanglement-in-the-lab",
   "You will build a tiny quantum computer simulator in NumPy, then test which states are entangled.", "", [
CHECK,
code('''
import numpy as np

I = np.eye(2)
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
X = np.array([[0, 1], [1, 0]])
CNOT = np.array([[1, 0, 0, 0],     # the first qubit is the control
                 [0, 1, 0, 0],
                 [0, 0, 0, 1],
                 [0, 0, 1, 0]])

def on_first(gate):  return np.kron(gate, I)
def on_second(gate): return np.kron(I, gate)

def show(state):
    for label, a in zip(["00", "01", "10", "11"], state):
        if abs(a) > 1e-9:
            print(f"|{label}>  amplitude {a:+.3f}  chance {abs(a)**2:.2f}")

start = np.array([1, 0, 0, 0])
bell = CNOT @ on_first(H) @ start
show(bell)
'''),
md("Three lines of maths, and you have the Bell pair from Quantum Lab."),
md("## TODO 1\nA two-qubit state [a, b, c, d] can be split into two separate qubits only when a·d - b·c = 0. Write the test."),
todo('''
def is_entangled(state):
    return False   # TODO
''', '''
def is_entangled(state):
    a, b, c, d = state
    return bool(abs(a * d - b * c) > 1e-9)
'''),
code('''
separate = on_first(H) @ on_second(H) @ start
check("TODO 1", is_entangled(bell) and not is_entangled(separate) and not is_entangled(start))
'''),
md("## TODO 2\nMake the state (|01> + |10>)/√2. Start from `bell` and add one gate."),
todo("other_bell = bell   # TODO: apply one more gate", "other_bell = on_second(X) @ bell"),
code('''
show(other_bell)
check("TODO 2", np.allclose(other_bell, np.array([0, 1, 1, 0]) / np.sqrt(2)))
'''),
md("## TODO 3\nHow many amplitudes does a simulator need for 30 qubits? Write a formula, not a number."),
todo("amplitudes = 0   # TODO", "amplitudes = 2 ** 30"),
code('''
print(f"{amplitudes:,} amplitudes, about {amplitudes * 16 / 1e9:.0f} GB of memory")
check("TODO 3", amplitudes == 1_073_741_824)
'''),
md("## Homework\n1. Write a `sample(state, shots)` function that returns counts for two qubits. Run it on `bell`: only 00 and 11 should appear.\n2. Change the shots to 1000 and compare with the shots tab in [Quantum Lab](https://blackholeacademy.com/lab/)."),
])

QK = "qiskit qiskit-aer pylatexenc"
# ------------------------------------------------------------------ 08
nb("08_bell_and_noise_in_qiskit", "Project 8: How fast does noise break a quantum state?", 21, 35, "40 What noise does", "noise",
   "You will write circuits in Qiskit, add errors on purpose, and measure how larger circuits suffer more.", QK, [
CHECK,
code('''
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
import matplotlib.pyplot as plt

bell = QuantumCircuit(2)
bell.h(0)
bell.cx(0, 1)
bell.measure_all()
print(bell.draw())
print("no noise:", AerSimulator().run(bell, shots=1000, seed_simulator=1).result().get_counts())
'''),
md("## Add noise\nEvery gate now fails sometimes, and every reading can flip."),
code('''
def noisy_machine(gate_error, readout_error=0.02):
    m = NoiseModel()
    m.add_all_qubit_quantum_error(depolarizing_error(gate_error / 10, 1), ["h", "x"])   # 1-qubit gates are better
    m.add_all_qubit_quantum_error(depolarizing_error(gate_error, 2), ["cx"])
    m.add_all_qubit_readout_error(ReadoutError([[1 - readout_error, readout_error], [readout_error, 1 - readout_error]]))
    return AerSimulator(noise_model=m)

print("with noise:", noisy_machine(0.03).run(bell, shots=1000, seed_simulator=1).result().get_counts())
'''),
md("01 and 10 should be impossible for a Bell pair. They are the errors."),
md("## TODO 1\nWrite a GHZ state for n qubits: H on qubit 0, then a CNOT from each qubit to the next one."),
todo('''
def ghz(n):
    qc = QuantumCircuit(n)
    # TODO: add one H, then a loop of CNOTs
    qc.measure_all()
    return qc
''', '''
def ghz(n):
    qc = QuantumCircuit(n)
    qc.h(0)
    for q in range(n - 1):
        qc.cx(q, q + 1)
    qc.measure_all()
    return qc
'''),
code('''
def right_share(n, gate_error, shots=2000):
    """Share of runs that read all 0s or all 1s."""
    counts = noisy_machine(gate_error).run(ghz(n), shots=shots, seed_simulator=1).result().get_counts()
    return (counts.get("0" * n, 0) + counts.get("1" * n, 0)) / shots

clean = AerSimulator().run(ghz(4), shots=500, seed_simulator=1).result().get_counts()
check("TODO 1", set(clean) == {"0000", "1111"})
'''),
code('''
sizes = [2, 4, 6, 8, 10]
for e in [0.005, 0.02, 0.05]:
    plt.plot(sizes, [right_share(n, e) for n in sizes], marker="o", label=f"CNOT error {e:.1%}")
plt.xlabel("number of qubits"); plt.ylabel("share of right answers"); plt.ylim(0, 1.05)
plt.legend(); plt.grid(True); plt.show()
'''),
md("Before TODO 1 is done, this chart is flat and means nothing. Run it again after you finish."),
md("## Homework\n1. Set the readout error to 0 and draw the chart again. Which hurts more for 10 qubits: gates or reading?\n2. Write three sentences under the chart: what you expected, what you saw, and why.\n3. Optional: send the Bell circuit to a real IBM machine with the steps in [lesson 42](https://blackholeacademy.com/learn/quantum-computing/real-hardware/)."),
])

# ------------------------------------------------------------------ 09
nb("09_grover_search", "Project 9: Grover's search in Qiskit", 24, 40, "48 Grover search", "grover",
   "Workshop notebook. You will code Grover's search for any target and find out why too many rounds make it worse.", QK, [
CHECK,
code('''
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import matplotlib.pyplot as plt
import numpy as np

sim = AerSimulator()
'''),
md("## Step 1: the oracle\nThe oracle puts a minus sign on one item. For 11, a CZ gate does it."),
code('''
def flip_all_ones(qc):
    """Puts a minus sign on 11...1, for any number of qubits."""
    n = qc.num_qubits
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)

def oracle(qc, target):
    """Puts a minus sign on the target, for example '101'. The leftmost character is the highest qubit."""
    zeros = [q for q, bit in enumerate(reversed(target)) if bit == "0"]
    for q in zeros: qc.x(q)
    flip_all_ones(qc)
    for q in zeros: qc.x(q)
'''),
md("## Step 2: the diffuser\nIt reflects every amplitude about the average."),
code('''
def diffuser(qc):
    n = qc.num_qubits
    qc.h(range(n)); qc.x(range(n))
    flip_all_ones(qc)
    qc.x(range(n)); qc.h(range(n))

def grover(target, rounds):
    qc = QuantumCircuit(len(target))
    qc.h(range(len(target)))
    for _ in range(rounds):
        oracle(qc, target)
        diffuser(qc)
    qc.measure_all()
    return qc

def run(qc, shots=1000):
    return sim.run(qc, shots=shots, seed_simulator=1).result().get_counts()

print(grover("11", 1).draw())
print(run(grover("11", 1)))
'''),
md("## TODO 1\nSearch for the item 01 among four items, with one round."),
todo("counts_01 = run(grover('11', 1))   # TODO: change the target", "counts_01 = run(grover('01', 1))"),
code('''
print(counts_01)
check("TODO 1", counts_01 == {"01": 1000})
'''),
md("## Too many rounds"),
code('''
target = "1011"
rounds = list(range(0, 10))
success = [run(grover(target, r), 2000).get(target, 0) / 2000 for r in rounds]
plt.plot(rounds, success, marker="o")
plt.xlabel("rounds"); plt.ylabel("chance of finding the item"); plt.grid(True); plt.show()
'''),
md("## TODO 2\nFor 16 items, how many rounds are best? Read the first peak from the chart. Compare with (π/4)·√16, rounded down."),
todo("best_rounds = 0   # TODO", "best_rounds = 3"),
code('''
check("TODO 2", best_rounds == int(np.pi / 4 * np.sqrt(16)))
'''),
md("## Homework\n1. Search 32 items (5 qubits). Predict the best number of rounds first.\n2. A normal computer needs about N/2 tries. Draw N/2 and (π/4)·√N on one chart for N up to 1000.\n3. Copy `noisy_machine` from Project 8 and run the two-qubit search on it with a 3% gate error. How often is the answer still right?"),
])

# ------------------------------------------------------------------ 10
nb("10_shor_factor_15", "Project 10: Factor 15 with Shor's algorithm", 26, 40, "54 Factor 15 yourself", "factor-15",
   "Workshop notebook. You will find a period with a quantum circuit and turn it into the factors of 15.", QK, [
CHECK,
code('''
from math import gcd
from fractions import Fraction
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UnitaryGate
from qiskit_aer import AerSimulator
'''),
md("## Step 1: see the period\nThe powers of 7, divided by 15, leave remainders that repeat."),
code('''
print([pow(7, k, 15) for k in range(9)])
'''),
md("The pattern 1, 7, 4, 13 has length 4. This length is the period r. Finding r is the hard part for big numbers, and it is the only part that needs a quantum computer."),
md("## TODO 1\nFrom the period to the factors: use gcd(a^(r/2) - 1, N) and gcd(a^(r/2) + 1, N)."),
todo('''
def factors_from_period(a, r, N):
    if r % 2 == 1:
        return None           # this a does not work: choose another one
    half = pow(a, r // 2, N)
    return (1, N)             # TODO: return the two gcds
''', '''
def factors_from_period(a, r, N):
    if r % 2 == 1:
        return None           # this a does not work: choose another one
    half = pow(a, r // 2, N)
    return (gcd(half - 1, N), gcd(half + 1, N))
'''),
code('''
print(factors_from_period(7, 4, 15))
check("TODO 1", sorted(factors_from_period(7, 4, 15)) == [3, 5])
'''),
md("## Step 2: find the period with a circuit\nThis is phase estimation. The gate multiplies by a, modulo N."),
code('''
def controlled_multiply(a, N, n):
    """If the control qubit is 1, replaces y by a*y mod N. Values y >= N stay as they are."""
    size = 2 ** n
    U = np.zeros((2 * size, 2 * size))
    for y in range(size):
        U[2 * y, 2 * y] = 1                                 # control 0: nothing happens
        new = (a * y) % N if y < N else y
        U[2 * new + 1, 2 * y + 1] = 1                       # control 1: multiply
    return UnitaryGate(U, label=f"x{a} mod {N}")

def inverse_qft(qc, t):
    for q in range(t // 2):
        qc.swap(q, t - 1 - q)
    for j in range(t):
        for m in range(j):
            qc.cp(-np.pi / 2 ** (j - m), m, j)
        qc.h(j)

def period_circuit(a, N, t):
    n = N.bit_length()
    qc = QuantumCircuit(t + n, t)
    qc.h(range(t))
    qc.x(t)                                                 # the work register starts at 1
    for k in range(t):
        qc.append(controlled_multiply(pow(a, 2 ** k, N), N, n), [k] + list(range(t, t + n)))
    inverse_qft(qc, t)
    qc.measure(range(t), range(t))
    return qc

def quantum_period(a, N, t):
    sim = AerSimulator()
    counts = sim.run(transpile(period_circuit(a, N, t), sim), shots=1000, seed_simulator=1).result().get_counts()
    guesses = set()
    for bits, times in sorted(counts.items(), key=lambda kv: -kv[1]):
        value = int(bits, 2)
        r = Fraction(value, 2 ** t).limit_denominator(N).denominator
        works = pow(a, r, N) == 1
        if times > 20:
            print(f"read {value:3d}  = {value}/{2**t}  -> guess r = {r}  {'works' if works else 'does not work'}  ({times} times)")
        if works:
            guesses.add(r)
    return min(guesses)

r = quantum_period(7, 15, 3)
print("period:", r)
'''),
md("Some readings do not work, for example 0. That is normal: you repeat until one works."),
md("## TODO 2\nFactor 15 again, this time with a = 2."),
todo('''
r2 = 1                 # TODO: use quantum_period
answer = (1, 15)       # TODO: use factors_from_period
''', '''
r2 = quantum_period(2, 15, 3)
answer = factors_from_period(2, r2, 15)
'''),
code('''
print("period", r2, " factors", answer)
check("TODO 2", r2 == 4 and sorted(answer) == [3, 5])
'''),
md("## Be honest about this demo\nWe used ordinary code to build the multiply gates, and that only works for tiny numbers. Breaking real RSA needs a large error-corrected quantum computer, which does not exist today."),
md("## Homework\n1. Try a = 14 with N = 15. The period is 2, but do you get useful factors? Explain why.\n2. Factor 21 with a = 2 and t = 9. Expect a period of 6. Then try t = 6: why does it give a wrong period? Hint: 2^t should be at least N².\n3. Read the period-finding part of the [Shor notes](https://chopra15x.github.io/rajans-notebook/notes/shor/)."),
])

# ------------------------------------------------------------------ 11
nb("11_bb84_catch_eve", "Project 11: Catch Eve with BB84", 28, 40, "55 Quantum cryptography", "quantum-cryptography",
   "Workshop notebook. Alice sends Bob a secret key. You will add a spy and catch her from the errors she makes.", QK, [
CHECK,
code('''
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import matplotlib.pyplot as plt

rng = np.random.default_rng(5)
sim = AerSimulator(method="stabilizer")     # fast for circuits made only of H, X and measurement
'''),
md("## One photon per qubit\n- Alice picks a random bit and a random basis (0 = Z, 1 = X) for each photon.\n- Eve may measure the photon on the way, in a random basis.\n- Bob picks a random basis and measures."),
code('''
def send(n, eve_share=0.0):
    """Sends n photons. Eve measures a share of them. Returns Alice's bits and bases, Bob's bases and bits."""
    a_bits, a_bases, b_bases = rng.integers(0, 2, (3, n))
    e_bases = rng.integers(0, 2, n)
    eve_here = rng.random(n) < eve_share
    qc = QuantumCircuit(n, 2 * n)
    for q in range(n):
        if a_bits[q]: qc.x(q)
        if a_bases[q]: qc.h(q)
        if eve_here[q]:                        # Eve measures, and the photon collapses
            if e_bases[q]: qc.h(q)
            qc.measure(q, n + q)
            if e_bases[q]: qc.h(q)
        if b_bases[q]: qc.h(q)
        qc.measure(q, q)
    bits = next(iter(sim.run(qc, shots=1, seed_simulator=int(rng.integers(1e9))).result().get_counts()))
    b_bits = np.array([int(x) for x in reversed(bits)])[:n]
    return a_bits, a_bases, b_bases, b_bits
'''),
md("## TODO 1\nSifting: keep only the photons where Alice and Bob used the same basis."),
todo('''
def sift(a_bits, a_bases, b_bases, b_bits):
    keep = np.ones(len(a_bits), dtype=bool)   # TODO: True only where the two bases match
    return a_bits[keep], b_bits[keep]
''', '''
def sift(a_bits, a_bases, b_bases, b_bits):
    keep = a_bases == b_bases
    return a_bits[keep], b_bits[keep]
'''),
code('''
def error_rate(n, eve_share):
    """The share of kept bits that differ. It is called the QBER."""
    a, b = sift(*send(n, eve_share))
    return float((a != b).mean())

quiet = error_rate(400, 0.0)
print("error rate without Eve:", quiet)
check("TODO 1", quiet == 0)
'''),
md("## Now Eve listens"),
code('''
print("error rate with Eve:", round(np.mean([error_rate(400, 1.0) for _ in range(10)]), 3), " theory: 0.25")
'''),
md("Eve picks the wrong basis half of the time. Then Bob's bit is random, so it is wrong half of the time. 1/2 × 1/2 = 1/4."),
md("## TODO 2\nEach compared bit misses Eve with a chance of 3/4. How many bits must Alice and Bob compare to catch her with a chance of at least 99%?"),
todo("bits_needed = 1   # TODO: find the smallest n with 1 - (3/4)**n >= 0.99", "bits_needed = 17"),
code('''
n = np.arange(1, 31)
plt.plot(n, 1 - 0.75 ** n, marker="."); plt.axhline(0.99, linestyle="--", color="gray")
plt.xlabel("bits compared"); plt.ylabel("chance of catching Eve"); plt.grid(True); plt.show()
check("TODO 2", 1 - 0.75 ** bits_needed >= 0.99 and 1 - 0.75 ** (bits_needed - 1) < 0.99)
'''),
md("## TODO 3\nEve gets careful and measures only half of the photons. What error rate do you expect?"),
todo("expected = None   # TODO: a number from 0 to 1", "expected = 0.125"),
code('''
careful = np.mean([error_rate(400, 0.5) for _ in range(20)])
print("measured:", round(careful, 3))
check("TODO 3", expected is not None and abs(expected - 0.125) < 1e-9)
'''),
md("## Homework\n1. Draw the error rate against Eve's share, from 0 to 1. Is it a straight line?\n2. Real lines have about 1 to 2% errors even without Eve. How would you decide when to throw the key away? Write your rule in two sentences.\n3. Turn 8 sifted bits into a key and use it to encrypt one letter with XOR."),
])

# ------------------------------------------------------------------ 12
nb("12_qml_classifier", "Project 12: Train a one-qubit classifier", 29, 45, "59 VQE and QAOA: circuits with knobs", "vqe-qaoa",
   "Workshop notebook. You will train a single qubit to tell points inside a circle from points outside it.", "pennylane matplotlib", [
CHECK,
code('''
import pennylane as qml
from pennylane import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(3)

def make_data(n):
    X = rng.uniform(-1, 1, (n, 2))
    y = np.where((X ** 2).sum(axis=1) < 2 / np.pi, 1, -1)     # about half of the points are inside
    return np.array(X, requires_grad=False), np.array(y, requires_grad=False)

X_train, y_train = make_data(200)
X_test, y_test = make_data(300)
plt.scatter(*X_train.T, c=y_train, cmap="coolwarm", s=12); plt.axis("equal"); plt.title("training data"); plt.show()
'''),
md("## The model is a circuit\nEach layer turns the qubit by angles made from the data and from weights. The weights are the knobs. The answer is the average of Z: positive means inside."),
code('''
dev = qml.device("default.qubit", wires=1)

@qml.qnode(dev)
def circuit(weights, X):
    for layer in weights:
        qml.RY(layer[0] * X[:, 0] + layer[1], wires=0)
        qml.RZ(layer[2] * X[:, 1] + layer[3], wires=0)
        qml.RY(layer[4] * X[:, 1] + layer[5], wires=0)
    return qml.expval(qml.PauliZ(0))
'''),
md("## TODO 1\nWrite the cost: the average of (prediction - label) squared. A smaller cost means a better model."),
todo('''
def cost(weights, X, y):
    predictions = circuit(weights, X)
    return np.mean(predictions * 0)   # TODO
''', '''
def cost(weights, X, y):
    predictions = circuit(weights, X)
    return np.mean((predictions - y) ** 2)
'''),
code('''
def accuracy(weights, X, y):
    return float(np.mean(np.sign(circuit(weights, X)) == y))

test_weights = np.array(np.random.default_rng(0).normal(0, 1, (2, 6)), requires_grad=True)
by_hand = np.mean((circuit(test_weights, X_train) - y_train) ** 2)
check("TODO 1", abs(cost(test_weights, X_train, y_train) - by_hand) < 1e-9)
'''),
code('''
def train(layers, steps=120):
    weights = np.array(np.random.default_rng(1).normal(0, 1, (layers, 6)), requires_grad=True)
    opt = qml.AdamOptimizer(0.1)
    history = []
    for _ in range(steps):
        weights, c = opt.step_and_cost(lambda w: cost(w, X_train, y_train), weights)
        history.append(float(c))
    return weights, history

weights, history = train(layers=4)
plt.plot(history); plt.xlabel("step"); plt.ylabel("cost"); plt.grid(True); plt.show()
print("test accuracy with 4 layers:", accuracy(weights, X_test, y_test))
'''),
md("## TODO 2\nTrain a model with only 1 layer and compare. Predict first: better or worse?"),
todo("weights_small = None   # TODO: use train(...)", "weights_small, _ = train(layers=1)"),
code('''
if weights_small is not None:
    print("test accuracy with 1 layer:", accuracy(weights_small, X_test, y_test))
check("TODO 2", weights_small is not None and weights_small.shape == (1, 6))
'''),
md("## Compare with a classical method\nAlways do this. Here is a simple one: copy the label of the nearest training point."),
code('''
distances = ((X_test[:, None, :] - X_train[None, :, :]) ** 2).sum(axis=2)
nearest = y_train[np.argmin(distances, axis=1)]
print("nearest neighbour accuracy:", float(np.mean(nearest == y_test)))
'''),
md("The classical method needs no training and does about as well. A small quantum model is a way to learn, not a proof of a quantum advantage."),
md("## Homework\n1. Draw the model's answer over the whole square as a colour map. Where does it make mistakes?\n2. Change the data: put the +1 points in two opposite corners. Train again.\n3. Read PennyLane's [variational classifier](https://pennylane.ai/demos/tutorial_variational_classifier) and list two things it does differently."),
])
# ------------------------------------------------------------------ 13
nb("13_bell_game", "Project 13: Win the Bell game", None, 35, "29 Make an entangled pair", "entanglement-in-the-lab",
   "You will test every ordinary plan for the Bell game (CHSH), then beat all of them with one entangled pair.", QK, [
CHECK,
code('''
from itertools import product
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

sim = AerSimulator()
'''),
md("## The rules\nA referee sends Alice a bit x and Bob a bit y. Each bit is a fair coin. They cannot talk. Alice answers a, Bob answers b.\n\n- If x and y are both 1, they win when their answers are different.\n- Otherwise they win when their answers are the same."),
md("## TODO 1\nWrite the rule as a function. It returns True when they win."),
todo('''
def wins(x, y, a, b):
    return False   # TODO
''', '''
def wins(x, y, a, b):
    if x == 1 and y == 1:
        return a != b
    return a == b
'''),
code('''
check("TODO 1", wins(0, 0, 1, 1) and wins(0, 1, 0, 0) and wins(1, 1, 0, 1) and not wins(1, 1, 1, 1) and not wins(1, 0, 0, 1))
'''),
md("## Try every ordinary plan\nA plan fixes Alice's answer for x = 0 and x = 1, and Bob's answer for y = 0 and y = 1. That is 4 bits, so there are only 16 plans."),
code('''
def score(plan):
    a0, a1, b0, b1 = plan
    return sum(wins(x, y, [a0, a1][x], [b0, b1][y]) for x, y in product([0, 1], repeat=2)) / 4

best = max(score(plan) for plan in product([0, 1], repeat=4))
print("best ordinary plan wins", best)
'''),
md("Tossing coins to choose a plan does not help: an average of plans is never better than the best plan."),
md("## Share an entangled pair\nNow Alice and Bob each hold one qubit of a Bell pair. Each of them turns the qubit by an angle that depends on the question, then measures. `ry(-angle)` before a measurement means: measure along a direction tilted by that angle."),
code('''
def play(x, y, alice, bob, shots=4000):
    """Share of rounds won for one pair of questions."""
    qc = QuantumCircuit(2, 2)
    qc.h(0); qc.cx(0, 1)
    qc.ry(-alice[x], 0)
    qc.ry(-bob[y], 1)
    qc.measure([0, 1], [0, 1])
    counts = sim.run(qc, shots=shots, seed_simulator=1).result().get_counts()
    return sum(n for bits, n in counts.items() if wins(x, y, int(bits[1]), int(bits[0]))) / shots

def quantum_score(alice, bob):
    return float(np.mean([play(x, y, alice, bob) for x, y in product([0, 1], repeat=2)]))

alice = {0: 0, 1: np.pi / 2}
'''),
md("## TODO 2\nChoose Bob's two angles. When Alice and Bob measure along directions that are d apart, they agree with chance cos²(d/2). Bob wants to be close to Alice's direction for three pairs of questions, and far from it when x = y = 1."),
todo("bob = {0: 0, 1: 0}   # TODO: two angles in radians", "bob = {0: np.pi / 4, 1: -np.pi / 4}"),
code('''
for x, y in product([0, 1], repeat=2):
    print(f"x={x} y={y}  won {play(x, y, alice, bob):.3f}")
print("average:", round(quantum_score(alice, bob), 3), "  best ordinary plan:", best)
check("TODO 2", quantum_score(alice, bob) > 0.83)
'''),
md("## TODO 3\nNo choice of angles beats this. Write the best possible score as a formula with `np.cos`."),
todo("limit = 0   # TODO", "limit = np.cos(np.pi / 8) ** 2"),
code('''
print("limit:", round(float(limit), 4))
check("TODO 3", abs(limit - (2 + np.sqrt(2)) / 4) < 1e-9)
'''),
md("## What this does and does not show\nThe pair does not carry a message: Alice's own answer is always a fair coin, whatever Bob does. But no plan made in advance can match the score. A simulator only repeats the maths. Real labs have played this game with real particles and beat 75%."),
md("## Homework\n1. Replace the Bell pair by two separate qubits in the state |00>. What is the best score you can find?\n2. Add noise with `noisy_machine` from Project 8. How much CNOT error can you allow before the score drops below 75%?"),
])

# ------------------------------------------------------------------ 14
nb("14_three_qubit_error_correction", "Project 14: Three-qubit error correction", None, 35, "40 What noise does", "noise",
   "You will protect one qubit with two helpers, and find out when that helps and when it does not.", QK, [
CHECK,
code('''
from itertools import product
import numpy as np
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, pauli_error

ANGLE = np.pi / 4          # the state to protect: a tilted qubit, chance of 1 is about 14.6%
'''),
md("## TODO 1\nEncode. Copy the 0 or 1 of qubit 0 to qubits 1 and 2 with two CNOTs. This turns a|0> + b|1> into a|000> + b|111>. It is not a copy of the state: the three qubits are entangled."),
todo('''
def encode(qc):
    pass   # TODO: two CNOTs
''', '''
def encode(qc):
    qc.cx(0, 1)
    qc.cx(0, 2)
'''),
code('''
test = QuantumCircuit(3); test.x(0); encode(test)
check("TODO 1", abs(Statevector(test).data[7]) > 0.999)
'''),
md("## TODO 2\nDecode and correct. Undo the encoding with the same two CNOTs. Now qubits 1 and 2 tell you what went wrong. If both are 1, qubit 0 was the one that flipped: a gate with two controls, `qc.ccx(1, 2, 0)`, flips it back."),
todo('''
def correct(qc):
    pass   # TODO: two CNOTs, then one ccx
''', '''
def correct(qc):
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.ccx(1, 2, 0)
'''),
code('''
def survives(flips):
    """Is qubit 0 back in its state after these three qubits were flipped (1) or not (0)?"""
    qc = QuantumCircuit(3)
    qc.ry(ANGLE, 0); encode(qc)
    for q, f in enumerate(flips):
        if f: qc.x(q)
    correct(qc)
    qc.ry(-ANGLE, 0)                                 # undo the first turn: qubit 0 must read 0
    return bool(Statevector(qc).probabilities([0])[0] > 0.999)

for flips in product([0, 1], repeat=3):
    print("flipped:", flips, " saved" if survives(flips) else " LOST")
check("TODO 2", all(survives(f) == (sum(f) <= 1) for f in product([0, 1], repeat=3)))
'''),
md("One flip is always repaired. Two or three flips are not."),
md("## TODO 3\nEach qubit flips with chance p. The code fails when two or three of them flip. Write that chance as a formula."),
todo('''
def failure(p):
    return p   # TODO: three ways to flip exactly two, plus one way to flip all three
''', '''
def failure(p):
    return 3 * p**2 * (1 - p) + p**3
'''),
code('''
check("TODO 3", abs(failure(0.1) - 0.028) < 1e-9 and abs(failure(0.5) - 0.5) < 1e-9)
'''),
md("## Measure it\nThe simulator now flips qubits at random. The flip happens on the `id` gates."),
code('''
def measured_failure(p, shots=20000):
    noise = NoiseModel()
    noise.add_all_qubit_quantum_error(pauli_error([("X", p), ("I", 1 - p)]), ["id"])
    qc = QuantumCircuit(3, 1)
    qc.x(0); encode(qc)
    qc.id([0, 1, 2])
    correct(qc)
    qc.measure(0, 0)                                  # should read 1
    counts = AerSimulator(noise_model=noise).run(qc, shots=shots, seed_simulator=1).result().get_counts()
    return counts.get("0", 0) / shots

ps = np.linspace(0, 0.6, 13)
plt.plot(ps, ps, linestyle="--", color="gray", label="one qubit, no code")
plt.plot(ps, [failure(p) for p in ps], label="three qubits, your formula")
plt.plot(ps, [measured_failure(p) for p in ps], "o", label="three qubits, measured")
plt.xlabel("chance that a qubit flips"); plt.ylabel("chance of losing the state"); plt.legend(); plt.grid(True); plt.show()
'''),
md("The code helps only while p is below one half. Then a smaller p gives a much smaller failure."),
md("## Be honest about this code\nIt repairs X errors, the flips. It does nothing against Z errors, the phase flips. Our encoding and correction gates were also perfect here, and on a real chip they are not. Real error correction uses larger codes that handle both kinds of error."),
md("## Homework\n1. Put a Z instead of an X on one qubit. Is the state saved?\n2. Add H on all three qubits after `encode`, and H on all three before `correct`. Which errors does the code repair now?"),
])

# ------------------------------------------------------------------ 15
nb("15_factor_21", "Project 15: Factor 21", None, 40, "54 Factor 15 yourself", "factor-15",
   "You will find out how many counting qubits a period needs, and use that to factor 21.", QK, [
CHECK,
code('''
from math import gcd
from fractions import Fraction
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UnitaryGate
from qiskit_aer import AerSimulator

N, a = 21, 2
sim = AerSimulator()
'''),
md("The gates below are the same as in Project 10: a controlled multiplication, and the inverse QFT."),
code('''
def controlled_multiply(a, N, n):
    """If the control qubit is 1, replaces y by a*y mod N. Values y >= N stay as they are."""
    size = 2 ** n
    U = np.zeros((2 * size, 2 * size))
    for y in range(size):
        U[2 * y, 2 * y] = 1
        new = (a * y) % N if y < N else y
        U[2 * new + 1, 2 * y + 1] = 1
    return UnitaryGate(U, label=f"x{a} mod {N}")

def inverse_qft(qc, t):
    for q in range(t // 2):
        qc.swap(q, t - 1 - q)
    for j in range(t):
        for m in range(j):
            qc.cp(-np.pi / 2 ** (j - m), m, j)
        qc.h(j)

def readings(a, N, t, shots=1000):
    """Runs the period circuit with t counting qubits. Returns {number read: times}."""
    n = N.bit_length()
    qc = QuantumCircuit(t + n, t)
    qc.h(range(t)); qc.x(t)
    for k in range(t):
        qc.append(controlled_multiply(pow(a, 2 ** k, N), N, n), [k] + list(range(t, t + n)))
    inverse_qft(qc, t)
    qc.measure(range(t), range(t))
    counts = sim.run(transpile(qc, sim), shots=shots, seed_simulator=1).result().get_counts()
    return {int(bits, 2): times for bits, times in counts.items()}
'''),
md("## TODO 1\nA reading is close to a multiple of 2^t / r. To tell the possible periods apart, 2^t should be at least N². What is the smallest t for N = 21?"),
todo("t = 6   # TODO: change this number", "t = 9"),
code('''
print("2^t =", 2 ** t, "  N^2 =", N ** 2)
check("TODO 1", 2 ** t >= N ** 2 and 2 ** (t - 1) < N ** 2)
'''),
md("## TODO 2\nTurn one reading into a guess for the period. Write value / 2^t as a fraction with a denominator below N. `Fraction(value, 2 ** t).limit_denominator(N - 1)` does that. The guess is its `.denominator`."),
todo('''
def guess_period(value, t):
    return 1   # TODO
''', '''
def guess_period(value, t):
    return Fraction(value, 2 ** t).limit_denominator(N - 1).denominator
'''),
code('''
def most_common(t, top=6):
    got = readings(a, N, t)
    for value, times in sorted(got.items(), key=lambda kv: -kv[1])[:top]:
        r = guess_period(value, t)
        print(f"read {value:3d} of {2**t}  ({times} times)  -> guess {r:2d}  {'works' if pow(a, r, N) == 1 else 'does not work'}")

most_common(t)
check("TODO 2", guess_period(85, 9) == 6 and guess_period(171, 9) == 3)
'''),
md("Some readings give 1, 2 or 3. These are 0/6, 3/6 and 2/6 after cancelling, so they hide the 6. That is normal: run again until a guess works."),
md("## What goes wrong with 6 counting qubits?"),
code('''
most_common(6)
'''),
md("With 2^6 = 64 the reading 11 means 11/64. The nearest simple fraction is not 1/6, so the guess is wrong. The circuit is fine. The ruler is too coarse."),
md("## TODO 3\nThe period is 6, so 2^6 leaves remainder 1. Use gcd(2^3 - 1, 21) and gcd(2^3 + 1, 21)."),
todo("factors = (1, 21)   # TODO", "factors = (gcd(2**3 - 1, 21), gcd(2**3 + 1, 21))"),
code('''
print(factors)
check("TODO 3", sorted(factors) == [3, 7])
'''),
md("## Be honest about this demo\nWe built the multiply gates by working out every product in advance. For 21 that is easy. For a number used in real encryption it is impossible, and the clever way to do it needs a large error-corrected machine. Nothing here is a threat to anyone's password."),
md("## Homework\n1. Try a = 8. Its period is 2. How many counting qubits do you need now, and do you still get 3 and 7?\n2. Try a = 4. Its period is 3. Why does the last step fail?"),
])
print("built", len(os.listdir(OUT)))
