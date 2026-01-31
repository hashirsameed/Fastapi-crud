from contextlib import asynccontextmanager
from datetime import datetime
from random import randint
from time import timezone
from typing import Annotated , Optional
from fastapi import Depends, FastAPI, HTTPException, Response
from sqlmodel import SQLModel, Session, create_engine , Field , select


class Campaign(SQLModel, table=True):
    campaign_id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    due_date: Optional[datetime] = Field(default=None, index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True
    )


sqlite_file_name = "omni_database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session


SessionDEP = Annotated[Session,Depends(get_session)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with session(engine) as session:
        if not session.exec(select(campaign)).first():
            session.add_all([
                    campaign(name="summer launch",due_date=datetime.now()),
                    campaign(name="Black day", due_date=datetime.now())
            ])
            session.commit()
    yield

app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Hello from the omni app!"}
data = [
    {
    "campaign_id": 1,
    "name": "Summer Launch",
    "due_date":datetime.now().isoformat(),
    "created_at": datetime.now().isoformat(),
    },
    {
    "campaign_id": 2,
    "name": "Black day",
    "due_date":datetime.now().isoformat(),
    "created_at": datetime.now().isoformat(),
    }
]

@app.get("/campaigns")
async def get_campaigns():
    return {"campaigns": data}

@app.get("/campaigns/{campaign_id}")
async def get_campaign(campaign_id: int):
    for campaign in data:
        if campaign["campaign_id"] == campaign_id:
            return {"campaign":campaign}
    raise HTTPException(status_code=404, detail="not found")

@app.post("/campaigns",status_code=201)
async def create_campaign(body: dict):
    new = {
    "campaign_id": randint(3, 1000),
    "name": body.get("name"),
    "due_date":body.get("due_date"),
    "created_at": datetime.now(),
    }
    return {"campaign": new}

@app.put("/campaigns/{campaign_id}")
async def update_campaign(id:int,body:dict):
    for index,campaign in enumerate(data):
        if campaign["campaign_id"] == id:
            updated = {
                "campaign_id": id,
                "name": body.get("name"),
                "due_date":body.get("due_date"),
                "created_at": campaign.get("created_at"),
            }
            data[index] = updated
            return {"campaign": updated}
    raise HTTPException(status_code=404, detail="not found")

@app.delete("/campaigns/{campaign_id}")
async def delete_campaign(id:int):
    for index,campaign in enumerate(data):
        if campaign["campaign_id"] == id:
            data.pop(index)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail="not found")