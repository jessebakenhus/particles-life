import numpy as np
import pytest

from particles_life.domain.model import Particles, SimulationParameter
from particles_life.domain.simulation import ABSTOSSRATE, Simulation

# werden bereits in der init teilweise getestet, trotzdem implementiert wegen Vollständigkeit


def test_negative_partikelzahl_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(n_particles=-5)


def test_keine_partikelzahl_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(n_particles=0)


def test_negative_typen_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(n_types=-1)


def test_keine_typen_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(n_types=0)


def test_particles_form():
    params = SimulationParameter(n_particles=10, seed=1)
    p = Particles(params)
    assert p.positions.shape == (2, 10)
    assert p.velocities.shape == (2, 10)


# wichtig für Interaktionsmatrix, da über Indizes angesprochen


def test_typen_liegen_im_bereich():
    params = SimulationParameter(n_particles=100, n_types=3, seed=1)
    p = Particles(params)
    assert p.types.min() >= 0
    assert p.types.max() < 3


# wichtig für Reproduzierbarkeit


def test_gleicher_seed_gleiche_positionen():
    a = Particles(SimulationParameter(n_particles=10, seed=42))
    b = Particles(SimulationParameter(n_particles=10, seed=42))
    assert (a.positions == b.positions).all()


def test_unterschiedlicher_seed_unterschiedliche_positionen():
    a = Particles(SimulationParameter(n_particles=10, seed=42))
    b = Particles(SimulationParameter(n_particles=10, seed=1))
    assert (a.positions != b.positions).all()


def test_partikel_liegen_in_welt():
    a = Particles(SimulationParameter(n_particles=100, world_size=100))
    assert (a.positions >= 0).all()
    assert (a.positions < 100).all()


def test_eigene_matrix_bleibt_erhalten():
    matrix = [[1.0, -0.5], [0.3, 0.8]]
    p = Particles(
        SimulationParameter(n_particles=5, n_types=2, interaction_matrix=matrix)
    )
    assert (p.interaction_matrix == np.array(matrix)).all()


def test_keine_weltgroesse_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(world_size=0)


def test_negative_weltgroesse_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(world_size=-1.0)


def test_kein_zeitschritt_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(time_step=0)


def test_negativer_zeitschritt_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(time_step=-0.01)


def test_kein_mindestabstand_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(min_distance=0)


def test_negative_reibung_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(friction=-0.1)


# Grenzwert: friction * time_step == 1 ist schon ungültig
def test_zu_grosse_reibung_wirft_fehler():
    with pytest.raises(ValueError):
        SimulationParameter(friction=1.0, time_step=1.0)


def test_defaults_sind_gueltig():
    SimulationParameter()


def test_werte_werden_gespeichert():
    params = SimulationParameter(
        n_particles=5, n_types=2, world_size=10.0, seed=3, friction=0.5, time_step=0.02
    )
    assert params.n_particles == 5
    assert params.n_types == 2
    assert params.world_size == 10.0
    assert params.seed == 3
    assert params.friction == 0.5
    assert params.time_step == 0.02


# weitere Tests für Particles


def test_anfangsgeschwindigkeit_ist_null():
    p = Particles(SimulationParameter(n_particles=10, seed=1))
    assert (p.velocities == 0).all()


def test_types_form():
    p = Particles(SimulationParameter(n_particles=10, seed=1))
    assert p.types.shape == (10,)


def test_zufallsmatrix_form_und_bereich():
    p = Particles(SimulationParameter(n_particles=10, n_types=5, seed=1))
    assert p.interaction_matrix.shape == (5, 5)
    assert (p.interaction_matrix >= -1).all()
    assert (p.interaction_matrix <= 1).all()


def test_gleicher_seed_gleiche_typen_und_matrix():
    a = Particles(SimulationParameter(n_particles=10, seed=42))
    b = Particles(SimulationParameter(n_particles=10, seed=42))
    assert (a.types == b.types).all()
    assert (a.interaction_matrix == b.interaction_matrix).all()


def test_ohne_seed_unterschiedliche_positionen():
    a = Particles(SimulationParameter(n_particles=10))
    b = Particles(SimulationParameter(n_particles=10))
    assert (a.positions != b.positions).any()


# Positionen werden überschrieben, damit die Tests nicht vom Zufall abhängen
# P0 liegt bei x=50, P1 bei x=51 (y jeweils 50), weit weg von der Wandkraft


def test_positive_matrix_zieht_partikel_zusammen():
    params = SimulationParameter(
        n_particles=2, n_types=1, interaction_matrix=[[1.0]], seed=1
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 51.0], [50.0, 50.0]])
    sim.step()
    vx = sim.particles.velocities[0]
    assert vx[0] > 0  # P0 bewegt sich nach rechts, auf P1 zu
    assert vx[1] < 0  # P1 bewegt sich nach links, auf P0 zu


def test_negative_matrix_stoesst_partikel_ab():
    params = SimulationParameter(
        n_particles=2, n_types=1, interaction_matrix=[[-1.0]], seed=1
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 51.0], [50.0, 50.0]])
    sim.step()
    vx = sim.particles.velocities[0]
    assert vx[0] < 0  # gleiches ÜPrinzip wie dadrüber
    assert vx[1] > 0


# matrix[typ_i, typ_j] = wie Partikel i auf Partikel j reagiert
def test_asymmetrische_matrix_nur_ein_partikel_bewegt_sich():
    matrix = [[0.0, 0.0], [1.0, 0.0]]
    params = SimulationParameter(
        n_particles=2, n_types=2, interaction_matrix=matrix, seed=1
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 51.0], [50.0, 50.0]])
    sim.particles.types = np.array([0, 1])
    sim.step()
    vx = sim.particles.velocities[0]
    assert vx[0] == 0  # Typ 0 ignoriert Typ 1
    assert vx[1] < 0  # Typ 1 wird von Typ 0 angezogen


def test_ausserhalb_der_reichweite_keine_kraft():
    params = SimulationParameter(
        n_particles=2,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        max_influence_range=2.0,
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 55.0], [50.0, 50.0]])
    sim.step()
    assert (sim.particles.velocities == 0).all()


def test_partikel_wirkt_nicht_auf_sich_selbst():
    params = SimulationParameter(
        n_particles=1, n_types=1, interaction_matrix=[[1.0]], seed=1
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0], [50.0]])
    sim.step()
    assert (sim.particles.velocities == 0).all()


# Mindestabstand: keine Division durch 0
def test_gleiche_position_bleibt_endlich():
    params = SimulationParameter(
        n_particles=2, n_types=1, interaction_matrix=[[1.0]], seed=1
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 50.0], [50.0, 50.0]])
    sim.step()
    assert np.isfinite(sim.particles.velocities).all()
    assert np.isfinite(sim.particles.positions).all()


def test_beschleunigung_entspricht_formel():
    params = SimulationParameter(
        n_particles=2,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        decay=3.0,
        friction=0.0,
        time_step=0.01,
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 52.0], [50.0, 50.0]])
    sim.step()
    dx = 50.0 - 52.0
    d = abs(dx)
    w = np.cos(d) * np.exp(-d / 3.0)
    erwartet = w * (-1 / d**3 * dx) * 0.01
    vx = sim.particles.velocities[0]
    assert vx[0] == pytest.approx(erwartet)
    # P1 hat dx = +2, also umgekehrtes Vorzeichen
    assert vx[1] == pytest.approx(-erwartet)


def test_impulserhaltung_bei_symmetrischer_matrix():
    params = SimulationParameter(
        n_particles=2, n_types=1, interaction_matrix=[[1.0]], seed=1
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0, 51.0], [50.0, 50.0]])
    sim.step()
    assert sim.particles.velocities.sum(axis=1) == pytest.approx([0.0, 0.0], abs=1e-12)


def test_ohne_reibung_bleibt_geschwindigkeit_erhalten():
    params = SimulationParameter(
        n_particles=1,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        friction=0.0,
        time_step=0.01,
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0], [50.0]])
    sim.particles.velocities = np.array([[2.0], [0.0]])
    sim.step()
    assert sim.particles.velocities[0, 0] == pytest.approx(2.0)


def test_reibung_daempft_geschwindigkeit():
    params = SimulationParameter(
        n_particles=1,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        friction=10.0,
        time_step=0.01,
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0], [50.0]])
    sim.particles.velocities = np.array([[2.0], [0.0]])
    sim.step()
    # (1 - 10 * 0.01) * 2 = 1.8
    assert sim.particles.velocities[0, 0] == pytest.approx(1.8)


# Position wird mit der neuen Geschwindigkeit berechnet
def test_position_nutzt_neue_geschwindigkeit():
    params = SimulationParameter(
        n_particles=1,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        friction=10.0,
        time_step=0.01,
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[50.0], [50.0]])
    sim.particles.velocities = np.array([[2.0], [0.0]])
    x_alt = sim.particles.positions[0, 0]
    sim.step()
    assert sim.particles.positions[0, 0] == pytest.approx(x_alt + 1.8 * 0.01)


def test_step_behaelt_form():
    sim = Simulation(SimulationParameter(n_particles=10, seed=1))
    sim.step()
    assert sim.particles.positions.shape == (2, 10)
    assert sim.particles.velocities.shape == (2, 10)


def test_gleicher_seed_gleicher_verlauf():
    a = Simulation(SimulationParameter(n_particles=20, seed=7))
    b = Simulation(SimulationParameter(n_particles=20, seed=7))
    for i in range(5):
        a.step()
        b.step()
    assert (a.particles.positions == b.particles.positions).all()


def sim_mit_partikel(position, geschwindigkeit):
    # Hilfsfunktion, um nicht immer Simulation neu zu erstellen:
    # ein einzelnes Partikel, Welt 0..10, keine Reibung, keine Kraft auf sich selbst, keine Wandkraft
    params = SimulationParameter(
        n_particles=1,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        world_size=10.0,
        friction=0.0,
        time_step=0.01,
        max_influence_range=0.0,  # keine Wandkraft, nur Reflexion testen
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[position[0]], [position[1]]])
    sim.particles.velocities = np.array([[geschwindigkeit[0]], [geschwindigkeit[1]]])
    return sim


def test_linke_wand_spiegelt_x():
    sim = sim_mit_partikel((0.01, 5.0), (-2.0, 1.0))
    sim.step()
    # x wäre -0.01 -> gespiegelt 0.01, vx dreht um, y und vy bleiben normal
    assert sim.particles.positions[:, 0] == pytest.approx([0.01, 5.01])
    assert sim.particles.velocities[:, 0] == pytest.approx([2.0, 1.0])


def test_rechte_wand_spiegelt_x():
    sim = sim_mit_partikel((9.99, 5.0), (2.0, 1.0))
    sim.step()
    # x wäre 10.01 -> gespiegelt 9.99
    assert sim.particles.positions[:, 0] == pytest.approx([9.99, 5.01])
    assert sim.particles.velocities[:, 0] == pytest.approx([-2.0, 1.0])


def test_untere_wand_spiegelt_y():
    sim = sim_mit_partikel((5.0, 0.01), (1.0, -2.0))
    sim.step()
    assert sim.particles.positions[:, 0] == pytest.approx([5.01, 0.01])
    assert sim.particles.velocities[:, 0] == pytest.approx([1.0, 2.0])


def test_obere_wand_spiegelt_y():
    sim = sim_mit_partikel((5.0, 9.99), (1.0, 2.0))
    sim.step()
    assert sim.particles.positions[:, 0] == pytest.approx([5.01, 9.99])
    assert sim.particles.velocities[:, 0] == pytest.approx([1.0, -2.0])


def test_ecke_spiegelt_beide_richtungen():
    sim = sim_mit_partikel((0.01, 0.01), (-2.0, -2.0))
    sim.step()
    assert sim.particles.positions[:, 0] == pytest.approx([0.01, 0.01])
    assert sim.particles.velocities[:, 0] == pytest.approx([2.0, 2.0])


def test_wandkraft_drueckt_nach_innen():
    params = SimulationParameter(
        n_particles=1,
        n_types=1,
        interaction_matrix=[[1.0]],
        seed=1,
        friction=0.0,
        time_step=0.01,
    )
    sim = Simulation(params)
    sim.particles.positions = np.array([[0.5], [50.0]])
    sim.step()
    erwartet = ABSTOSSRATE * (params.max_influence_range - 0.5) * 0.01
    assert sim.particles.velocities[:, 0] == pytest.approx([erwartet, 0.0])


# Nahabstoßung: unter min_distance stoßen sich Partikel immer ab
def test_nahabstossung_trotz_anziehender_matrix():
    params = SimulationParameter(
        n_particles=2, n_types=1, interaction_matrix=[[1.0]], seed=1
    )
    sim = Simulation(params)
    # Der Abstand ist 0.3 und somit kleiner als min_distance von 0.5
    sim.particles.positions = np.array([[50.0, 50.3], [50.0, 50.0]])
    sim.step()
    vx = sim.particles.velocities[0]
    assert vx[0] < 0  # P0 wird nach links weggedrückt
    assert vx[1] > 0  # P1 nach rechts


def test_nahabstossung_unabhaengig_vom_vorzeichen_von_w():
    params = SimulationParameter(
        n_particles=2,
        n_types=1,
        interaction_matrix=[[-1.0]],
        seed=1,
        min_distance=2.0,
    )
    sim = Simulation(params)
    # Abstand 1.8: cos(1.8) < 0, ohne festes w wäre m * w > 0 -> Anziehung
    sim.particles.positions = np.array([[50.0, 51.8], [50.0, 50.0]])
    sim.step()
    vx = sim.particles.velocities[0]
    assert vx[0] < 0
    assert vx[1] > 0
