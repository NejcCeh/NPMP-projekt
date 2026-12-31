import matplotlib.pyplot as plt
from models import create_ffl_chain


# Vzpostavitev sestavljenih vezij
circuits = {
    "AND-AND": create_ffl_chain(["AND", "AND"]),
    "AND-OR": create_ffl_chain(["AND", "OR"]),
    "OR-AND": create_ffl_chain(["OR", "AND"]),
    "OR-OR": create_ffl_chain(["OR", "OR"])
}

# Numerična simulacija sestavljenih vezij
results = {}

for name, model in circuits.items():
    results[name] = model.simulate(
        0, 70, 1401,
        ["time", "X", "[Y1]", "[Z1]", "[Y2]", "[Z2]"]
    )

# Časovni poteki vseh proteinov v posameznih sestavljenih vezjih
fig, axes = plt.subplots(
    2, 2, figsize=(14, 10), sharex=True, sharey=True
)

for ax, (name, result) in zip(axes.flat, results.items()):

    ax.step(
        result[:, 0], result[:, 1],
        where="post", label="X"
    )

    ax.plot(result[:, 0], result[:, 2], label="Y1")
    ax.plot(result[:, 0], result[:, 3], label="Z1")
    ax.plot(result[:, 0], result[:, 4], label="Y2")
    ax.plot(result[:, 0], result[:, 5], label="Z2", linewidth=2.5)

    ax.set_title(f"FFL {name}")
    ax.set_xlabel("Čas [h]")
    ax.set_ylabel("Koncentracija [nM]")

    ax.legend()
    ax.grid(alpha=0.3)

plt.tight_layout()
fig.savefig("img/graf2.png", dpi=300, bbox_inches="tight")

# Primerjava končnih izhodov vseh štirih vezij na skupnem grafu
fig_compare, ax = plt.subplots(figsize=(12, 6))

# Vhodni signal
ax.step(
    results["AND-AND"][:, 0], results["AND-AND"][:, 1],
    where="post", label="X", color="black", linestyle="--"
)

# Končni izhodi posameznih vezij
for name, result in results.items():
    ax.plot(
        result[:, 0], result[:, 5],
        label=name, linewidth=2
    )

ax.set_title("Primerjava izhodov sestavljenih vezij FFL")
ax.set_xlabel("Čas [h]")
ax.set_ylabel("Koncentracija [nM]")

ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
fig_compare.savefig("img/graf3.png", dpi=300, bbox_inches="tight")

plt.show()
