# Festo Fluid Control

`festo-dev-fluid-control` provides public `Dispenser`, `Pipettor`, and
`Aspirator` APIs for Festo pressure-over-liquid systems. Their configuration
schemas and semantic validation are owned by this package and run through its
Configurator provider registrations.

## Managed configuration

`load_example_config()` delegates to Configurator's packaged consolidated
loader. It returns parsed data; provider validation occurs when a component is
constructed. For example, an application can use the public package API:

> **Hardware operation:** Constructing a component opens its configured
> controller connections, and the example operation can dispense liquid.
> Verify commissioning-specific settings and follow equipment safety
> procedures before connecting to or operating hardware.

```python
from fluid_control import Dispenser, load_example_config

config = load_example_config()
dispenser = Dispenser(config=config, component_id="dispenser_2")
try:
    # Use the configured component here.
    ...
finally:
    dispenser.close()
```

Construction opens the selected component's configured controller
connections. Do not copy connection values between systems, and verify
commissioning-specific settings before operating hardware. The consolidated
document uses root Spec 4.0 and the registered Fluid Control components use
component Spec 3.0; this does not imply that every declared Superset component
has a runtime provider.

## Documentation and development

- [Configuration guide](docs/configuration/index.md)
- [Examples](docs/examples/examples.md)
- [Pipettor guide](docs/examples/pipettor.md)
- [Documentation home](docs/index.md)

Install development dependencies and run the non-hardware tests with:

```bash
uv sync
uv run pytest -m "not hardware"
```

