# Pydantic Schema Patterns

## Base Schemas
```python
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from uuid import UUID

class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime
```

## CRUD Schema Pattern
```python
# Base - shared fields
class UserBase(BaseModel):
    email: str = Field(..., example="user@example.com")
    name: str = Field(..., min_length=1, max_length=100)

# Create - input for POST
class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

# Update - optional fields for PATCH
class UserUpdate(BaseModel):
    email: str | None = None
    name: str | None = None
    password: str | None = Field(None, min_length=8)

# Read - output with ID and timestamps
class UserRead(UserBase, TimestampMixin):
    id: UUID
    is_active: bool = True

# InDB - internal with hashed password
class UserInDB(UserRead):
    hashed_password: str
```

## Nested Schemas
```python
class PostRead(BaseSchema):
    id: UUID
    title: str
    content: str
    author: UserRead  # Nested user

class PostWithComments(PostRead):
    comments: list[CommentRead] = []
```

## Pagination
```python
from typing import Generic, TypeVar

T = TypeVar("T")

class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    pages: int
    has_next: bool
    has_prev: bool
```

## Validation Examples
```python
from pydantic import field_validator, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    
    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain uppercase")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain a digit")
        return v
```

## Response Wrappers
```python
class SuccessResponse(BaseModel):
    success: bool = True
    message: str = "Operation completed"
    data: dict | None = None

class DeleteResponse(BaseModel):
    deleted: bool = True
    id: UUID
```
