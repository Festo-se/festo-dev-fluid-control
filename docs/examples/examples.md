# Dispenser Examples

These examples walk through common dispensing workflows using the `Dispenser` class. They use the configurator package's canonical example configuration; its addresses are illustrative and must be checked before connecting to hardware. See the [Configuration Guide](../configuration/index.md) for the schema.

!!! warning "Hardware operation"
    These snippets can command pressure and valve outputs. Verify the selected
    configuration, fluid compatibility, commissioned pressure limits, and
    equipment-specific safety procedures before connecting or operating hardware.

For aspiration, mixing, and tip handling, see the [Pipettor Examples](pipettor.md).

---

## 1. Loading a Configuration File

Configuration is stored as JSON and passed to `Dispenser` as a plain Python `dict`. Load it with the standard `json` module:

```python
from fluid_control import Dispenser, load_example_config

config = load_example_config()
```

The `component_id` argument selects an entry inside `config["component_config"]["components"]`. Use `dispenser_1` for the two-channel dispenser in the bundled example configuration.

---

## 2. Basic Single-Channel Dispense

Instantiate a `Dispenser`, then call `dispense()` with a dict mapping channel IDs to operation parameters.

```python
from fluid_control import Dispenser, load_example_config

config = load_example_config()

with Dispenser(config=config, component_id="dispenser_1") as dispenser:
    # Dispense 25 µL of water on channel 1
    dispenser.dispense({
        1: {"volume": 25.0, "liquid_class": "water"}
    })
```

`liquid_class` must match a key in the `calibration` section of the config (e.g. `"water"`, `"ethylene-glycol10%"`). The `Dispenser` automatically:

1. Looks up the calibration coefficients for the channel and liquid class.
2. Calculates the required valve opening time in milliseconds.
3. Commands the PGVA to the calibrated dispense pressure.
4. Opens the VAEM valve for the calculated duration.

The following fragments that use an existing `dispenser` assume it is still
open; place them inside a context manager as shown in section 5, or close the
component explicitly when finished.

---

## 3. Multi-Channel Dispense

To dispense across multiple channels simultaneously, add additional channel entries to the dict. All channels are armed before the VAEM is triggered, so they fire in parallel.

```python
dispenser.dispense({
    1: {"volume": 10.0, "liquid_class": "water"},
    2: {"volume": 15.0, "liquid_class": "water"},
})
```

!!! note
    All channels in a single `dispense()` call share one pressure setpoint. When mixing liquid classes with different calibrated pressures, the pressure of the **last** channel processed is applied. In practice, split calls by liquid class if their pressures differ.

---

## 4. Dispensing Multiple Liquid Classes

The `Dispenser` resolves calibration per channel from `liquid_class` in each command. Dispensing different liquid classes requires separate calls if their pressures differ:

```python
# First dispense: water at its calibrated pressure
dispenser.dispense({
    1: {"volume": 20.0, "liquid_class": "water"}
})

# Second dispense: ethylene glycol at its calibrated pressure
dispenser.dispense({
    1: {"volume": 20.0, "liquid_class": "ethylene-glycol10%"}
})
```

To see which liquid classes are configured for the current dispenser:

```python
print(list(dispenser.get_liquid_classes()))
# ['water', 'ethylene-glycol10%', 'third-liquid-class']
```

---

## 5. Using the Context Manager

`Dispenser` supports Python's context manager protocol. This is the recommended pattern when integrating with application code — the context manager ensures the instrument is properly cleaned up on exit, even if an exception is raised.

```python
import json
from fluid_control import Dispenser, load_example_config

config = load_example_config()

with Dispenser(config=config, component_id="dispenser_1") as dispenser:
    dispenser.dispense({
        1: {"volume": 30.0, "liquid_class": "water"}
    })
# Pressure is released and valves are closed on __exit__
```

---

## 6. Checking Instrument Status

`get_status()` returns a snapshot of the pressure controller, valve controller, and internal fluid-control state:

```python
status = dispenser.get_status()
print(status)
# {
#   'pressure': {...},          # PGVA status dict
#   'valve': {...},             # VAEM status dict
#   'fluid_control_status': 0  # 0 = clear, 1 = error, 2 = busy
# }
```

---

## 7. Direct Command (Raw Valve Timing)

`direct_command()` bypasses volume calibration entirely and sends raw pressure and valve-timing values. This is intended for **building calibration data**, not for production dispensing.

```python
from fluid_control import Dispenser, load_example_config

with Dispenser(config=load_example_config(), component_id="dispenser_1") as dispenser:
    # Open channel 1 for 120 ms at 70 mbar
    result = dispenser.direct_command(
        channel_times={1: 120},
        pressure=70,
    )
    print(result)  # OperationResult(code=0, message='Direct command executed successfully')
```

Combine this with a gravimetric balance to measure dispensed volumes at known opening times, then fit the slope/intercept coefficients for your config file.

---

## 8. External Pressure Controller Injection

`Dispenser` accepts caller-created `pressure_control` and `valve_control`
objects. `PressureControl` adapts an application-owned controller that provides
`set_veab()` and `get_veab()`; the injected VAEM and pressure controller remain
caller-owned and must be closed by the application. This pattern is useful for
future external-regulator integration, but the library does not automatically
map the `pressure_regulator` declaration to either object. The selected
component config must still satisfy the current provider contract, including
its `pressure_generator` and `valve` entries.

Injection pattern (the controller instances below must be supplied by the
application; this fragment is not a standalone hardware setup):

```python
from fluid_control import Dispenser, PressureControl, load_example_config

config = load_example_config()

# The application creates and owns these controller instances.
external_pressure_controller = ...  # Provides set_veab() and get_veab().
valve_controller = ...  # An already-created VAEM instance.

with Dispenser(
    config=config,
    component_id="dispenser_1",
    pressure_control=PressureControl(external_pressure_controller),
    valve_control=valve_controller,
) as dispenser:
    dispenser.dispense({1: {"volume": 25.0, "liquid_class": "water"}})
```

The provider-backed example
[`examples/dispenser/macro_dispenser_external_pressure.py`](../../examples/dispenser/macro_dispenser_external_pressure.py)
currently demonstrates construction through the configured `pressure_generator`;
it does not implement automatic integration with `pressure_regulator`.

---

## 9. Updating Calibration at Runtime

Calibration can be replaced without re-instantiating the `Dispenser`. `set_new_calibration()` accepts a calibration dict in the same format as the config file's `"calibration"` key:

```python
new_calibration = {
    "water": {
        "dispense": {
            "flow_coefficients": {
                "1": {"channel_index_coeff": 0.0, "flow_offset": 0.84}
            },
            "volume_offset_coefficients": {
                "1": {"channel_index_coeff": 0.31, "volume_offset": -4.9}
            },
            "parameters": {"pressure": 70}
        }
    }
}

dispenser.set_new_calibration(new_calibration)
```

All internal timing functions are rebuilt immediately from the new coefficients.

---

## 10. Iterating Over Channels

`Dispenser` implements `__iter__` and `__contains__`, so you can iterate over active channels or check membership:

```python
# Print all active channels
for channel in dispenser:
    print(f"Channel {channel} is active")

# Check whether a channel is configured
if 1 in dispenser:
    dispenser.dispense({1: {"volume": 10.0, "liquid_class": "water"}})
```

The total number of fluid channels is available via `len()`:

```python
print(len(dispenser))  # e.g. 2
```
