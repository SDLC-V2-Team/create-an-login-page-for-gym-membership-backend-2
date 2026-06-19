import importlib
import pytest


def test_user_importable_from_models_package():
    """Happy path: User can be imported directly from app.models."""
    from app.models import User
    assert User is not None


def test_all_contains_user():
    """Happy path: __all__ in app.models includes 'User'."""
    import app.models as models_pkg
    assert "User" in models_pkg.__all__


def test_user_is_a_class():
    """Edge case: Ensure User exported from app.models is indeed a class."""
    from app.models import User
    assert isinstance(User, type)


def test_no_extra_symbols_in_all():
    """Edge case: __all__ should only expose 'User' and nothing extra."""
    import app.models as models_pkg
    assert models_pkg.__all__ == ["User"]


def test_nonexistent_symbol_not_in_all():
    """Error path: A symbol that was never added should not appear in __all__."""
    import app.models as models_pkg
    assert "NonExistentModel" not in models_pkg.__all__


def test_user_imported_is_same_as_direct_import():
    """Happy path: User from app.models is the same object as from app.models.user."""
    from app.models import User as UserFromPackage
    from app.models.user import User as UserDirect
    assert UserFromPackage is UserDirect