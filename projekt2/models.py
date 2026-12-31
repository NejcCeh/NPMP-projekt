import tellurium as te

def signal_events(events=None):
    # Pari (čas, vrednost) določajo spremembe vhoda X v jeziku Antimony.
    # Brez podanih dogodkov uporabimo osnovni vklop in izklop.

    if events is None:
        events = [(5, 10), (40, 0)]

    return "\n".join(
        f"at (time >= {t}): X = {value};"
        for t, value in events
    )

def create_ffl_model(logic, events=None):    # AND množi Hillovi aktivaciji, OR pa združi prispevka obeh regulatorjev.
    """Funkcija ustvari matematični model koherentnega motiva FFL tipa 1 z izbrano logično funkcijo AND ali OR."""
    if logic == "AND":
        regulation = "(X^n / (K_XZ^n + X^n)) * (Y^n / (K_YZ^n + Y^n))"

    elif logic == "OR":
        regulation = "((X / K_XZ)^n + (Y / K_YZ)^n) / (1 + (X / K_XZ)^n + (Y / K_YZ)^n)"

    else:
        raise ValueError("Logic must be AND or OR")

    model = f"""
    model ffl_{logic.lower()}

        species Y, Z;
        var X;

        // Tvorba in razgradnja proteina Y
        J1: -> Y; beta_Y * X^n / (K_XY^n + X^n);
        J2: Y -> ; delta_Y * Y;

        // Tvorba in razgradnja proteina Z
        J3: -> Z; beta_Z * ({regulation});
        J4: Z -> ; delta_Z * Z;

        // Kineticni parametri
        beta_Y = 2;
        beta_Z = 5;

        delta_Y = 0.2;
        delta_Z = 0.5;

        K_XY = 2;
        K_XZ = 2;
        K_YZ = 4;

        n = 2;

        // Zacetne koncentracije
        X = 0;
        Y = 0;
        Z = 0;

        // Vhodni signal
        {signal_events(events)}

    end
    """

    return te.loada(model)


def create_ffl_chain(logics, events=None):
    """Ustvari model zaporedno povezanih koherentnih motivov FFL tipa 1."""
    # Preverjanje vhodnih argumentov
    if not isinstance(logics, list) or not logics:
        raise ValueError("Logics must be a non-empty list")
    
    for logic in logics:
        if logic not in ("AND", "OR"):
            raise ValueError("Logic must be AND or OR")

    # Generiranje imen proteinov posameznih motivov
    species = []
    for i in range(1, len(logics) + 1):
        species.append(f"Y{i}")
        species.append(f"Z{i}")
    
    species_str = ", ".join(species)

    # Generiranje reakcij posameznih motivov
    reactions = []
    for i, logic in enumerate(logics, start=1):
        # Prvi motiv prejme zunanji X, vsak naslednji pa izhod prejšnjega motiva.
        x = "X" if i == 1 else f"Z{i - 1}"
        y = f"Y{i}"
        z = f"Z{i}"

        # Uporabimo enako formulacijo AND oziroma OR kot pri posameznem motivu.
        if logic == "AND":
            regulation = f"({x}^n / (K_XZ^n + {x}^n)) * ({y}^n / (K_YZ^n + {y}^n))"
        
        elif logic == "OR":
            regulation = f"(({x} / K_XZ)^n + ({y} / K_YZ)^n) / (1 + ({x} / K_XZ)^n + ({y} / K_YZ)^n)"

        # Tvorba in razgradnja vmesnega proteina
        reactions.append(f"J1_{i}: -> {y}; beta_Y * {x}^n / (K_XY^n + {x}^n);")
        reactions.append(f"J2_{i}: {y} -> ; delta_Y * {y};")

        # Tvorba in razgradnja izhodnega proteina
        reactions.append(f"J3_{i}: -> {z}; beta_Z * ({regulation});")
        reactions.append(f"J4_{i}: {z} -> ; delta_Z * {z};")

    reactions_str = "\n".join(reactions)

    # Generiranje začetnih koncentracij proteinov
    initial_conditions = []

    for protein in species:
        initial_conditions.append(f"{protein} = 0;")

    initial_conditions_str = "\n".join(initial_conditions)

    # Sestavljanje modela
    model = f"""
    model ffl_chain

        species {species_str};
        var X;

        // Reakcije posameznih motivov
        {reactions_str}

        // Kineticni parametri
        beta_Y = 2;
        beta_Z = 5;

        delta_Y = 0.2;
        delta_Z = 0.5;

        K_XY = 2;
        K_XZ = 2;
        K_YZ = 4;

        n = 2;

        // Zacetne koncentracije
        X = 0;
        {initial_conditions_str}

        // Vhodni signal
        {signal_events(events)}

    end
    """

    return te.loada(model)