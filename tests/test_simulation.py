import pytest
from particles_life.domain.model import SimulationParameter, Particles
import numpy as np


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
    p = Particles(SimulationParameter(n_particles=5, n_types=2, interaction_matrix=matrix))
    assert (p.interaction_matrix == np.array(matrix)).all()

