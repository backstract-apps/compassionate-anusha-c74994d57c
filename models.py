from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Employees(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    manager_id = Column(Integer, nullable=True)
    full_name = Column(String)
    department = Column(String, nullable=True)
    date_of_birth = Column(String, nullable=True)
    joining_date = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    is_active = Column(Integer)


class LeaveBalances(Base):
    __tablename__ = "leave_balances"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    leave_type = Column(String)
    year = Column(Integer)
    total_allocated = Column(Integer)
    used_days = Column(Integer)
    carry_forward_days = Column(Integer)


class LeavePolicies(Base):
    __tablename__ = "leave_policies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    leave_type = Column(String)
    default_days = Column(Integer)
    carry_forward_allowed = Column(Integer)
    max_carry_forward_days = Column(Integer)
    applicable_from_year = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaveRequests(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    reviewed_by = Column(Integer, nullable=True)
    leave_type = Column(String)
    start_date = Column(String)
    end_date = Column(String)
    total_days = Column(Integer)
    reason = Column(String, nullable=True)
    status = Column(String)
    reviewer_comment = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MilestoneReactions(Base):
    __tablename__ = "milestone_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer)
    notification_id = Column(Integer)
    emoji = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_id = Column(Integer)
    type = Column(String)
    title = Column(String)
    message = Column(String, nullable=True)
    is_read = Column(Integer)
    related_entity_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PublicHolidays(Base):
    __tablename__ = "public_holidays"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    holiday_date = Column(String)
    description = Column(String, nullable=True)
    is_active = Column(Integer)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


