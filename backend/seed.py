"""Create database tables and a small demo account (optional)."""
from app.database import Base,engine,SessionLocal
from app.models.entities import User
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if not db.query(User).filter_by(email="demo@vivoki.example").first():
        db.add(User(name="Demo Candidate",email="demo@vivoki.example")); db.commit()
print("Vivoki database initialized. Create a fresh attempt from the landing page.")
