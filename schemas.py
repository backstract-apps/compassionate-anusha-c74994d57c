from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Employees(BaseModel):
    user_id: int
    manager_id: Optional[Union[int, float]]=None
    full_name: str
    department: Optional[str]=None
    date_of_birth: Optional[str]=None
    joining_date: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: int


class ReadEmployees(BaseModel):
    user_id: int
    manager_id: Optional[Union[int, float]]=None
    full_name: str
    department: Optional[str]=None
    date_of_birth: Optional[str]=None
    joining_date: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: int
    class Config:
        from_attributes = True


class LeaveBalances(BaseModel):
    employee_id: int
    leave_type: str
    year: int
    total_allocated: int
    used_days: int
    carry_forward_days: int


class ReadLeaveBalances(BaseModel):
    employee_id: int
    leave_type: str
    year: int
    total_allocated: int
    used_days: int
    carry_forward_days: int
    class Config:
        from_attributes = True


class LeavePolicies(BaseModel):
    leave_type: str
    default_days: int
    carry_forward_allowed: int
    max_carry_forward_days: int
    applicable_from_year: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeavePolicies(BaseModel):
    leave_type: str
    default_days: int
    carry_forward_allowed: int
    max_carry_forward_days: int
    applicable_from_year: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaveRequests(BaseModel):
    employee_id: int
    reviewed_by: Optional[Union[int, float]]=None
    leave_type: str
    start_date: str
    end_date: str
    total_days: int
    reason: Optional[str]=None
    status: str
    reviewer_comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaveRequests(BaseModel):
    employee_id: int
    reviewed_by: Optional[Union[int, float]]=None
    leave_type: str
    start_date: str
    end_date: str
    total_days: int
    reason: Optional[str]=None
    status: str
    reviewer_comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MilestoneReactions(BaseModel):
    employee_id: int
    notification_id: int
    emoji: str
    created_at_dt: Optional[Any]=None


class ReadMilestoneReactions(BaseModel):
    employee_id: int
    notification_id: int
    emoji: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_id: int
    type: str
    title: str
    message: Optional[str]=None
    is_read: int
    related_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    recipient_id: int
    type: str
    title: str
    message: Optional[str]=None
    is_read: int
    related_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PublicHolidays(BaseModel):
    name: str
    holiday_date: str
    description: Optional[str]=None
    is_active: int


class ReadPublicHolidays(BaseModel):
    name: str
    holiday_date: str
    description: Optional[str]=None
    is_active: int
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostLeaveBalances(BaseModel):
    employee_id: Union[int, float] = Field(...)
    leave_type: str = Field(..., max_length=30)
    year: Union[int, float] = Field(...)
    total_allocated: Union[int, float] = Field(...)
    used_days: Union[int, float] = Field(...)
    carry_forward_days: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMilestoneReactions(BaseModel):
    employee_id: int = Field(...)
    notification_id: int = Field(...)
    emoji: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMilestoneReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: int = Field(...)
    notification_id: int = Field(...)
    emoji: str = Field(..., max_length=10)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPublicHolidays(BaseModel):
    name: str = Field(..., max_length=100)
    holiday_date: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutPublicHolidaysId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    holiday_date: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostEmployees(BaseModel):
    user_id: Union[int, float] = Field(...)
    manager_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    department: Optional[str]=None
    date_of_birth: Optional[str]=None
    joining_date: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutEmployeesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    manager_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    department: Optional[str]=None
    date_of_birth: Optional[str]=None
    joining_date: Optional[str]=None
    avatar_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostLeaveRequests(BaseModel):
    employee_id: Union[int, float] = Field(...)
    reviewed_by: Optional[Union[int, float]]=None
    leave_type: str = Field(..., max_length=30)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    total_days: Union[int, float] = Field(...)
    reason: Optional[str]=None
    status: str = Field(..., max_length=20)
    reviewer_comment: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Union[int, float] = Field(...)
    reviewed_by: Optional[Union[int, float]]=None
    leave_type: str = Field(..., max_length=30)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    total_days: Union[int, float] = Field(...)
    reason: Optional[str]=None
    status: str = Field(..., max_length=20)
    reviewer_comment: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    title: str = Field(..., max_length=255)
    message: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    related_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    title: str = Field(..., max_length=255)
    message: Optional[str]=None
    is_read: Union[int, float] = Field(...)
    related_entity_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveBalancesId(BaseModel):
    id: str = Field(..., max_length=100)
    employee_id: Union[int, float] = Field(...)
    leave_type: str = Field(..., max_length=30)
    year: Union[int, float] = Field(...)
    total_allocated: Union[int, float] = Field(...)
    used_days: Union[int, float] = Field(...)
    carry_forward_days: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostLeavePolicies(BaseModel):
    leave_type: str = Field(..., max_length=30)
    default_days: Union[int, float] = Field(...)
    carry_forward_allowed: Union[int, float] = Field(...)
    max_carry_forward_days: Union[int, float] = Field(...)
    applicable_from_year: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeavePoliciesId(BaseModel):
    id: str = Field(..., max_length=100)
    leave_type: str = Field(..., max_length=30)
    default_days: Union[int, float] = Field(...)
    carry_forward_allowed: Union[int, float] = Field(...)
    max_carry_forward_days: Union[int, float] = Field(...)
    applicable_from_year: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetLeaveBalancesIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_balances_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMilestoneReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_milestone_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMilestoneReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_milestone_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPublicHolidaysIdQueryParams(BaseModel):
    """Query parameter validation for get_public_holidays_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePublicHolidaysIdQueryParams(BaseModel):
    """Query parameter validation for delete_public_holidays_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for get_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeesIdQueryParams(BaseModel):
    """Query parameter validation for delete_employees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveBalancesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_balances_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeavePoliciesIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_policies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeavePoliciesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_policies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
