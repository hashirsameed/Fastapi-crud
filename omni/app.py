from contextlib import asynccontextmanager
from datetime import datetime , timezone
from typing import Annotated, Generic , Optional , TypeVar
from fastapi import Depends, FastAPI, HTTPException, Response
from httpx import _status_codes
from pydantic import BaseModel
from sqlmodel import SQLModel, Session, create_engine , Field , select


class Campaign(SQLModel, table=True):
    campaign_id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    due_date: Optional[datetime] = Field(default=None, index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True
    )


class CreateCampaign(SQLModel):
    name:str
    due_date:datetime | None = None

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
    with Session(engine) as session:
        if not session.exec(select(Campaign)).first():
            session.add_all([
                    Campaign(name="summer launch",due_date=datetime.now()),
                    Campaign(name="Black day", due_date=datetime.now())
            ])
            session.commit()
    yield

app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Hello from the omni app!"}

T = TypeVar("T")

class Response(BaseModel , Generic[T]):
    data:T


@app.get("/campaigns",response_model=Response[list[Campaign]])
async def get_campaigns(session:SessionDEP):
    data = session.exec(select(Campaign)).all()
    return {"data": data}

@app.get("/campaigns/{campaign_id}" , response_model=Response[Campaign])
async def read_campaign(id: int , session:SessionDEP):
    data = session.get(Campaign , id)
    if not data :
        raise HTTPException(status_code=404)
    return {"data":data}

@app.post("/campaigns",status_code=201 ,response_model=Response[Campaign])
async def create_campaign(campaign: CreateCampaign , session:SessionDEP):
    db_campaign = Campaign.model_validate(campaign)
    session.add(db_campaign)
    session.commit()
    session.refresh(db_campaign)
    return {"data": db_campaign}

@app.put("/campaigns/{campaign_id}", response_model= Response[Campaign])
async def update_campaign(campaign_id:int,campaign:CreateCampaign , session:SessionDEP):
    data = session.get(Campaign,campaign_id)
    if not data:
        raise HTTPException(status_code=404)
    data.name = campaign.name
    data.due_date = campaign.due_date
    session.add(data)
    session.commit()
    session.refresh(data)
    return {"data":data}

@app.delete("/campaigns/{campaign_id}" ,status_code= 204)
async def delete_campaign(id:int,session:SessionDEP):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code=404)
    session.delete(data)
    session.commit()
