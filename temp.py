from app.database import Base, engine
import app.models.user, app.models.sessions, app.models.assignment, app.models.submission, app.models.report  # noqa

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)