from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BookingRequests(BaseModel):
    client_id: int
    designer_profile_id: int
    project_title: str
    description: str
    start_date: str
    end_date: str
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBookingRequests(BaseModel):
    client_id: int
    designer_profile_id: int
    project_title: str
    description: str
    start_date: str
    end_date: str
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DesignerProfiles(BaseModel):
    user_id: int
    display_name: str
    bio: Optional[str]=None
    hourly_rate: float
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDesignerProfiles(BaseModel):
    user_id: int
    display_name: str
    bio: Optional[str]=None
    hourly_rate: float
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DesignerSkillTags(BaseModel):
    designer_profile_id: int
    skill_tag_id: int
    created_at_dt: Optional[Any]=None


class ReadDesignerSkillTags(BaseModel):
    designer_profile_id: int
    skill_tag_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PortfolioImages(BaseModel):
    designer_profile_id: int
    image_url: str
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadPortfolioImages(BaseModel):
    designer_profile_id: int
    image_url: str
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SkillTags(BaseModel):
    name: str
    created_at_dt: Optional[Any]=None


class ReadSkillTags(BaseModel):
    name: str
    created_at_dt: Optional[Any]=None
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




class PostSkillTags(BaseModel):
    name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPortfolioImages(BaseModel):
    designer_profile_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPortfolioImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    designer_profile_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDesignerSkillTags(BaseModel):
    designer_profile_id: Union[int, float] = Field(...)
    skill_tag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDesignerSkillTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    designer_profile_id: Union[int, float] = Field(...)
    skill_tag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookingRequests(BaseModel):
    client_id: Union[int, float] = Field(...)
    designer_profile_id: Union[int, float] = Field(...)
    project_title: str = Field(..., max_length=200)
    description: str = Field(..., max_length=100)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    client_id: Union[int, float] = Field(...)
    designer_profile_id: Union[int, float] = Field(...)
    project_title: str = Field(..., max_length=200)
    description: str = Field(..., max_length=100)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSkillTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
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



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDesignerProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    bio: Optional[str]=None
    hourly_rate: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDesignerProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    bio: Optional[str]=None
    hourly_rate: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSkillTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_skill_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDesignerSkillTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_designer_skill_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPortfolioImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_portfolio_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDesignerSkillTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_designer_skill_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_booking_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSkillTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_skill_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePortfolioImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_portfolio_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_booking_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDesignerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_designer_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDesignerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_designer_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
