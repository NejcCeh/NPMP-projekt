import matplotlib.pyplot as plt
from models import create_ffl_model


# Vzpostavitev modelov
ffl_and = create_ffl_model("AND")
ffl_or = create_ffl_model("OR")


# Numerična simulacija obeh motivov pri enakem vhodu in parametrih
result_and = ffl_and.simulate(
    0, 70, 1401,
    ["time", "X", "[Y]", "[Z]"]
)

result_or = ffl_or.simulate(
    0, 70, 1401,
    ["time", "X", "[Y]", "[Z]"]
)


# Primerjava časovnih potekov vhoda, vmesnega proteina in izhoda
fig, axes = plt.subplots(
    1, 2, figsize=(14, 5), sharey=True
)

for ax, result, logic in zip(
    axes,
    [result_and, result_or],
    ["AND", "OR"]
):

    ax.step(
        result[:, 0], result[:, 1],
        where="post", label="X"
    )

    ax.plot(result[:, 0], result[:, 2], label="Y")
    ax.plot(result[:, 0], result[:, 3], label="Z")

    ax.set_title(f"C1-FFL {logic}")
    ax.set_xlabel("Čas [h]")
    ax.set_ylabel("Koncentracija [nM]")

    ax.legend()
    ax.grid(alpha=0.3)

plt.tight_layout()
plt.show()
