from app import app, db
from models import User


def init_db():
    with app.app_context():
        # WARNING: this will drop all existing tables. Use only in development.
        db.drop_all()
        db.create_all()

        # Create admin user "gagan"
        admin_email = 'gagan@example.com'
        if not User.query.filter_by(email=admin_email).first():
            admin = User(
                username='gagan',
                email=admin_email,
                is_teacher=True,
                is_admin=True,
            )
            admin.set_password('abc123')
            db.session.add(admin)

        # Create some sample teacher accounts
        teachers = [
            ('john_doe', 'john@example.com', 'teacher123'),
            ('jane_smith', 'jane@example.com', 'teacher123'),
            ('alex_wong', 'alex@example.com', 'teacher123'),
        ]

        for username, email, password in teachers:
            if not User.query.filter_by(email=email).first():
                user = User(
                    username=username,
                    email=email,
                    is_teacher=True,
                    is_admin=False,
                )
                user.set_password(password)
                db.session.add(user)

        db.session.commit()
        print("Database initialized successfully (admin 'gagan' and sample teachers created).")


if __name__ == '__main__':
    init_db()
