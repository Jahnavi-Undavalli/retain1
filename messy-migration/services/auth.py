from models.user import User

class AuthService:
    @staticmethod
    def authenticate(email, password):
        """Authenticate a user by email and password"""
        user = User.get_by_email(email)
        if user and user.check_password(password):
            return user
        return None