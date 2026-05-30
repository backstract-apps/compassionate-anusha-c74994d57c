

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-cd1808b832064a41ae0fc4a9ec6b9339-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAxMjMwMTUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3Nzk5LThlMDEtNzM5MC04MTQxLTdjNTE3NDY2ZGE2NyJdfSwicnciOnsibnMiOlsiMDE5ZTc3OTktOGUwMS03MzkwLTgxNDEtN2M1MTc0NjZkYTY3Il19fSwicmlkIjoiNzUwMmRhMjgtZmMyYi00OTdmLTg3ODctMmY3ZjhlMDQzOGRhIn0.QlRg3uDfiUcpcdOjkX_8vRNAmwXisoiatClSeZ42iG3LTnw-H4-cW3hoTlThbPOKY6XnPcsdRB73L1Bh8ndICw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

