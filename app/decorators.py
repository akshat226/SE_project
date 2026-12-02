from functools import wraps
from flask import abort
from flask_login import current_user

from app.constants import (
    ROLE_ADMINISTRATOR,
    ROLE_ORGANISER,
    ROLE_USER
)


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(403)

            if not current_user.is_active:
                abort(403)

            if current_user.role not in roles:
                abort(403)

            return f(*args, **kwargs)

        return decorated_function

    return decorator


administrator_required = role_required(ROLE_ADMINISTRATOR)

organiser_required = role_required(ROLE_ORGANISER)

user_required = role_required(ROLE_USER)