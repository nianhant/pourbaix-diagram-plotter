"""Convenience entry points for the combined Pourbaix plotter package."""


def generate_single_pourbaix(*args, **kwargs):
    from .single import generate_single_pourbaix as generate

    return generate(*args, **kwargs)


def generate_alloy_pourbaix(*args, **kwargs):
    from .alloy import generate_alloy_pourbaix as generate

    return generate(*args, **kwargs)

__all__ = ["generate_single_pourbaix", "generate_alloy_pourbaix"]
