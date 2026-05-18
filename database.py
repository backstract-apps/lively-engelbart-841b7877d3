

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-63229ff7c9914d2a98f76cec0e16c570-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzkwOTMxNTIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUzYTM3LTFhMDEtNzJiMy1iOTg2LTYyYzg0OTJjMjEwYSJdfSwicnciOnsibnMiOlsiMDE5ZTNhMzctMWEwMS03MmIzLWI5ODYtNjJjODQ5MmMyMTBhIl19fSwicmlkIjoiMzRjMGMzYzgtMTQyYS00NmZmLWFjYjktOGZkM2VkMWU2MjNkIn0.j3FF7ZwsxuhNzLVtn_tAyMpLQr6IQK2LJ-WSEN-O-cILs-J70WhvnIdksW_MHCXxYE0egPDagSrbzW2WQ9lABA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

