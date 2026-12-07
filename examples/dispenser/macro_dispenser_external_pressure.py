# SPDX-FileCopyrightText: 2026 Festo SE & Co. KG

"""
Select the generator when a component also declares regulator data.

The Configurator-owned consolidated configuration for the selected logical
system declares both ``pressure_generator`` and ``pressure_regulator`` for
``dispenser_1``. Fluid-control currently constructs the PGVA from
``pressure_generator``; it does not automatically consume the regulator
declaration. The file name is retained for source continuity, but this example
demonstrates generator selection only.

Construction opens connections to the selected PGVA and VAEM. The packaged
addresses are illustrative, not commissioned values; do not connect to
hardware until they have been checked and replaced for the target instrument.
Run only after commissioning and safety checks::

    python examples/dispenser/macro_dispenser_external_pressure.py
"""

from fluid_control import Dispenser, load_example_config


def main() -> None:
    """Construct the canonical dispenser through its pressure generator."""
    with Dispenser(config=load_example_config(), component_id="dispenser_1") as dispenser:
        print(f"Selected PGVA at {dispenser.pressure_control_config.ip}:{dispenser.pressure_control_config.port}")


if __name__ == "__main__":
    main()
