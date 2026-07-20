from pydantic import BaseModel, Field, EmailStr
import pytest


class User(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=2)
    email: EmailStr


def test_user_valid():
    user = User(
        id=1,
        name="Leanne Graham",
        email="test@example.com"
    )

    assert user.id == 1


def test_user_invalid_email():

    with pytest.raises(Exception):
        User(
            id=1,
            name="Test",
            email="wrong-email"
        )