import tellurium as te


def create_ffl_model(logic):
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
        X_high = 10;
        t_on = 5;
        t_off = 40;

        at (time >= t_on): X = X_high;
        at (time >= t_off): X = 0;

    end
    """

    return te.loada(model)