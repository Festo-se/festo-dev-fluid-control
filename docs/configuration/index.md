# Configuration Reference

`festo-dev-fluid-control` uses JSON configuration to select instrument components, describe controller connections, and provide per-liquid-class calibration. This page describes fields currently consumed by the fluid-control provider; it is not an exhaustive JSON Schema specification.

!!! warning "Commissioning values"
    The packaged Configurator example configuration describes one selected logical system.
    Addresses, controller IDs, axis names, channel assignments, and calibration
    values shown here are illustrative, not universal defaults. Constructing a
    component opens controller connections; verify the selected configuration
    and commissioned values before connecting to hardware.

---

## Top-Level Structure

```json
{
    "_comment": "Human-readable description string — ignored by the library.",
    "spec_version": "4.0",
    "system_config": {
        "metadata": {}
    },
    "component_config": {
        "metadata": {},
        "components": {
            "<component_id>": {
                "component_spec_version": "3.0",
                ...
            }
        }
    }
}
```

| Field                           | Type       | Description                                         |
| ------------------------------- | ---------- | --------------------------------------------------- |
| `spec_version`                | `string` | Root configuration schema version. Current version is`"4.0"`. |
| `system_config`               | `object` | System-level metadata (reserved for future use).    |
| `component_config.components` | `object` | Map of`component_id` → component definition.     |

When you construct a `Dispenser`, `component_id` selects a component from `component_config.components`. `load_example_config()` returns the packaged Configurator example configuration for its selected logical system; it is a reference input, not a universal instrument configuration.

---

## Component Fields

```json
"dispenser_2": {
    "component_spec_version": "3.0",
    "component_class": "dispenser",
    "uuid": "0000-000000000-000000-001",
    "type": "pressure-over-liquid",
    "fluid-channel-count": 2,
    "mounted": false,
    "control_modules": { ... },
    "calibration": { ... }
}
```

| Field                   | Type       | Description                                              |
| ----------------------- | ---------- | -------------------------------------------------------- |
| `component_class`     | `string` | Must be`"dispenser"` for `Dispenser` instances.      |
| `component_spec_version` | `string` | Required component schema version; fluid providers support`"3.0"`. |
| `uuid`                | `string` | Unique identifier for this component. Used for auditing. |
| `type`                | `string` | Must be`"pressure-over-liquid"`.                       |
| `fluid-channel-count` | `int`    | Total number of fluid channels on the head.              |
| `mounted`             | `bool`   | `true` if the head is mounted on a motion axis.        |

### Mounted Pipettors

For mounted pipettors, the provider resolves the configured `mount_gantry`
dependency and matches `mount_axis` to an axis in that gantry. The
`mount_axis_control` block is not consumed by the current Fluid Control
provider and does not configure a motion connection. Alternatively, callers
can inject an existing `mount_arm` (and optional `disable_axes`) through the
Python constructor. Without a resolved or injected mount arm, tip-handling
operations are unavailable; static dispensing does not require one.

---

## `control_modules`

Defines the hardware controllers: one pressure source and one valve controller.

```json
"control_modules": {
    "pressure_generator": { ... },
    "valve": { ... }
}
```

### Pressure Generator (`"pressure_generator"`)

The provider selects and constructs a PGVA from this `pressure_generator`
block. A separate `pressure_regulator` entry may be preserved in the selected
example configuration, but it does not select or inject a runtime controller. The JSON
`passed-by-init` flag is not an injection mechanism: supply an existing
controller through the Python `pressure_control` constructor argument instead.
The calibration field `parameters.pressure` is the requested output pressure.

```json
"pressure_generator": {
    "type": "generator",
    "passed-by-init": false,
    "name": "pgva",
    "uuid": 1,
    "interface": {
        "type": "tcp/ip",
        "ip": "192.168.10.102",
        "port": 502
    }
}
```

| Field              | Type       | Description                                                           |
| ------------------ | ---------- | --------------------------------------------------------------------- |
| `passed-by-init` | `bool`   | Preserved configuration metadata; the provider does not use it to choose construction or injection. |
| `name`           | `string` | Must contain`"pgva"`. Used to select the PGVA driver.               |
| `uuid`           | `int`    | Modbus unit ID for the PGVA.                                          |
| `interface.ip`   | `string` | IP address of the PGVA on the instrument network.                     |
| `interface.port` | `int`    | TCP port (typically`502` for Modbus).                               |

### Pressure Regulator Data (not automatic runtime integration)
The selected example configuration may preserve a separate `pressure_regulator` declaration.
The current Fluid Control provider does not consume that declaration or infer
a controller from its fields. To use an already-created compatible controller,
pass it through the Python `pressure_control` constructor argument; the
controller's creation and wiring remain the caller's responsibility. The
provider still selects its configured `pressure_generator` block when no
controller object is injected. JSON `passed-by-init` flags do not change this
behavior.

#### External Pressure Regulator (e.g. VEAB via Gantry)

Used for the macro-dispenser configuration where pressure is controlled through an already-initialised motion controller. Pass the controller in via the `pressure_control` argument to the constructor.

```json
"pressure": {
    "type": "regulator",
    "passed-by-init": true,
    "name": "veab",
    "channel": 2,
    ...
}
```

| Field              | Type       | Description                                                                        |
| ------------------ | ---------- | ---------------------------------------------------------------------------------- |
| `passed-by-init` | `bool`   | `true` — the caller provides a `PressureControl` object at construction time. |
| `name`           | `string` | Informational; not used for driver selection when`passed-by-init` is `true`.   |

### Valve Controller (`"valve"`)

Describes the VAEM valve electronics module.

```json
"valve": {
    "type": "valve",
    "passed-by-init": false,
    "name": "vaem",
    "valve_count": 1,
    "active_valve_terminals": [1],
    "valve_type": {
        "1": {
            "typecode": "VYKA",
            "type": {
                "ports": 2,
                "switching-positions": 2,
                "closure": "NC",
                "operational-mechanism": "direct",
                "actuation-principle": "solenoid",
                "latching": false,
                "media-separated": false,
                "error-handling": true
            }
        }
    },
    "uuid": 2,
    "interface": {
        "type": "tcp/ip",
        "ip": "192.168.10.27",
        "port": 502
    }
}
```

| Field                      | Type       | Description                                                                                                        |
| -------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------ |
| `passed-by-init`         | `bool`   | Preserved configuration metadata; it does not select construction or injection. Use the Python `valve_control` argument to inject an existing controller. |
| `name`                   | `string` | Must contain`"vaem"`.                                                                                            |
| `active_valve_terminals` | `int[]`  | List of VAEM terminal indices that are physically connected and active.                                            |
| `valve_type`             | `object` | Per-terminal valve spec. The`"error-handling"` field enables the VAEM hardware error-handling feature per valve. |
| `uuid`                   | `int`    | Present in configuration, but the current provider uses VAEM unit ID `1`; this field does not override it. |
| `interface.ip`           | `string` | IP address of the VAEM.                                                                                            |
| `interface.port`         | `int`    | TCP port (typically`502`).                                                                                       |

---

## `calibration`

The calibration block maps liquid classes to process-specific (dispense/aspirate) coefficients. These coefficients are fit from empirical data — see the [Direct Command example](../examples/examples.md#7-direct-command-raw-valve-timing) for how to gather calibration data.

```json
"calibration": {
    "<liquid_class>": {
        "<process>": {
            "flow_coefficients": {
                "<channel_id>": {
                    "channel_index_coeff": 0.0,
                    "flow_offset": 0.826181241
                }
            },
            "volume_offset_coefficients": {
                "<channel_id>": {
                    "channel_index_coeff": 0.321305707,
                    "volume_offset": -4.857648804
                }
            },
            "parameters": {
                "pressure": 70
            }
        }
    }
}
```

### Liquid Classes

Any string key is valid for `<liquid_class>`. Examples from the reference configurations:

| Liquid Class Key         | Description                                       |
| ------------------------ | ------------------------------------------------- |
| `"water"`              | Aqueous buffer, low viscosity baseline            |
| `"ethylene-glycol10%"` | 10 % ethylene glycol, slightly elevated viscosity |
| `"third-liquid-class"` | Placeholder for an additional fluid               |

!!! tip
    The liquid class string in the config must exactly match the `liquid_class` key you pass to `dispense()` at runtime.

### Processes

| Process Key    | Used By                     |
| -------------- | --------------------------- |
| `"dispense"` | `Dispenser`, `Pipettor` |
| `"aspirate"` | `Pipettor` only           |

`Dispenser` will raise `NotImplementedError` if `aspirate` is called.

### Calibration Coefficients

The library uses a two-term linear model to translate volume (µL) to valve opening time (ms):

$$
t_{open} = m(n) \cdot V + b(n)
$$

Where:

- $V$ is the target volume in µL
- $n$ is the number of simultaneously active channels
- $m(n)$ is the slope (ms/µL), interpolated from `channel_index_coeff` and `flow_offset`
- $b(n)$ is the intercept (ms), interpolated from `channel_index_coeff` and `volume_offset`

| Coefficient Field                                      | Description                                                    |
| ------------------------------------------------------ | -------------------------------------------------------------- |
| `flow_coefficients[ch].channel_index_coeff`          | Slope of slope vs. active-channel count                        |
| `flow_coefficients[ch].flow_offset`                  | Slope at single-channel (intercept of the slope line)          |
| `volume_offset_coefficients[ch].channel_index_coeff` | Slope of intercept vs. active-channel count                    |
| `volume_offset_coefficients[ch].volume_offset`       | Intercept at single-channel                                    |
| `parameters.pressure`                                | PGVA output pressure in mbar for this liquid class and process |

### Channel IDs in Calibration

The `channel_id` keys inside `flow_coefficients` and `volume_offset_coefficients` are **strings** that correspond to the VAEM terminal index — they must match the values listed in `active_valve_terminals`.

For example, if `active_valve_terminals` is `[1]`, the calibration channel key must be `"1"`.

---

## Complete Minimal Example

The following is a minimal custom config for a one-channel dispenser with one liquid class. For the canonical example, use `load_example_config()` and select `dispenser_1`.

```json
{
    "spec_version": "4.0",
    "system_config": {"metadata": {}},
    "component_config": {
        "metadata": {},
        "components": {
            "my-dispenser": {
                "component_spec_version": "3.0",
                "component_class": "dispenser",
                "uuid": "0000-000000000-000000-001",
                "type": "pressure-over-liquid",
                "fluid-channel-count": 1,
                "mounted": false,
                "control_modules": {
                    "pressure_generator": {
                        "type": "generator",
                        "passed-by-init": false,
                        "name": "pgva",
                        "uuid": 1,
                        "interface": {
                            "type": "tcp/ip",
                            "ip": "192.168.1.10",
                            "port": 502
                        }
                    },
                    "valve": {
                        "type": "valve",
                        "passed-by-init": false,
                        "name": "vaem",
                        "valve_count": 1,
                        "active_valve_terminals": [1],
                        "valve_type": {
                            "1": {
                                "typecode": "VYKA",
                                "type": {
                                    "ports": 2,
                                    "switching-positions": 2,
                                    "closure": "NC",
                                    "operational-mechanism": "direct",
                                    "actuation-principle": "solenoid",
                                    "latching": false,
                                    "media-separated": false,
                                    "error-handling": true
                                }
                            }
                        },
                        "uuid": 2,
                        "interface": {
                            "type": "tcp/ip",
                            "ip": "192.168.1.11",
                            "port": 502
                        }
                    }
                },
                "calibration": {
                    "water": {
                        "dispense": {
                            "flow_coefficients": {
                                "1": {
                                    "channel_index_coeff": 0.0,
                                    "flow_offset": 0.826
                                }
                            },
                            "volume_offset_coefficients": {
                                "1": {
                                    "channel_index_coeff": 0.321,
                                    "volume_offset": -4.858
                                }
                            },
                            "parameters": {
                                "pressure": 70
                            }
                        }
                    }
                }
            }
        }
    }
}
```
