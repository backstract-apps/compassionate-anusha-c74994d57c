from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_milestone_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.MilestoneReactions)

    milestone_reactions_all = query.all()
    milestone_reactions_all = (
        [new_data.to_dict() for new_data in milestone_reactions_all]
        if milestone_reactions_all
        else milestone_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_reactions_all": milestone_reactions_all},
    }
    return res


async def get_public_holidays(
    request: Request,
    db: Session,
):

    query = db.query(models.PublicHolidays)

    public_holidays_all = query.all()
    public_holidays_all = (
        [new_data.to_dict() for new_data in public_holidays_all]
        if public_holidays_all
        else public_holidays_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_holidays_all": public_holidays_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_employees(
    request: Request,
    db: Session,
):

    query = db.query(models.Employees)

    employees_all = query.all()
    employees_all = (
        [new_data.to_dict() for new_data in employees_all]
        if employees_all
        else employees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_all": employees_all},
    }
    return res


async def get_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveRequests)

    leave_requests_all = query.all()
    leave_requests_all = (
        [new_data.to_dict() for new_data in leave_requests_all]
        if leave_requests_all
        else leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_all": leave_requests_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def post_leave_balances(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveBalances,
):
    employee_id: Union[int, float] = raw_data.employee_id
    leave_type: str = raw_data.leave_type
    year: Union[int, float] = raw_data.year
    total_allocated: Union[int, float] = raw_data.total_allocated
    used_days: Union[int, float] = raw_data.used_days
    carry_forward_days: Union[int, float] = raw_data.carry_forward_days

    record_to_be_added = {
        "year": year,
        "used_days": used_days,
        "leave_type": leave_type,
        "employee_id": employee_id,
        "total_allocated": total_allocated,
        "carry_forward_days": carry_forward_days,
    }
    new_leave_balances = models.LeaveBalances(**record_to_be_added)
    db.add(new_leave_balances)
    db.commit()
    db.refresh(new_leave_balances)
    leave_balances_inserted_record = new_leave_balances.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_balances_inserted_record": leave_balances_inserted_record},
    }
    return res


async def get_leave_policies(
    request: Request,
    db: Session,
):

    query = db.query(models.LeavePolicies)

    leave_policies_all = query.all()
    leave_policies_all = (
        [new_data.to_dict() for new_data in leave_policies_all]
        if leave_policies_all
        else leave_policies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_policies_all": leave_policies_all},
    }
    return res


async def get_leave_balances(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveBalances)

    leave_balances_all = query.all()
    leave_balances_all = (
        [new_data.to_dict() for new_data in leave_balances_all]
        if leave_balances_all
        else leave_balances_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_balances_all": leave_balances_all},
    }
    return res


async def get_leave_balances_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveBalances)
    query = query.filter(and_(models.LeaveBalances.id == id))

    leave_balances_one = query.first()

    leave_balances_one = (
        (
            leave_balances_one.to_dict()
            if hasattr(leave_balances_one, "to_dict")
            else vars(leave_balances_one)
        )
        if leave_balances_one
        else leave_balances_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_balances_one": leave_balances_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KrjxXQdsToi142aqzz_C_mDLQvr8m06je7HID0gPS7c="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KrjxXQdsToi142aqzz_C_mDLQvr8m06je7HID0gPS7c="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_milestone_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MilestoneReactions)
    query = query.filter(and_(models.MilestoneReactions.id == id))

    milestone_reactions_one = query.first()

    milestone_reactions_one = (
        (
            milestone_reactions_one.to_dict()
            if hasattr(milestone_reactions_one, "to_dict")
            else vars(milestone_reactions_one)
        )
        if milestone_reactions_one
        else milestone_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_reactions_one": milestone_reactions_one},
    }
    return res


async def post_milestone_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMilestoneReactions,
):
    employee_id: Union[int, float] = raw_data.employee_id
    notification_id: Union[int, float] = raw_data.notification_id
    emoji: str = raw_data.emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "emoji": emoji,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
        "notification_id": notification_id,
    }
    new_milestone_reactions = models.MilestoneReactions(**record_to_be_added)
    db.add(new_milestone_reactions)
    db.commit()
    db.refresh(new_milestone_reactions)
    milestone_reactions_inserted_record = new_milestone_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "milestone_reactions_inserted_record": milestone_reactions_inserted_record
        },
    }
    return res


async def put_milestone_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMilestoneReactionsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    notification_id: Union[int, float] = raw_data.notification_id
    emoji: str = raw_data.emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MilestoneReactions)
    query = query.filter(and_(models.MilestoneReactions.id == id))
    milestone_reactions_edited_record = query.first()

    if milestone_reactions_edited_record:
        for key, value in {
            "id": id,
            "emoji": emoji,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
            "notification_id": notification_id,
        }.items():
            setattr(milestone_reactions_edited_record, key, value)

        db.commit()

        db.refresh(milestone_reactions_edited_record)

        milestone_reactions_edited_record = (
            milestone_reactions_edited_record.to_dict()
            if hasattr(milestone_reactions_edited_record, "to_dict")
            else vars(milestone_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "milestone_reactions_edited_record": milestone_reactions_edited_record
        },
    }
    return res


async def delete_milestone_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MilestoneReactions)
    query = query.filter(and_(models.MilestoneReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        milestone_reactions_deleted = record_to_delete.to_dict()
    else:
        milestone_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"milestone_reactions_deleted": milestone_reactions_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwYXJ0aC5zYXZhbGl5YS5wczFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiN2NjZDUyZGFjMzY3NDk5NWI0MWQxZDBhOGRkNDRhMDMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiUGFydGhTYXZhbGl5YSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDcyNzg0MSwgImV4cGlyeV90aW1lIjogMTc4MDcyNzg0MX2ZuJ887BHn3j8JA8JoDeUUnfguH0BIM3Zqh40mqm-PaBM800SjShvB__5HQ_caIrML92d9jTo5Ok1Xt3aNZk4I",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_cd1808b832064a41ae0fc4a9ec6b9339",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_public_holidays_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PublicHolidays)
    query = query.filter(and_(models.PublicHolidays.id == id))

    public_holidays_one = query.first()

    public_holidays_one = (
        (
            public_holidays_one.to_dict()
            if hasattr(public_holidays_one, "to_dict")
            else vars(public_holidays_one)
        )
        if public_holidays_one
        else public_holidays_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_holidays_one": public_holidays_one},
    }
    return res


async def post_public_holidays(
    request: Request,
    db: Session,
    raw_data: schemas.PostPublicHolidays,
):
    name: str = raw_data.name
    holiday_date: str = convert_to_datetime(raw_data.holiday_date)
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "description": description,
        "holiday_date": holiday_date,
    }
    new_public_holidays = models.PublicHolidays(**record_to_be_added)
    db.add(new_public_holidays)
    db.commit()
    db.refresh(new_public_holidays)
    public_holidays_inserted_record = new_public_holidays.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_holidays_inserted_record": public_holidays_inserted_record},
    }
    return res


async def put_public_holidays_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPublicHolidaysId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    holiday_date: str = convert_to_datetime(raw_data.holiday_date)
    description: str = raw_data.description
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.PublicHolidays)
    query = query.filter(and_(models.PublicHolidays.id == id))
    public_holidays_edited_record = query.first()

    if public_holidays_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "description": description,
            "holiday_date": holiday_date,
        }.items():
            setattr(public_holidays_edited_record, key, value)

        db.commit()

        db.refresh(public_holidays_edited_record)

        public_holidays_edited_record = (
            public_holidays_edited_record.to_dict()
            if hasattr(public_holidays_edited_record, "to_dict")
            else vars(public_holidays_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_holidays_edited_record": public_holidays_edited_record},
    }
    return res


async def delete_public_holidays_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PublicHolidays)
    query = query.filter(and_(models.PublicHolidays.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        public_holidays_deleted = record_to_delete.to_dict()
    else:
        public_holidays_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_holidays_deleted": public_holidays_deleted},
    }
    return res


async def get_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    employees_one = query.first()

    employees_one = (
        (
            employees_one.to_dict()
            if hasattr(employees_one, "to_dict")
            else vars(employees_one)
        )
        if employees_one
        else employees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_one": employees_one},
    }
    return res


async def post_employees(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployees,
):
    user_id: Union[int, float] = raw_data.user_id
    manager_id: Union[int, float] = raw_data.manager_id
    full_name: str = raw_data.full_name
    department: str = raw_data.department
    date_of_birth: str = raw_data.date_of_birth
    joining_date: str = convert_to_datetime(raw_data.joining_date)
    avatar_url: str = raw_data.avatar_url
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "avatar_url": avatar_url,
        "department": department,
        "manager_id": manager_id,
        "joining_date": joining_date,
        "date_of_birth": date_of_birth,
    }
    new_employees = models.Employees(**record_to_be_added)
    db.add(new_employees)
    db.commit()
    db.refresh(new_employees)
    employees_inserted_record = new_employees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_inserted_record": employees_inserted_record},
    }
    return res


async def put_employees_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    manager_id: Union[int, float] = raw_data.manager_id
    full_name: str = raw_data.full_name
    department: str = raw_data.department
    date_of_birth: str = raw_data.date_of_birth
    joining_date: str = convert_to_datetime(raw_data.joining_date)
    avatar_url: str = raw_data.avatar_url
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))
    employees_edited_record = query.first()

    if employees_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "avatar_url": avatar_url,
            "department": department,
            "manager_id": manager_id,
            "joining_date": joining_date,
            "date_of_birth": date_of_birth,
        }.items():
            setattr(employees_edited_record, key, value)

        db.commit()

        db.refresh(employees_edited_record)

        employees_edited_record = (
            employees_edited_record.to_dict()
            if hasattr(employees_edited_record, "to_dict")
            else vars(employees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_edited_record": employees_edited_record},
    }
    return res


async def delete_employees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employees_deleted = record_to_delete.to_dict()
    else:
        employees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_deleted": employees_deleted},
    }
    return res


async def get_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    leave_requests_one = query.first()

    leave_requests_one = (
        (
            leave_requests_one.to_dict()
            if hasattr(leave_requests_one, "to_dict")
            else vars(leave_requests_one)
        )
        if leave_requests_one
        else leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_one": leave_requests_one},
    }
    return res


async def post_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveRequests,
):
    employee_id: Union[int, float] = raw_data.employee_id
    reviewed_by: Union[int, float] = raw_data.reviewed_by
    leave_type: str = raw_data.leave_type
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    total_days: Union[int, float] = raw_data.total_days
    reason: str = raw_data.reason
    status: str = raw_data.status
    reviewer_comment: str = raw_data.reviewer_comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "end_date": end_date,
        "leave_type": leave_type,
        "start_date": start_date,
        "total_days": total_days,
        "employee_id": employee_id,
        "reviewed_by": reviewed_by,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "reviewer_comment": reviewer_comment,
    }
    new_leave_requests = models.LeaveRequests(**record_to_be_added)
    db.add(new_leave_requests)
    db.commit()
    db.refresh(new_leave_requests)
    leave_requests_inserted_record = new_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_inserted_record": leave_requests_inserted_record},
    }
    return res


async def put_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveRequestsId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    reviewed_by: Union[int, float] = raw_data.reviewed_by
    leave_type: str = raw_data.leave_type
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    total_days: Union[int, float] = raw_data.total_days
    reason: str = raw_data.reason
    status: str = raw_data.status
    reviewer_comment: str = raw_data.reviewer_comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))
    leave_requests_edited_record = query.first()

    if leave_requests_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "end_date": end_date,
            "leave_type": leave_type,
            "start_date": start_date,
            "total_days": total_days,
            "employee_id": employee_id,
            "reviewed_by": reviewed_by,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "reviewer_comment": reviewer_comment,
        }.items():
            setattr(leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(leave_requests_edited_record)

        leave_requests_edited_record = (
            leave_requests_edited_record.to_dict()
            if hasattr(leave_requests_edited_record, "to_dict")
            else vars(leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_edited_record": leave_requests_edited_record},
    }
    return res


async def delete_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_requests_deleted = record_to_delete.to_dict()
    else:
        leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_deleted": leave_requests_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_id: Union[int, float] = raw_data.recipient_id
    type: str = raw_data.type
    title: str = raw_data.title
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "title": title,
        "is_read": is_read,
        "message": message,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
        "related_entity_id": related_entity_id,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_id: Union[int, float] = raw_data.recipient_id
    type: str = raw_data.type
    title: str = raw_data.title
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "title": title,
            "is_read": is_read,
            "message": message,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
            "related_entity_id": related_entity_id,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_leave_balances_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveBalancesId,
):
    id: str = raw_data.id
    employee_id: Union[int, float] = raw_data.employee_id
    leave_type: str = raw_data.leave_type
    year: Union[int, float] = raw_data.year
    total_allocated: Union[int, float] = raw_data.total_allocated
    used_days: Union[int, float] = raw_data.used_days
    carry_forward_days: Union[int, float] = raw_data.carry_forward_days

    query = db.query(models.LeaveBalances)
    query = query.filter(and_(models.LeaveBalances.id == id))
    leave_balances_edited_record = query.first()

    if leave_balances_edited_record:
        for key, value in {
            "id": id,
            "year": year,
            "used_days": used_days,
            "leave_type": leave_type,
            "employee_id": employee_id,
            "total_allocated": total_allocated,
            "carry_forward_days": carry_forward_days,
        }.items():
            setattr(leave_balances_edited_record, key, value)

        db.commit()

        db.refresh(leave_balances_edited_record)

        leave_balances_edited_record = (
            leave_balances_edited_record.to_dict()
            if hasattr(leave_balances_edited_record, "to_dict")
            else vars(leave_balances_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_balances_edited_record": leave_balances_edited_record},
    }
    return res


async def delete_leave_balances_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveBalances)
    query = query.filter(and_(models.LeaveBalances.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_balances_deleted = record_to_delete.to_dict()
    else:
        leave_balances_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_balances_deleted": leave_balances_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_leave_policies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeavePolicies)
    query = query.filter(and_(models.LeavePolicies.id == id))

    leave_policies_one = query.first()

    leave_policies_one = (
        (
            leave_policies_one.to_dict()
            if hasattr(leave_policies_one, "to_dict")
            else vars(leave_policies_one)
        )
        if leave_policies_one
        else leave_policies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_policies_one": leave_policies_one},
    }
    return res


async def post_leave_policies(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeavePolicies,
):
    leave_type: str = raw_data.leave_type
    default_days: Union[int, float] = raw_data.default_days
    carry_forward_allowed: Union[int, float] = raw_data.carry_forward_allowed
    max_carry_forward_days: Union[int, float] = raw_data.max_carry_forward_days
    applicable_from_year: Union[int, float] = raw_data.applicable_from_year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "leave_type": leave_type,
        "default_days": default_days,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "applicable_from_year": applicable_from_year,
        "carry_forward_allowed": carry_forward_allowed,
        "max_carry_forward_days": max_carry_forward_days,
    }
    new_leave_policies = models.LeavePolicies(**record_to_be_added)
    db.add(new_leave_policies)
    db.commit()
    db.refresh(new_leave_policies)
    leave_policies_inserted_record = new_leave_policies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_policies_inserted_record": leave_policies_inserted_record},
    }
    return res


async def put_leave_policies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeavePoliciesId,
):
    id: str = raw_data.id
    leave_type: str = raw_data.leave_type
    default_days: Union[int, float] = raw_data.default_days
    carry_forward_allowed: Union[int, float] = raw_data.carry_forward_allowed
    max_carry_forward_days: Union[int, float] = raw_data.max_carry_forward_days
    applicable_from_year: Union[int, float] = raw_data.applicable_from_year
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeavePolicies)
    query = query.filter(and_(models.LeavePolicies.id == id))
    leave_policies_edited_record = query.first()

    if leave_policies_edited_record:
        for key, value in {
            "id": id,
            "leave_type": leave_type,
            "default_days": default_days,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "applicable_from_year": applicable_from_year,
            "carry_forward_allowed": carry_forward_allowed,
            "max_carry_forward_days": max_carry_forward_days,
        }.items():
            setattr(leave_policies_edited_record, key, value)

        db.commit()

        db.refresh(leave_policies_edited_record)

        leave_policies_edited_record = (
            leave_policies_edited_record.to_dict()
            if hasattr(leave_policies_edited_record, "to_dict")
            else vars(leave_policies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_policies_edited_record": leave_policies_edited_record},
    }
    return res


async def delete_leave_policies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeavePolicies)
    query = query.filter(and_(models.LeavePolicies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_policies_deleted = record_to_delete.to_dict()
    else:
        leave_policies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_policies_deleted": leave_policies_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """KrjxXQdsToi142aqzz_C_mDLQvr8m06je7HID0gPS7c=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
