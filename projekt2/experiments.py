import numpy as np

from models import create_ffl_model, create_ffl_chain

from metrics import (
    measure_response,
    pulse_response,
    interruption_response
)

'''Simulira posamezni motiv ali verigo z enotnimi nastavitvami vzorčenja.'''
def simulate(logics, events=None, t_end=70,
             delta_y=0.2, k_yz=4):

    # Izberemo model in stolpce tako, da je končni izhod vedno zadnji.
    if len(logics) == 1:
        model = create_ffl_model(logics[0], events)
        selections = ["time", "X", "[Y]", "[Z]"]

    # Pri verigi vključimo tudi vmesne proteine vseh motivov.
    else:
        model = create_ffl_chain(list(logics), events)
        selections = ["time", "X"]

        for i in range(1, len(logics) + 1):
            selections.extend([f"[Y{i}]", f"[Z{i}]"])

    model.delta_Y = delta_y
    model.K_YZ = k_yz

    return np.asarray(
        model.simulate(
            0, t_end,
            round(t_end / 0.05) + 1,
            selections
        )
    )


def reference_output(logics, delta_y=0.2, k_yz=4):

    # Dolgotrajen vklop določi referenčno koncentracijo za normalizacijo.
    result = simulate(
        logics,
        events=[(5, 10)],
        t_end=200,
        delta_y=delta_y,
        k_yz=k_yz
    )

    z = result[:, -1]

    # Zadnjih 10 ur primerjamo s končno vrednostjo in preverimo ustalitev.
    if not np.allclose(z[-201:], z[-1], rtol=1e-4, atol=1e-6):
        raise ValueError("Output has not reached steady state")

    return z[-1]


def test_pulses(logics, delta_y=0.2, k_yz=4):

    # Za vsako trajanje izmerimo največji normalizirani odziv po vklopu.
    z_ref = reference_output(logics, delta_y, k_yz)

    durations = np.arange(0.5, 20.5, 0.5)
    responses = []

    for duration in durations:

        result = simulate(
            logics,
            events=[
                (5, 10),
                (5 + duration, 0)
            ],
            t_end=100,
            delta_y=delta_y,
            k_yz=k_yz
        )

        peak = pulse_response(result, z_ref)

        responses.append(peak)

    return durations, np.array(responses)


def test_interruptions(logics, delta_y=0.2, k_yz=4):

    # Po dolgem vklopu signal prekinemo in izmerimo najmanjši odziv.
    z_ref = reference_output(logics, delta_y, k_yz)

    durations = np.arange(0.5, 20.5, 0.5)
    responses = []

    for duration in durations:

        result = simulate(
            logics,
            events=[
                (5, 10),
                (100, 0),
                (100 + duration, 10)
            ],
            t_end=200,
            delta_y=delta_y,
            k_yz=k_yz
        )

        minimum = interruption_response(
            result,
            z_ref,
            t_start=100
        )

        responses.append(minimum)

    return durations, np.array(responses)


def test_parameter(logic, parameter, values):

    # Za vsako vrednost ponovno uporabimo iste meritve odziva in filtriranja.
    results = []

    for value in values:

        # Privzeti kinetični parametri
        delta_y = 0.2
        k_yz = 4

        # Spreminjamo samo izbrani parameter, drugega ohranimo pri privzeti vrednosti.
        if parameter == "delta_Y":
            delta_y = value

        elif parameter == "K_YZ":
            k_yz = value

        else:
            raise ValueError("Unknown parameter")

        # Referenčna koncentracija za nove parametre
        z_ref = reference_output(
            [logic], delta_y, k_yz
        )

        # Eksperiment 1: Časovni odzivi
        result = simulate(
            [logic],
            delta_y=delta_y,
            k_yz=k_yz
        )

        metrics = measure_response(result, z_ref)

        # Eksperiment 2: Kratkotrajni pulzi
        pulse_durations, pulse_responses = test_pulses(
            [logic], delta_y, k_yz
        )

        # Iz preizkušenih trajanj izberemo prvo, ki doseže polovico reference.
        valid_pulses = pulse_durations[
            pulse_responses >= 0.5
        ]

        min_pulse = (
            valid_pulses[0]
            if len(valid_pulses) > 0
            else np.nan
        )

        # Eksperiment 3: Kratkotrajne prekinitve
        gap_durations, gap_responses = test_interruptions(
            [logic], delta_y, k_yz
        )

        # Izberemo zadnjo preizkušeno prekinitev, pri kateri izhod ostane nad pragom.
        valid_gaps = gap_durations[
            gap_responses >= 0.5
        ]

        max_gap = (
            valid_gaps[-1]
            if len(valid_gaps) > 0
            else np.nan
        )

        results.append({
            "parameter": value,
            "reference_concentration": z_ref,
            "activation_time": metrics["activation_time"],
            "deactivation_time": metrics["deactivation_time"],
            "max_concentration": metrics["max_concentration"],
            "min_pulse": min_pulse,
            "max_gap": max_gap
        })

    return results
