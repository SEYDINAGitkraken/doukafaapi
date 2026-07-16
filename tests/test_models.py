from datetime import datetime, timedelta

from src import db
from src.flaskModels.usersModel import User, Role
from src.flaskModels.categoryModel import Category
from src.flaskModels.platsModel import Plat


def _make_user(app_context, **kwargs):
    defaults = dict(username="alice", email="alice@example.com")
    defaults.update(kwargs)
    user = User(**defaults)
    user.set_password("secret")
    db.session.add(user)
    db.session.commit()
    return user


def test_set_and_check_password(app_context):
    user = User()
    user.set_password("hunter2")
    assert user.password_hash is not None
    assert user.password_hash != "hunter2"
    assert user.check_password("hunter2") is True
    assert user.check_password("wrong") is False


def test_repr_returns_username(app_context):
    user = User(username="bob")
    assert repr(user) == "bob"


def test_from_dict_sets_fields_and_password(app_context):
    user = User()
    user.from_dict(
        {
            "username": "carol",
            "email": "carol@example.com",
            "first_name": "Carol",
            "last_name": "Smith",
            "password": "pw",
        },
        new_user=True,
    )
    assert user.username == "carol"
    assert user.email == "carol@example.com"
    assert user.first_name == "Carol"
    assert user.last_name == "Smith"
    assert user.check_password("pw") is True


def test_from_dict_without_new_user_ignores_password(app_context):
    user = User()
    user.from_dict({"username": "dave", "password": "pw"}, new_user=False)
    assert user.username == "dave"
    assert user.password_hash is None


def test_get_token_persists_and_is_reused(app_context):
    user = _make_user(app_context)
    token = user.get_token()
    db.session.commit()
    assert token
    # A subsequent call while the token is still valid returns the same token.
    assert user.get_token() == token


def test_check_token_valid_and_invalid(app_context):
    user = _make_user(app_context)
    token = user.get_token()
    db.session.commit()

    assert User.check_token(token) is not None
    assert User.check_token(token).id == user.id
    assert User.check_token("does-not-exist") is None


def test_check_token_expired(app_context):
    user = _make_user(app_context)
    user.get_token()
    user.token_expiration = datetime.utcnow() - timedelta(seconds=1)
    db.session.commit()
    assert User.check_token(user.token) is None


def test_role_repr(app_context):
    role = Role(name="admin")
    assert repr(role) == "admin"


def test_category_to_dict_and_from_dict(app_context):
    user = _make_user(app_context)
    category = Category()
    category.from_dict({"name": "Drinks", "description": "Cold drinks", "user_id": user.id})
    db.session.add(category)
    db.session.commit()

    data = category.to_dict()
    assert data["name"] == "Drinks"
    assert data["description"] == "Cold drinks"
    assert data["user"]["id"] == user.id


def test_plat_to_dict_and_from_dict(app_context):
    user = _make_user(app_context)
    category = Category()
    category.from_dict({"name": "Mains", "description": "Main dishes", "user_id": user.id})
    db.session.add(category)
    db.session.commit()

    plat = Plat()
    plat.from_dict(
        {
            "name": "Burger",
            "description": "Beef burger",
            "price": 12,
            "user_id": user.id,
            "category_id": category.id,
        }
    )
    db.session.add(plat)
    db.session.commit()

    data = plat.to_dict()
    assert data["name"] == "Burger"
    assert data["price"] == 12
    assert data["category"]["id"] == category.id
    assert data["user"]["id"] == user.id
