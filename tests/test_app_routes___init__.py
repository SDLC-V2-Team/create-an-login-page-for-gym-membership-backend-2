import importlib
import types
import sys


def test_routes_package_importable():
    """Happy path: the routes package can be imported without errors."""
    import app.routes as routes_pkg
    assert routes_pkg is not None


def test_routes_is_package():
    """The routes __init__ marks it as a proper Python package (has __path__)."""
    import app.routes as routes_pkg
    assert hasattr(routes_pkg, "__path__"), (
        "app.routes should be a package and expose __path__"
    )


def test_routes_init_is_module_type():
    """The imported routes object is a module instance."""
    import app.routes as routes_pkg
    assert isinstance(routes_pkg, types.ModuleType)


def test_routes_package_no_unexpected_public_symbols():
    """Edge case: empty __init__ should not expose unexpected public symbols."""
    import app.routes as routes_pkg
    public_symbols = [
        name for name in dir(routes_pkg)
        if not name.startswith("_")
    ]
    # Allowed dunder-less names that Python/importlib may inject automatically
    allowed = {"builtins", "doc", "file", "loader", "name", "package", "path", "spec"}
    unexpected = [s for s in public_symbols if s not in allowed]
    assert unexpected == [], (
        f"Empty __init__.py should not export any public symbols, found: {unexpected}"
    )