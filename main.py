"""Retired manual hardware smoke test.

This root-level script referenced a missing configuration and private APIs. It
is intentionally fail-closed; use the documented examples with a commissioned
configuration instead. Importing this module does not connect to hardware.
"""


def main() -> None:
    """Stop rather than run the retired, unsafe hardware smoke test."""
    raise SystemExit(
        "This root-level hardware smoke test is retired. "
        "Use a documented example and a commissioned configuration instead."
    )


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
