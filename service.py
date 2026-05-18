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


async def get_skill_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.SkillTags)

    skill_tags_all = query.all()
    skill_tags_all = (
        [new_data.to_dict() for new_data in skill_tags_all]
        if skill_tags_all
        else skill_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"skill_tags_all": skill_tags_all},
    }
    return res


async def get_skill_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SkillTags)
    query = query.filter(and_(models.SkillTags.id == id))

    skill_tags_one = query.first()

    skill_tags_one = (
        (
            skill_tags_one.to_dict()
            if hasattr(skill_tags_one, "to_dict")
            else vars(skill_tags_one)
        )
        if skill_tags_one
        else skill_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"skill_tags_one": skill_tags_one},
    }
    return res


async def post_skill_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostSkillTags,
):
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"name": name, "created_at_dt": created_at_dt}
    new_skill_tags = models.SkillTags(**record_to_be_added)
    db.add(new_skill_tags)
    db.commit()
    db.refresh(new_skill_tags)
    skill_tags_inserted_record = new_skill_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"skill_tags_inserted_record": skill_tags_inserted_record},
    }
    return res


async def get_booking_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.BookingRequests)

    booking_requests_all = query.all()
    booking_requests_all = (
        [new_data.to_dict() for new_data in booking_requests_all]
        if booking_requests_all
        else booking_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_requests_all": booking_requests_all},
    }
    return res


async def get_designer_skill_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.DesignerSkillTags)

    designer_skill_tags_all = query.all()
    designer_skill_tags_all = (
        [new_data.to_dict() for new_data in designer_skill_tags_all]
        if designer_skill_tags_all
        else designer_skill_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_skill_tags_all": designer_skill_tags_all},
    }
    return res


async def get_designer_skill_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DesignerSkillTags)
    query = query.filter(and_(models.DesignerSkillTags.id == id))

    designer_skill_tags_one = query.first()

    designer_skill_tags_one = (
        (
            designer_skill_tags_one.to_dict()
            if hasattr(designer_skill_tags_one, "to_dict")
            else vars(designer_skill_tags_one)
        )
        if designer_skill_tags_one
        else designer_skill_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_skill_tags_one": designer_skill_tags_one},
    }
    return res


async def get_designer_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.DesignerProfiles)

    designer_profiles_all = query.all()
    designer_profiles_all = (
        [new_data.to_dict() for new_data in designer_profiles_all]
        if designer_profiles_all
        else designer_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_profiles_all": designer_profiles_all},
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


async def get_portfolio_images(
    request: Request,
    db: Session,
):

    query = db.query(models.PortfolioImages)

    portfolio_images_all = query.all()
    portfolio_images_all = (
        [new_data.to_dict() for new_data in portfolio_images_all]
        if portfolio_images_all
        else portfolio_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_images_all": portfolio_images_all},
    }
    return res


async def get_portfolio_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PortfolioImages)
    query = query.filter(and_(models.PortfolioImages.id == id))

    portfolio_images_one = query.first()

    portfolio_images_one = (
        (
            portfolio_images_one.to_dict()
            if hasattr(portfolio_images_one, "to_dict")
            else vars(portfolio_images_one)
        )
        if portfolio_images_one
        else portfolio_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_images_one": portfolio_images_one},
    }
    return res


async def post_portfolio_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostPortfolioImages,
):
    designer_profile_id: Union[int, float] = raw_data.designer_profile_id
    image_url: str = raw_data.image_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "designer_profile_id": designer_profile_id,
    }
    new_portfolio_images = models.PortfolioImages(**record_to_be_added)
    db.add(new_portfolio_images)
    db.commit()
    db.refresh(new_portfolio_images)
    portfolio_images_inserted_record = new_portfolio_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_images_inserted_record": portfolio_images_inserted_record},
    }
    return res


async def put_portfolio_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPortfolioImagesId,
):
    id: str = raw_data.id
    designer_profile_id: Union[int, float] = raw_data.designer_profile_id
    image_url: str = raw_data.image_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PortfolioImages)
    query = query.filter(and_(models.PortfolioImages.id == id))
    portfolio_images_edited_record = query.first()

    if portfolio_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "designer_profile_id": designer_profile_id,
        }.items():
            setattr(portfolio_images_edited_record, key, value)

        db.commit()

        db.refresh(portfolio_images_edited_record)

        portfolio_images_edited_record = (
            portfolio_images_edited_record.to_dict()
            if hasattr(portfolio_images_edited_record, "to_dict")
            else vars(portfolio_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_images_edited_record": portfolio_images_edited_record},
    }
    return res


async def post_designer_skill_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostDesignerSkillTags,
):
    designer_profile_id: Union[int, float] = raw_data.designer_profile_id
    skill_tag_id: Union[int, float] = raw_data.skill_tag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "skill_tag_id": skill_tag_id,
        "created_at_dt": created_at_dt,
        "designer_profile_id": designer_profile_id,
    }
    new_designer_skill_tags = models.DesignerSkillTags(**record_to_be_added)
    db.add(new_designer_skill_tags)
    db.commit()
    db.refresh(new_designer_skill_tags)
    designer_skill_tags_inserted_record = new_designer_skill_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "designer_skill_tags_inserted_record": designer_skill_tags_inserted_record
        },
    }
    return res


async def put_designer_skill_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDesignerSkillTagsId,
):
    id: str = raw_data.id
    designer_profile_id: Union[int, float] = raw_data.designer_profile_id
    skill_tag_id: Union[int, float] = raw_data.skill_tag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DesignerSkillTags)
    query = query.filter(and_(models.DesignerSkillTags.id == id))
    designer_skill_tags_edited_record = query.first()

    if designer_skill_tags_edited_record:
        for key, value in {
            "id": id,
            "skill_tag_id": skill_tag_id,
            "created_at_dt": created_at_dt,
            "designer_profile_id": designer_profile_id,
        }.items():
            setattr(designer_skill_tags_edited_record, key, value)

        db.commit()

        db.refresh(designer_skill_tags_edited_record)

        designer_skill_tags_edited_record = (
            designer_skill_tags_edited_record.to_dict()
            if hasattr(designer_skill_tags_edited_record, "to_dict")
            else vars(designer_skill_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "designer_skill_tags_edited_record": designer_skill_tags_edited_record
        },
    }
    return res


async def delete_designer_skill_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DesignerSkillTags)
    query = query.filter(and_(models.DesignerSkillTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        designer_skill_tags_deleted = record_to_delete.to_dict()
    else:
        designer_skill_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_skill_tags_deleted": designer_skill_tags_deleted},
    }
    return res


async def get_booking_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingRequests)
    query = query.filter(and_(models.BookingRequests.id == id))

    booking_requests_one = query.first()

    booking_requests_one = (
        (
            booking_requests_one.to_dict()
            if hasattr(booking_requests_one, "to_dict")
            else vars(booking_requests_one)
        )
        if booking_requests_one
        else booking_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_requests_one": booking_requests_one},
    }
    return res


async def post_booking_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookingRequests,
):
    client_id: Union[int, float] = raw_data.client_id
    designer_profile_id: Union[int, float] = raw_data.designer_profile_id
    project_title: str = raw_data.project_title
    description: str = raw_data.description
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "end_date": end_date,
        "client_id": client_id,
        "start_date": start_date,
        "description": description,
        "created_at_dt": created_at_dt,
        "project_title": project_title,
        "updated_at_dt": updated_at_dt,
        "designer_profile_id": designer_profile_id,
    }
    new_booking_requests = models.BookingRequests(**record_to_be_added)
    db.add(new_booking_requests)
    db.commit()
    db.refresh(new_booking_requests)
    booking_requests_inserted_record = new_booking_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_requests_inserted_record": booking_requests_inserted_record},
    }
    return res


async def put_booking_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingRequestsId,
):
    id: str = raw_data.id
    client_id: Union[int, float] = raw_data.client_id
    designer_profile_id: Union[int, float] = raw_data.designer_profile_id
    project_title: str = raw_data.project_title
    description: str = raw_data.description
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BookingRequests)
    query = query.filter(and_(models.BookingRequests.id == id))
    booking_requests_edited_record = query.first()

    if booking_requests_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "end_date": end_date,
            "client_id": client_id,
            "start_date": start_date,
            "description": description,
            "created_at_dt": created_at_dt,
            "project_title": project_title,
            "updated_at_dt": updated_at_dt,
            "designer_profile_id": designer_profile_id,
        }.items():
            setattr(booking_requests_edited_record, key, value)

        db.commit()

        db.refresh(booking_requests_edited_record)

        booking_requests_edited_record = (
            booking_requests_edited_record.to_dict()
            if hasattr(booking_requests_edited_record, "to_dict")
            else vars(booking_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_requests_edited_record": booking_requests_edited_record},
    }
    return res


async def put_skill_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSkillTagsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SkillTags)
    query = query.filter(and_(models.SkillTags.id == id))
    skill_tags_edited_record = query.first()

    if skill_tags_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(skill_tags_edited_record, key, value)

        db.commit()

        db.refresh(skill_tags_edited_record)

        skill_tags_edited_record = (
            skill_tags_edited_record.to_dict()
            if hasattr(skill_tags_edited_record, "to_dict")
            else vars(skill_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"skill_tags_edited_record": skill_tags_edited_record},
    }
    return res


async def delete_skill_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SkillTags)
    query = query.filter(and_(models.SkillTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        skill_tags_deleted = record_to_delete.to_dict()
    else:
        skill_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"skill_tags_deleted": skill_tags_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaC5zb3RpQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICJhMWE5YmEwMzcwZTA0ZmM5OTg0YzRlYzYxMzljYWIxMCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJheXVzaC5zb3RpIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc5Njk3OTc4LCAiZXhwaXJ5X3RpbWUiOiAxNzc5Njk3OTc4felB5cf8a58XMe74bmqh30TpqCx1Qi-C8UcpHrmK_M_YM7a2MMiuuYLCi2reDWVJTi0J2qZwnHgVyRw9N90BUAQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_63229ff7c9914d2a98f76cec0e16c570",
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


async def delete_portfolio_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PortfolioImages)
    query = query.filter(and_(models.PortfolioImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        portfolio_images_deleted = record_to_delete.to_dict()
    else:
        portfolio_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"portfolio_images_deleted": portfolio_images_deleted},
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
            """GtsSmu4oKQ1ppb_BWaPgACLJ7HQUkEU9U5fvaeXkpeQ=""",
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

    secret_key = """GtsSmu4oKQ1ppb_BWaPgACLJ7HQUkEU9U5fvaeXkpeQ="""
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


async def delete_booking_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingRequests)
    query = query.filter(and_(models.BookingRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        booking_requests_deleted = record_to_delete.to_dict()
    else:
        booking_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_requests_deleted": booking_requests_deleted},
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

    secret_key = """GtsSmu4oKQ1ppb_BWaPgACLJ7HQUkEU9U5fvaeXkpeQ="""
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


async def get_designer_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DesignerProfiles)
    query = query.filter(and_(models.DesignerProfiles.id == id))

    designer_profiles_one = query.first()

    designer_profiles_one = (
        (
            designer_profiles_one.to_dict()
            if hasattr(designer_profiles_one, "to_dict")
            else vars(designer_profiles_one)
        )
        if designer_profiles_one
        else designer_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_profiles_one": designer_profiles_one},
    }
    return res


async def post_designer_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostDesignerProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    hourly_rate: float = raw_data.hourly_rate
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "is_active": is_active,
        "hourly_rate": hourly_rate,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_designer_profiles = models.DesignerProfiles(**record_to_be_added)
    db.add(new_designer_profiles)
    db.commit()
    db.refresh(new_designer_profiles)
    designer_profiles_inserted_record = new_designer_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "designer_profiles_inserted_record": designer_profiles_inserted_record
        },
    }
    return res


async def put_designer_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDesignerProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    bio: str = raw_data.bio
    hourly_rate: float = raw_data.hourly_rate
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.DesignerProfiles)
    query = query.filter(and_(models.DesignerProfiles.id == id))
    designer_profiles_edited_record = query.first()

    if designer_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "is_active": is_active,
            "hourly_rate": hourly_rate,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(designer_profiles_edited_record, key, value)

        db.commit()

        db.refresh(designer_profiles_edited_record)

        designer_profiles_edited_record = (
            designer_profiles_edited_record.to_dict()
            if hasattr(designer_profiles_edited_record, "to_dict")
            else vars(designer_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_profiles_edited_record": designer_profiles_edited_record},
    }
    return res


async def delete_designer_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DesignerProfiles)
    query = query.filter(and_(models.DesignerProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        designer_profiles_deleted = record_to_delete.to_dict()
    else:
        designer_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"designer_profiles_deleted": designer_profiles_deleted},
    }
    return res
