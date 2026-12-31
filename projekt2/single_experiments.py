from experiments import simulate, reference_output
from metrics import measure_response
import numpy as np
import matplotlib.pyplot as plt
from experiments import test_pulses
from experiments import test_interruptions
from experiments import test_parameter


# Eksperiment 1: Časovni odzivi posameznih motivov in njihove zakasnitve.
for logic in ["AND", "OR"]:

    # Določitev referenčne koncentracije
    z_ref = reference_output([logic])

    # Osnovna simulacija
    result = simulate([logic])

    # Izračun metrik
    metrics = measure_response(result, z_ref)

    print(f"\nFFL {logic}")
    print(f"Referenčna koncentracija: {z_ref:.4f} nM")
    print(f"Prag aktivacije: {0.5 * z_ref:.4f} nM")
    print(f"Čas aktivacije: {metrics['activation_time']:.2f} h")
    print(f"Čas deaktivacije: {metrics['deactivation_time']:.2f} h")
    print(f"Maksimalna koncentracija: {metrics['max_concentration']:.4f} nM")


# Eksperiment 2: Filtriranje kratkotrajnih pulzov

plt.figure(figsize=(10, 5))

for logic in ["AND", "OR"]:

    durations, responses = test_pulses([logic])

    # Poiščemo pulze, ki aktivirajo izhod
    valid = durations[responses >= 0.5]

    if len(valid) > 0:
        min_duration = valid[0]
    else:
        min_duration = None

    print(f"\nFFL {logic}")
    print(f"Minimalno trajanje pulza: {min_duration} h")

    # Izrišemo maksimalni odziv v odvisnosti od trajanja pulza.
    plt.plot(
        durations,
        responses,
        label=f"FFL {logic}",
        marker="o",
        markersize=3
    )

plt.axhline(
    0.5,
    color="black",
    linestyle="--",
    label="Prag aktivacije"
)

plt.xlabel("Trajanje vhodnega pulza [h]")
plt.ylabel("Maksimalna normalizirana koncentracija Z")
plt.title("Filtriranje kratkotrajnih pulzov")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# Eksperiment 3: Filtriranje kratkotrajnih prekinitev

plt.figure(figsize=(10, 5))

for logic in ["AND", "OR"]:

    durations, responses = test_interruptions([logic])

    # Poiščemo prekinitve, ki jih vezje uspešno filtrira
    valid = durations[responses >= 0.5]

    if len(valid) > 0:
        max_duration = valid[-1]
    else:
        max_duration = None

    print(f"\nFFL {logic}")
    print(f"Maksimalno trajanje prekinitve: {max_duration} h")

    # Izrišemo minimalni odziv v odvisnosti od trajanja prekinitve.
    plt.plot(
        durations,
        responses,
        label=f"FFL {logic}",
        marker="o",
        markersize=3
    )

plt.axhline(
    0.5,
    color="black",
    linestyle="--",
    label="Prag deaktivacije"
)

plt.xlabel("Trajanje prekinitve vhodnega signala [h]")
plt.ylabel("Minimalna normalizirana koncentracija Z")
plt.title("Filtriranje kratkotrajnih prekinitev")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# Eksperiment 4: Vpliv kinetičnih parametrov

parameters = {
    "delta_Y": [0.1, 0.2, 0.4, 0.8],
    "K_YZ": [1, 2, 4, 8]
}

# Rezultate shranimo za izpis in primerjavo metrik na grafih.
parameter_results = {}

for parameter, values in parameters.items():

    parameter_results[parameter] = {}

    for logic in ["AND", "OR"]:

        results = test_parameter(
            logic,
            parameter,
            values
        )

        parameter_results[parameter][logic] = results

        print(f"\nFFL {logic} - parameter {parameter}")

        for r in results:

            print(
                f"Parameter: {r['parameter']}, "
                f"Aktivacija: {r['activation_time']:.2f} h, "
                f"Deaktivacija: {r['deactivation_time']:.2f} h, "
                f"Z_ref: {r['reference_concentration']:.2f} nM, "
                f"Z_max: {r['max_concentration']:.2f} nM, "
                f"Min. pulz: {r['min_pulse']} h, "
                f"Maks. prekinitev: {r['max_gap']} h"
            )

metric_labels = {
    "activation_time": "Čas aktivacije [h]",
    "deactivation_time": "Čas deaktivacije [h]",
    "min_pulse": "Minimalno trajanje pulza [h]",
    "max_gap": "Maksimalno trajanje prekinitve [h]"
}

# Za vsak parameter primerjamo izbrane metrike motivov AND in OR.
for parameter, results in parameter_results.items():

    fig, axes = plt.subplots(
        2, 2, figsize=(12, 9)
    )

    for ax, (metric, label) in zip(
        axes.flat, metric_labels.items()
    ):

        for logic in ["AND", "OR"]:

            x = [
                r["parameter"]
                for r in results[logic]
            ]

            y = [
                r[metric]
                for r in results[logic]
            ]

            ax.plot(
                x,
                y,
                marker="o",
                label=f"FFL {logic}"
            )

        ax.set_xlabel(parameter)
        ax.set_ylabel(label)
        ax.set_title(label)
        ax.legend()
        ax.grid(alpha=0.3)

    fig.suptitle(f"Vpliv parametra {parameter}")

    plt.tight_layout()
    plt.show()
