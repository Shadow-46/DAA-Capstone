import random
import math
import numpy as np
import matplotlib.pyplot as plt


# -----------------------------
# TASK INPUT MODULE
# -----------------------------
def get_tasks():
    choice = int(input("Choose task input method:\n1. Manual Input\n2. Random Generation\nEnter choice: "))

    if choice == 1:
        n = int(input("Enter number of tasks (<=100): "))
        tasks = list(map(int, input("Enter task compute units separated by space: ").split()))
    else:
        n = int(input("Enter number of tasks (<=100): "))
        tasks = [random.randint(5, 50) for _ in range(n)]
        print("Generated Tasks:", tasks)

    return tasks


# -----------------------------
# FREQUENCY OPTIMIZATION
# -----------------------------
def compute_optimal_frequency(alpha, L, H):
    f = 1 / alpha
    f = max(L, min(f, H))
    return f


# -----------------------------
# LPT SCHEDULING
# -----------------------------
def lpt_schedule(tasks, M):

    tasks_sorted = sorted(tasks, reverse=True)

    core_loads = [0] * M
    core_tasks = [[] for _ in range(M)]

    for task in tasks_sorted:
        min_core = core_loads.index(min(core_loads))
        core_tasks[min_core].append(task)
        core_loads[min_core] += task

    return core_tasks, core_loads


# -----------------------------
# PERFORMANCE CALCULATION
# -----------------------------
def compute_metrics(core_loads, beta, f, M, alpha):

    max_load = max(core_loads)

    execution_time = max_load / (beta * f)

    power = M * math.exp(alpha * f)

    energy = power * execution_time

    return execution_time, energy


# -----------------------------
# FREQUENCY SWEEP EXPERIMENT
# -----------------------------
def frequency_sweep(tasks, M, beta, alpha, L, H):

    frequencies = np.linspace(L, H, 10)

    times = []
    energies = []

    for f in frequencies:

        core_tasks, core_loads = lpt_schedule(tasks, M)

        execution_time, energy = compute_metrics(core_loads, beta, f, M, alpha)

        times.append(execution_time)
        energies.append(energy)

    return frequencies, times, energies


# -----------------------------
# GRAPH GENERATION
# -----------------------------
def plot_graphs(freq, times, energies, f_opt):

    # Find index of optimal frequency point
    closest_index = min(range(len(freq)), key=lambda i: abs(freq[i] - f_opt))

    opt_time = times[closest_index]
    opt_energy = energies[closest_index]

    # -----------------------------
    # Execution Time vs Frequency
    # -----------------------------
    plt.figure()

    plt.plot(times, freq, marker='o', label="Frequency Samples")
    plt.scatter(opt_time, f_opt, color='red', s=100, label="Optimal Frequency")

    plt.axhline(f_opt, linestyle='--', color='red')

    plt.annotate(f"Optimal f = {round(f_opt,2)}",
                 (opt_time, f_opt),
                 textcoords="offset points",
                 xytext=(10,10),
                 arrowprops=dict(arrowstyle="->"))

    plt.title("Execution Time vs Frequency")
    plt.xlabel("Execution Time")
    plt.ylabel("Frequency")
    plt.grid(True)
    plt.legend()

    plt.savefig("time_vs_frequency.png")


    # -----------------------------
    # Energy vs Frequency
    # -----------------------------
    plt.figure()

    plt.plot(energies, freq, marker='o', label="Frequency Samples")
    plt.scatter(opt_energy, f_opt, color='red', s=100, label="Optimal Frequency")

    plt.axhline(f_opt, linestyle='--', color='red')

    plt.annotate(f"Optimal f = {round(f_opt,2)}",
                 (opt_energy, f_opt),
                 textcoords="offset points",
                 xytext=(10,10),
                 arrowprops=dict(arrowstyle="->"))

    plt.title("Energy vs Frequency")
    plt.xlabel("Energy")
    plt.ylabel("Frequency")
    plt.grid(True)
    plt.legend()

    plt.savefig("energy_vs_frequency.png")


    # -----------------------------
    # Pareto Tradeoff
    # -----------------------------
    plt.figure()

    plt.plot(times, energies, marker='o', label="Tradeoff Curve")
    plt.scatter(opt_time, opt_energy, color='red', s=100, label="Optimal Frequency")

    plt.annotate("Optimal Operating Point",
                 (opt_time, opt_energy),
                 textcoords="offset points",
                 xytext=(10,10),
                 arrowprops=dict(arrowstyle="->"))

    plt.title("Energy vs Execution Time (Pareto Tradeoff)")
    plt.xlabel("Execution Time")
    plt.ylabel("Energy")
    plt.grid(True)
    plt.legend()

    plt.savefig("pareto_tradeoff.png")

    plt.show()

def adaptive_energy_scheduler(core_loads, M, alpha, L, H):

    sorted_loads = sorted(core_loads)

    prev = 0
    total_energy = 0

    for i in range(len(sorted_loads)):

        k = M - i  # active cores

        duration = sorted_loads[i] - prev

        f = L + (H - L) * ((M - k + 1) / M)

        power = k * math.exp(alpha * f)

        energy = power * duration

        total_energy += energy

        prev = sorted_loads[i]

        print(f"\nPhase {i+1}")
        print("Active Cores:", k)
        print("Frequency:", round(f,3))
        print("Duration:", round(duration,3))
        print("Energy:", round(energy,3))

    return total_energy

# -----------------------------
# MAIN PROGRAM
# -----------------------------
def main():

    print("\n--- Core Conqueror 9000 Scheduler ---\n")

    M = int(input("Enter number of cores: "))
    L = float(input("Enter minimum frequency (L): "))
    H = float(input("Enter maximum frequency (H): "))
    alpha = float(input("Enter alpha parameter: "))
    beta = float(input("Enter beta parameter: "))

    tasks = get_tasks()

    # Optimal frequency
    f_opt = compute_optimal_frequency(alpha, L, H)

    # LPT scheduling
    core_tasks, core_loads = lpt_schedule(tasks, M)

    execution_time, energy = compute_metrics(core_loads, beta, f_opt, M, alpha)

    print("\nOptimal Frequency:", round(f_opt, 3))

    print("\nTask Distribution:")
    for i in range(M):
        print(f"Core {i+1} -> {core_tasks[i]}  Load: {core_loads[i]}")

    print("\nMakespan:", round(execution_time, 3))
    print("Energy:", round(energy, 3))

    # Frequency sweep
    freq, times, energies = frequency_sweep(tasks, M, beta, alpha, L, H)

    print("\n--- Adaptive Scheduler ---")

    adaptive_energy = adaptive_energy_scheduler(core_loads, M, alpha, L, H)

    print("\nAdaptive Total Energy:", round(adaptive_energy,3))

    # Plot graphs
    plot_graphs(freq, times, energies, f_opt)


if __name__ == "__main__":
    main()