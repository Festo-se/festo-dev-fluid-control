# SPDX-FileCopyrightText: 2026 Festo SE & Co. KG

"""
Aspirate then dispense with a pipettor.

Instantiates a [`Pipettor`][fluid_control.Pipettor] from the bundled example
configuration and performs a simple transfer: aspirate a volume, then dispense it.
Both operations use the same ``liquid_class`` calibration but different processes
(``aspirate`` / ``dispense``) with their own calibrated pressures.

Run with::

    python examples/pipettor/aspirate_dispense.py

Construction opens connections to the configured PGVA and VAEM; packaged
addresses are illustrative, not commissioned values. This example applies
pressure and actuates valves to aspirate and dispense liquid. Verify the
selected configuration, fluid compatibility, and equipment-specific safety
procedures before connecting or operating hardware.
"""

from fluid_control import Pipettor, load_example_config


def main() -> None:
    """Aspirate 50 uL of water on channel 1, then dispense it."""
    with Pipettor(config=load_example_config(), component_id="pipettor_1") as pipettor:
        pipettor.aspirate({1: {"volume": 50.0, "liquid_class": "water"}})
        pipettor.dispense({1: {"volume": 50.0, "liquid_class": "water"}})


if __name__ == "__main__":
    main()
