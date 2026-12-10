# Architektur

## Klassendiagramm

```mermaid
classDiagram
    class Particles {
        +array positions
        +array v_x
        +array v_y
        +str particle_types
        +int particle_count
    }

    class ParticleProperties {
        +int attraction
        +int repulsion
        +str color
    }

    class SimulationService {
        +start_sim()
        +stop_sim()
    }

    class SimulationParameter {
        +int interaction_strength
        +int max_influence_range
        +int friction
        +int time_step
        +int jitter
        +operation1(params) returnType
        -operation2(params)
        -operation3()
    }

    class App {
        +start()
    }

    class SimulationUI {
        +SimulationViewModel viewmodel
    }

    class SimulationViewModel {
        +SimulationService service
    }

    SimulationUI --> SimulationViewModel : viewmodel
    SimulationViewModel --> SimulationService : service
```

## Komponentenübersicht

### `Particles`

Verwaltet den Zustand und die Bewegungsdaten der Partikel in der Simulation.

- **Attribute:**
  - `positions` (`array`)
  - `v_x` (`array`)
  - `v_y` (`array`)
  - `particle_types` (`str`)
  - `particle_count` (`int`)

### `ParticleProperties`

Definiert die physikalischen und visuellen Eigenschaften eines Partikeltyps.

- **Attribute:**
  - `attraction` (`int`)
  - `repulsion` (`int`)
  - `color` (`str`)

### `SimulationParameter`

Konfigurationsparameter für die physikalische Berechnung der Simulation.

- **Attribute:**
  - `interaction_strength` (`int`) — *Interaktionsstärke*
  - `max_influence_range` (`int`) — *max. Einflussreichweite*
  - `friction` (`int`) — *Reibung/Dämpfung*
  - `time_step` (`int`) — *Zeitschritt*
  - `jitter` (`int`) — *Zusatzbewegung*
- **Methoden:**
  - `+ operation1(params): returnType`
  - `- operation2(params)`
  - `- operation3()`

### `SimulationService`

Steuert den Lebenszyklus und die Ausführung der Simulation.

- **Methoden:**
  - `+ start_sim()`
  - `+ stop_sim()`

### `SimulationViewModel`

Bindeglied zwischen der Benutzeroberfläche (`SimulationUI`) und der Simulationslogik (`SimulationService`).

- **Attribute:**
  - `service` (`SimulationService`)

### `SimulationUI`

Repräsentiert die Benutzeroberfläche der Simulation.

- **Attribute:**
  - `viewmodel` (`SimulationViewModel`)

### `App`

Einstiegspunkt der Anwendung.

- **Methoden:**
  - `start()`

## Abweichungen von der Doku

Der Code weicht an vier Stellen von `ParticleLifeMath.tex` ab:

- **Mindestabstand:** Im Nenner steht `max(d, min_distance)³` statt `d³`. So explodieren die Kräfte nicht, wenn sich zwei Partikel fast berühren. Ist besser so in der Praxis, sollte man so lassen
- **Reibung:** Die Geschwindigkeit wird mit `friction` gedämpft. Sollte man in der Mathe Doku ergänzen (Marvin). Mit `friction = 0` stimmt der Code wieder mit der Doku überein.
- **Weltgrenzen:** Partikel prallen an den Wänden von `[0, world_size]` ab
  (Position gespiegelt, Geschwindigkeit in Wandrichtung umgedreht).
  Alternativen wie periodische Ränder oder Klemmen wurden nicht gewählt.
- **Wandkraft:** Zusätzlich zur Reflexion wirkt eine weiche Abstoßung von den Wänden.
  Ist ein Partikel näher als `r = max_influence_range` an einer Wand, bekommt es pro Achse
  die Beschleunigung `k·(r − x)` (linke/untere Wand) bzw. `−k·(x − (L − r))` (rechte/obere Wand),
  mit `k = ABSTOSSRATE = 5.0` und `L = world_size`; in der Mitte ist sie 0.
  So kleben Partikel nicht am Rand, die Reflexion bleibt nur als Absicherung.
  Mit `max_influence_range = 0` ist die Wandkraft aus.