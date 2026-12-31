import numpy as np


def normalize(z, z_ref):
    '''Normalizira izhod glede na referenčno ravnovesno koncentracijo.'''
    if z_ref <= 0:
        raise ValueError("Reference concentration must be positive")

    return z / z_ref

def crossing_time(t, z, threshold, start, end, rising=True):
    '''Poišče prvi prehod čez prag v izbranem časovnem intervalu.'''
    if rising:
        indices = np.where(
            (z[:-1] < threshold) &
            (z[1:] >= threshold)
        )[0]

    else:
        indices = np.where(
            (z[:-1] > threshold) &
            (z[1:] <= threshold)
        )[0]

    for i in indices:

        # Čas prehoda ocenimo z linearno interpolacijo med sosednjima vzorcema.
        crossing = t[i] + (
            (threshold - z[i]) /
            (z[i + 1] - z[i])
        ) * (t[i + 1] - t[i])

        if start <= crossing <= end:
            return crossing

    return np.nan

def measure_response(result, z_ref, t_on=5, t_off=40):
    '''Izračuna zakasnitvi odziva in maksimalno koncentracijo izhoda.'''
    t = result[:, 0]
    # Zadnji stolpec je Z pri posameznem motivu oziroma končni Z v verigi.
    z = result[:, -1]

    z_normalized = normalize(z, z_ref)

    # Prag 0,5 pomeni polovico referenčne ravnovesne koncentracije.
    activation = crossing_time(
        t, z_normalized, 0.5,
        t_on, t_off,
        rising=True
    )

    deactivation = crossing_time(
        t, z_normalized, 0.5,
        t_off, t[-1],
        rising=False
    )

    # Brez zaznane aktivacije deaktivacije ne obravnavamo kot odziv.
    if np.isnan(activation):
        deactivation = np.nan

    return {
        "activation_time": activation - t_on,
        "deactivation_time": deactivation - t_off,
        "max_concentration": np.max(z)
    }

def pulse_response(result, z_ref, t_on=5):
    '''Poišče vrh po vklopu pulza: ta pove, ali je izhod dosegel prag.'''
    t = result[:, 0]
    z = normalize(result[:, -1], z_ref)

    return np.max(z[t >= t_on])

def interruption_response(result, z_ref, t_start):
    '''Poišče minimum po začetku prekinitve: ta pove, ali je izhod ostal nad pragom.'''
    t = result[:, 0]
    z = normalize(result[:, -1], z_ref)

    return np.min(z[t >= t_start])
