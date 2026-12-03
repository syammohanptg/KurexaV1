"""
db/models.py – SQLAlchemy models + MySQL table creation helper
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Boolean, DateTime,
    Text, Float, ForeignKey, JSON, Date, event, inspect, text, func
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()


# ── Users ────────────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    email         = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name     = Column(String(255))
    age           = Column(Integer)
    gender        = Column(String(100))
    date_of_birth = Column(Date)
    is_admin      = Column(Boolean, default=False)
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, server_default=func.current_timestamp())

    symptom_checks = relationship("SymptomCheck", back_populates="user")


# ── Admin Feature Flags ───────────────────────────────────────────────────────
class FeatureFlag(Base):
    __tablename__ = "feature_flags"

    id          = Column(Integer, primary_key=True, index=True)
    feature_key = Column(String(100), unique=True, nullable=False)
    label       = Column(String(255))
    is_enabled  = Column(Boolean, default=True)
    updated_at  = Column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )


# ── Symptom Checks (main history table) ──────────────────────────────────────
class SymptomCheck(Base):
    __tablename__ = "symptom_checks"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    symptoms    = Column(Text, nullable=False)
    intake_data = Column(JSON)
    location    = Column(String(500))
    raw_result  = Column(Text)          # full GPT JSON response
    risk_level  = Column(String(20))    # Low / Moderate / High
    created_at  = Column(DateTime, server_default=func.current_timestamp())

    user        = relationship("User", back_populates="symptom_checks")
    conditions  = relationship("DiagnosedCondition", back_populates="check")
    remedies    = relationship("HomeRemedy", back_populates="check")
    doctors     = relationship("DoctorRecommendation", back_populates="check")


# ── Diagnosed Conditions ──────────────────────────────────────────────────────
class DiagnosedCondition(Base):
    __tablename__ = "diagnosed_conditions"

    id          = Column(Integer, primary_key=True, index=True)
    check_id    = Column(Integer, ForeignKey("symptom_checks.id"), nullable=False)
    name        = Column(String(255))
    probability = Column(Float)
    description = Column(Text)
    severity    = Column(String(50))    # Mild / Moderate / Severe

    check       = relationship("SymptomCheck", back_populates="conditions")


# ── Home Remedies ─────────────────────────────────────────────────────────────
class HomeRemedy(Base):
    __tablename__ = "home_remedies"

    id          = Column(Integer, primary_key=True, index=True)
    check_id    = Column(Integer, ForeignKey("symptom_checks.id"), nullable=False)
    remedy      = Column(Text)
    category    = Column(String(100))   # hydration / diet / sleep / herbal / exercise
    duration    = Column(String(100))   # e.g. "3-5 days"

    check       = relationship("SymptomCheck", back_populates="remedies")


# ── Doctor Recommendations ────────────────────────────────────────────────────
class DoctorRecommendation(Base):
    __tablename__ = "doctor_recommendations"

    id              = Column(Integer, primary_key=True, index=True)
    check_id        = Column(Integer, ForeignKey("symptom_checks.id"), nullable=False)
    specialist_type = Column(String(255))
    reason          = Column(Text)
    nearby_doctors  = Column(JSON)      # list of {name, address, distance, rating}

    check           = relationship("SymptomCheck", back_populates="doctors")


# ── DB initialisation helper ──────────────────────────────────────────────────
DEFAULT_FLAGS = [
    ("possible_conditions",  "Possible Conditions (AI Prediction)"),
    ("home_remedies",        "Home Remedies"),
    ("doctor_recommendations","Recommended Doctors & Specialists"),
    ("risk_indicator",       "Risk & Urgency Indicator"),
    ("history_tracking",     "User History & Tracking"),
]

DEFAULT_ADMIN = {
    "email":     "admin@kurexa.com",
    "password":  "Admin@123",
    "full_name": "System Admin",
}


def _migrate_existing_schema(engine):
    schema_updates = {
        "users": {
            "age": "INTEGER",
            "gender": "VARCHAR(100)",
            "date_of_birth": "DATE",
        },
        "symptom_checks": {
            "intake_data": "JSON",
        },
    }

    for table_name, columns in schema_updates.items():
        existing = {column["name"] for column in inspect(engine).get_columns(table_name)}
        missing = [(name, sql_type) for name, sql_type in columns.items()
                   if name not in existing]
        if missing:
            with engine.begin() as connection:
                for name, sql_type in missing:
                    connection.execute(text(
                        f"ALTER TABLE {table_name} ADD COLUMN {name} {sql_type}"
                    ))


def _migrate_timestamp_defaults(engine):
    if engine.dialect.name != "mysql":
        return

    timestamp_columns = (
        ("users", "created_at"),
        ("feature_flags", "updated_at"),
        ("symptom_checks", "created_at"),
    )
    for table_name, column_name in timestamp_columns:
        columns = {
            column["name"]: column
            for column in inspect(engine).get_columns(table_name)
        }
        column = columns[column_name]
        if column["default"] is not None:
            continue

        nullable = "NULL" if column["nullable"] else "NOT NULL"
        column_type = str(column["type"])
        with engine.begin() as connection:
            connection.execute(text(
                f"ALTER TABLE `{table_name}` MODIFY COLUMN `{column_name}` "
                f"{column_type} {nullable} DEFAULT CURRENT_TIMESTAMP"
            ))


def _set_mysql_timezone(dbapi_connection, *_):
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("SET time_zone = '+05:30'")
    finally:
        cursor.close()


def init_db(database_url: str):
    engine = create_engine(database_url, echo=False)
    if engine.dialect.name == "mysql":
        event.listen(engine, "connect", _set_mysql_timezone)

    Base.metadata.create_all(bind=engine)
    _migrate_existing_schema(engine)
    _migrate_timestamp_defaults(engine)

    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    # Seed feature flags
    for key, label in DEFAULT_FLAGS:
        if not db.query(FeatureFlag).filter_by(feature_key=key).first():
            db.add(FeatureFlag(feature_key=key, label=label, is_enabled=True))

    # Seed admin user (use bcrypt directly)
    import bcrypt
    if not db.query(User).filter_by(email=DEFAULT_ADMIN["email"]).first():
        db.add(User(
            email=DEFAULT_ADMIN["email"],
            password_hash=bcrypt.hashpw(DEFAULT_ADMIN["password"].encode(), bcrypt.gensalt()).decode(),
            full_name=DEFAULT_ADMIN["full_name"],
            is_admin=True,
        ))

    db.commit()
    db.close()
    engine.dispose()
    return engine
