import numpy as np
import matplotlib.pyplot as plt
from experiments import (simulate, reference_output, test_pulses, test_interruptions)
from metrics import measure_response


# Posamezni in povezani motivi FFL za primerjavo
circuits = {
    "AND": ["AND"],
    "OR": ["OR"],
    "AND-AND": ["AND", "AND"],
    "AND-OR": ["AND", "OR"],
    "OR-AND": ["OR", "AND"],
    "OR-OR": ["OR", "OR"]
}


# Eksperiment 1: Analiza časovnih odzivov posameznih in povezanih motivov FFL
response_results = {}

for name, logics in circuits.items():
    # Določitev referenčne koncentracije
    z_ref = reference_output(logics)

    # Osnovna simulacija
    result = simulate(logics)

    # Izračun metrik
    metrics = measure_response(result, z_ref)

    # Shranjevanje rezultatov
    response_results[name] = {
        "z_ref": z_ref,
        "activation_time": metrics["activation_time"],
        "deactivation_time": metrics["deactivation_time"],
        "max_concentration": metrics["max_concentration"]
    }

# Izpis rezultatov
print("\nEksperiment 1: Analiza časovnih odzivov")
print("-" * 75)

print(
    f"{'Vezje':<12}"
    f"{'Z_ref [nM]':>15}"
    f"{'t_ON [h]':>15}"
    f"{'t_OFF [h]':>15}"
    f"{'Z_max [nM]':>15}"
)

print("-" * 75)

for name, values in response_results.items():
    print(
        f"{name:<12}"
        f"{values['z_ref']:>15.4f}"
        f"{values['activation_time']:>15.2f}"
        f"{values['deactivation_time']:>15.2f}"
        f"{values['max_concentration']:>15.4f}"
    )

print("-" * 75)

# Vizualizacija časov aktivacije in deaktivacije
names = list(response_results.keys())

activation_times = [values["activation_time"] for values in response_results.values()]
deactivation_times = [values["deactivation_time"] for values in response_results.values()]

x = np.arange(len(names))
width = 0.35

fig, ax = plt.subplots(figsize=(12, 6))

bars_on = ax.bar(x - width / 2, activation_times, width, label="Čas aktivacije")
bars_off = ax.bar(x + width / 2, deactivation_times, width, label="Čas deaktivacije")

ax.set_title("Primerjava časovnih odzivov motivov FFL")
ax.set_xlabel("Motiv oz. vezje")
ax.set_ylabel("Čas [h]")
ax.set_xticks(x)
ax.set_xticklabels(names)

ax.bar_label(bars_on, fmt="%.2f", padding=3)
ax.bar_label(bars_off, fmt="%.2f", padding=3)

ax.legend()
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)

plt.tight_layout()
fig.savefig("img/graf4.png", dpi=300, bbox_inches="tight")


# Eksperiment 2: Filtriranje kratkotrajnih vhodnih pulzov
pulse_results = {}

for name, logics in circuits.items():
    # Simulacija različnih trajanj vhodnih pulzov
    durations, responses = test_pulses(logics)

    # Iskanje najkrajšega pulza, ki doseže prag aktivacije
    valid = np.where(responses >= 0.5)[0]

    if len(valid) > 0:
        min_duration = durations[valid[0]]
    else:
        min_duration = np.nan

    # Shranjevanje rezultatov
    pulse_results[name] = {
        "durations": durations,
        "responses": responses,
        "min_duration": min_duration
    }

# Izpis rezultatov
print("\nEksperiment 2: Filtriranje kratkotrajnih vhodnih signalov")
print("-" * 50)

print(
    f"{'Vezje':<12}"
    f"{'Najkrajše trajanje pulza [h]':>35}"
)

print("-" * 50)

for name, values in pulse_results.items():
    print(
        f"{name:<12}"
        f"{values['min_duration']:>35.2f}"
    )

print("-" * 50)

# Vizualizacija filtriranja kratkotrajnih vhodnih signalov
fig, ax = plt.subplots(figsize=(12, 6))

for name, values in pulse_results.items():
    ax.plot(values["durations"], values["responses"], label=name, linewidth=2)

# Prag aktivacije
ax.axhline(y=0.5, color="black", linestyle="--", label="Prag aktivacije")

ax.set_title("Filtriranje kratkotrajnih vhodnih signalov")
ax.set_xlabel("Trajanje vhodnega pulza [h]")
ax.set_ylabel("Maksimalni normalizirani odziv")
ax.set_ylim(0, 1.05)

ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
fig.savefig("img/graf5.png", dpi=300, bbox_inches="tight")


# Eksperiment 3: Filtriranje kratkotrajnih prekinitev vhodnega signala
interruption_results = {}

for name, logics in circuits.items():
    # Simulacija različnih trajanj prekinitev vhodnega signala
    durations, responses = test_interruptions(logics)

    # Iskanje najdaljše prekinitve, pri kateri izhod ostane nad pragom
    valid = np.where(responses >= 0.5)[0]

    if len(valid) > 0:
        max_duration = durations[valid[-1]]
    else:
        max_duration = np.nan

    # Shranjevanje rezultatov
    interruption_results[name] = {
        "durations": durations,
        "responses": responses,
        "max_duration": max_duration
    }

# Izpis rezultatov
print("\nEksperiment 3: Filtriranje kratkotrajnih prekinitev")
print("-" * 50)

print(
    f"{'Vezje':<12}"
    f"{'Najdaljše trajanje prekinitve [h]':>35}"
)

print("-" * 50)

for name, values in interruption_results.items():
    print(
        f"{name:<12}"
        f"{values['max_duration']:>35.2f}"
    )

print("-" * 50)

# Vizualizacija filtriranja kratkotrajnih prekinitev
fig, ax = plt.subplots(figsize=(12, 6))

for name, values in interruption_results.items():
    ax.plot(values["durations"], values["responses"], label=name, linewidth=2)

# Prag deaktivacije
ax.axhline(y=0.5, color="black", linestyle="--", label="Prag deaktivacije")

ax.set_title("Filtriranje kratkotrajnih prekinitev vhodnega signala")
ax.set_xlabel("Trajanje prekinitve [h]")
ax.set_ylabel("Minimalni normalizirani odziv")
ax.set_ylim(0, 1.05)

ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
fig.savefig("img/graf6.png", dpi=300, bbox_inches="tight")
plt.show()