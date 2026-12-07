# SPDX-FileCopyrightText: 2026 Festo SE & Co. KG

"""
Multi-channel dispense.

Dispenses different volumes on two channels in a single [`Dispenser.dispense`][Dispenser.dispense]
call. All channels are armed before the valve controller is triggered, so they
fire in parallel.

Run with::

    python examples/dispenser/multi_channel_dispense.py

Construction opens connections to the configured PGVA and VAEM; packaged
addresses are illustrative, not commissioned values. This example applies
pressure and opens two dispensing channels in parallel. Verify the selected
configuration, fluid compatibility, and commissioned limits before connecting
or operating hardware.
"""

from fluid_control import Dispenser, load_example_config


def main() -> None:
    """Dispense water on channels 1 and 2 simultaneously."""
    with Dispenser(config=load_example_config(), component_id="dispenser_1") as dispenser:
        dispenser.dispense(
            {
                1: {"volume": 10.0, "liquid_class": "water"},
                2: {"volume": 15.0, "liquid_class": "water"},
            }
        )


if __name__ == "__main__":
    main()
