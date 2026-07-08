from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Double
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel, Field
from datetime import datetime

DATABASE_URL = "mysql+pymysql://root:123456@localhost/smart_home"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

app = FastAPI()

# Model
class SmartHomePlan(Base):
    __tablename__ = "smart_home_plans"

    id = Column(Integer, primary_key=True, index=True)
    plan_code = Column(String(50), unique=True, nullable=False)
    plan_name = Column(String(255), nullable=False)
    device_quantity = Column(Integer, nullable=False)
    price = Column(Double, nullable=False)

Base.metadata.create_all(bind=engine)

# Schema
class PlanCreate(BaseModel):
    plan_code: str = Field(min_length=3)
    plan_name: str = Field(min_length=3)
    device_quantity: int = Field(gt=0)
    price: float = Field(gt=0)

# Database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Response
def response(status, message, error, data, path):
    return {
        "statusCode": status,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now().isoformat()
    }

# POST
@app.post("/smart-home-plans", status_code=201)
def create_plan(plan: PlanCreate, db: Session = Depends(get_db)):

    if db.query(SmartHomePlan).filter(
        SmartHomePlan.plan_code == plan.plan_code
    ).first():
        raise HTTPException(400, "Plan code already exists")

    try:
        new_plan = SmartHomePlan(**plan.model_dump())
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)

        return response(
            201,
            "Thêm gói thiết bị thành công",
            None,
            new_plan.__dict__,
            "/smart-home-plans"
        )

    except:
        db.rollback()
        raise

# GET ALL
@app.get("/smart-home-plans")
def get_plans(db: Session = Depends(get_db)):
    return response(
        200,
        "Lấy danh sách thành công",
        None,
        db.query(SmartHomePlan).all(),
        "/smart-home-plans"
    )

# GET DETAIL
@app.get("/smart-home-plans/{plan_id}")
def get_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(SmartHomePlan).filter(
        SmartHomePlan.id == plan_id
    ).first()

    if not plan:
        raise HTTPException(404, "Plan not found")

    return response(
        200,
        "Lấy chi tiết thành công",
        None,
        plan,
        f"/smart-home-plans/{plan_id}"
    )