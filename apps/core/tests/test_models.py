"""
Tests for core app models.
"""
import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Tests for the custom User model."""

    def test_create_user(self):
        """Test creating a regular user."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
        )
        assert user.email == 'test@example.com'
        assert user.first_name == 'Test'
        assert user.last_name == 'User'
        assert user.check_password('testpass123')
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False

    def test_create_user_email_normalization(self):
        """Test email is normalized to lowercase."""
        user = User.objects.create_user(
            email='TEST@EXAMPLE.COM',
            password='testpass123',
        )
        assert user.email == 'test@example.com'

    def test_create_superuser(self):
        """Test creating a superuser."""
        admin = User.objects.create_superuser(
            email='admin@example.com',
            password='adminpass123',
            first_name='Admin',
            last_name='User',
        )
        assert admin.email == 'admin@example.com'
        assert admin.is_active is True
        assert admin.is_staff is True
        assert admin.is_superuser is True

    def test_create_superuser_without_staff_raises(self):
        """Test creating superuser with is_staff=False raises error."""
        with pytest.raises(ValueError):
            User.objects.create_superuser(
                email='admin@example.com',
                password='adminpass123',
                is_staff=False,
            )

    def test_create_superuser_without_superuser_raises(self):
        """Test creating superuser with is_superuser=False raises error."""
        with pytest.raises(ValueError):
            User.objects.create_superuser(
                email='admin@example.com',
                password='adminpass123',
                is_superuser=False,
            )

    def test_user_str_representation(self):
        """Test user string representation."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
        )
        assert str(user) == 'test@example.com'

    def test_user_get_full_name(self):
        """Test get_full_name method."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
        )
        assert user.get_full_name() == 'Test User'

    def test_user_get_short_name(self):
        """Test get_short_name method."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
        )
        assert user.get_short_name() == 'Test'

    def test_unique_email_constraint(self):
        """Test email uniqueness constraint."""
        User.objects.create_user(
            email='test@example.com',
            password='testpass123',
        )
        with pytest.raises(IntegrityError):
            User.objects.create_user(
                email='test@example.com',
                password='differentpass123',
            )

    def test_user_without_email_raises(self):
        """Test creating user without email raises error."""
        with pytest.raises(ValueError):
            User.objects.create_user(
                email='',
                password='testpass123',
            )