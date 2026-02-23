from fastapi import FastAPI, APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
import io
import base64
from PyPDF2 import PdfReader
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import pandas as pd
import csv
from emergentintegrations.llm.chat import LlmChat, UserMessage


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 10080  # 7 days

# AI Config
EMERGENT_LLM_KEY = os.getenv("EMERGENT_LLM_KEY")

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# Predefined Categories
PREDEFINED_CATEGORIES = [
    {"name": "Food & Dining", "icon": "restaurant"},
    {"name": "Transportation", "icon": "car"},
    {"name": "Shopping", "icon": "shopping-bag"},
    {"name": "Bills & Utilities", "icon": "receipt"},
    {"name": "Entertainment", "icon": "ticket"},
    {"name": "Healthcare", "icon": "medical"},
    {"name": "Education", "icon": "book"},
    {"name": "Groceries", "icon": "cart"},
    {"name": "Travel", "icon": "airplane"},
    {"name": "Other", "icon": "help-circle"}
]


# Models
class UserCreate(BaseModel):
    email: str
    password: str
    name: str

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class ExpenseCreate(BaseModel):
    amount: float
    category: str
    description: str
    date: str
    payment_method: Optional[str] = "Other"

class Expense(BaseModel):
    id: str
    user_id: str
    amount: float
    category: str
    description: str
    date: str
    payment_method: str
    created_at: datetime

class CategoryCreate(BaseModel):
    name: str
    icon: str = "help-circle"

class Category(BaseModel):
    id: str
    user_id: str
    name: str
    icon: str
    type: str  # predefined or custom
    created_at: datetime

class SMSData(BaseModel):
    sms_text: str

class AnalyticsResponse(BaseModel):
    total_expenses: float
    monthly_expenses: dict
    category_breakdown: dict


# Helper Functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")


# AI Helper Functions
async def categorize_expense_with_ai(description: str) -> str:
    """Use AI to predict expense category"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"categorize-{uuid.uuid4()}",
            system_message=f"""You are an expense categorization assistant. 
            Given a description, return ONLY the category name from this list: 
            {', '.join([c['name'] for c in PREDEFINED_CATEGORIES])}.
            Return exactly one category name, nothing else."""
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=f"Categorize this expense: {description}")
        response = await chat.send_message(user_message)
        
        # Clean up response
        category = response.strip()
        
        # Validate category
        valid_categories = [c['name'] for c in PREDEFINED_CATEGORIES]
        if category in valid_categories:
            return category
        return "Other"
    except Exception as e:
        logging.error(f"AI categorization error: {e}")
        return "Other"


async def parse_sms_with_ai(sms_text: str) -> dict:
    """Parse SMS to extract expense information"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"sms-parse-{uuid.uuid4()}",
            system_message="""You are an SMS parser for banking transactions.
            Extract amount, merchant/description, and date from SMS.
            Return ONLY a JSON object with keys: amount (float), description (string), date (YYYY-MM-DD format).
            If you can't extract certain info, use: amount=0.0, description='Unknown', date=today's date.
            Return ONLY valid JSON, no other text."""
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=f"Parse this bank SMS: {sms_text}")
        response = await chat.send_message(user_message)
        
        # Parse JSON response
        import json
        expense_data = json.loads(response.strip())
        
        # Add category prediction
        if expense_data.get('description'):
            expense_data['category'] = await categorize_expense_with_ai(expense_data['description'])
        else:
            expense_data['category'] = "Other"
            
        return expense_data
    except Exception as e:
        logging.error(f"SMS parsing error: {e}")
        return {"amount": 0.0, "description": "Unknown", "date": datetime.now().strftime("%Y-%m-%d"), "category": "Other"}


async def parse_statement_with_ai(text_content: str) -> List[dict]:
    """Parse bank statement text to extract multiple expenses"""
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"statement-parse-{uuid.uuid4()}",
            system_message="""You are a bank statement parser.
            Extract all transactions from the provided statement text.
            Return ONLY a JSON array of objects, each with: amount (float), description (string), date (YYYY-MM-DD).
            Return ONLY valid JSON array, no other text. If no transactions found, return []."""
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=f"Parse this bank statement and extract all transactions:\n\n{text_content[:5000]}")
        response = await chat.send_message(user_message)
        
        # Parse JSON response
        import json
        expenses = json.loads(response.strip())
        
        # Add categories
        for expense in expenses:
            if expense.get('description'):
                expense['category'] = await categorize_expense_with_ai(expense['description'])
            else:
                expense['category'] = "Other"
                
        return expenses
    except Exception as e:
        logging.error(f"Statement parsing error: {e}")
        return []


# Auth Routes
@api_router.post("/auth/register", response_model=Token)
async def register(user: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user.password)
    
    user_doc = {
        "id": user_id,
        "email": user.email,
        "name": user.name,
        "password_hash": hashed_password,
        "created_at": datetime.utcnow()
    }
    
    await db.users.insert_one(user_doc)
    
    # Initialize predefined categories for user
    for cat in PREDEFINED_CATEGORIES:
        cat_doc = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "name": cat["name"],
            "icon": cat["icon"],
            "type": "predefined",
            "created_at": datetime.utcnow()
        }
        await db.categories.insert_one(cat_doc)
    
    # Create token
    access_token = create_access_token({"sub": user_id})
    return {"access_token": access_token, "token_type": "bearer"}


@api_router.post("/auth/login", response_model=Token)
async def login(user: UserLogin):
    db_user = await db.users.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token({"sub": db_user["id"]})
    return {"access_token": access_token, "token_type": "bearer"}


# Expense Routes
@api_router.post("/expenses", response_model=Expense)
async def create_expense(expense: ExpenseCreate, user_id: str = Depends(get_current_user)):
    expense_id = str(uuid.uuid4())
    expense_doc = {
        "id": expense_id,
        "user_id": user_id,
        "amount": expense.amount,
        "category": expense.category,
        "description": expense.description,
        "date": expense.date,
        "payment_method": expense.payment_method,
        "created_at": datetime.utcnow()
    }
    
    await db.expenses.insert_one(expense_doc)
    return Expense(**expense_doc)


@api_router.get("/expenses", response_model=List[Expense])
async def get_expenses(user_id: str = Depends(get_current_user)):
    expenses = await db.expenses.find({"user_id": user_id}).sort("date", -1).to_list(1000)
    return [Expense(**exp) for exp in expenses]


@api_router.delete("/expenses/{expense_id}")
async def delete_expense(expense_id: str, user_id: str = Depends(get_current_user)):
    result = await db.expenses.delete_one({"id": expense_id, "user_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"message": "Expense deleted"}


# Category Routes
@api_router.get("/categories", response_model=List[Category])
async def get_categories(user_id: str = Depends(get_current_user)):
    categories = await db.categories.find({"user_id": user_id}).to_list(1000)
    return [Category(**cat) for cat in categories]


@api_router.post("/categories", response_model=Category)
async def create_category(category: CategoryCreate, user_id: str = Depends(get_current_user)):
    cat_id = str(uuid.uuid4())
    cat_doc = {
        "id": cat_id,
        "user_id": user_id,
        "name": category.name,
        "icon": category.icon,
        "type": "custom",
        "created_at": datetime.utcnow()
    }
    
    await db.categories.insert_one(cat_doc)
    return Category(**cat_doc)


# AI-Powered Routes
@api_router.post("/ai/categorize")
async def ai_categorize(description: str = Form(...), user_id: str = Depends(get_current_user)):
    category = await categorize_expense_with_ai(description)
    return {"category": category}


@api_router.post("/sms/parse")
async def parse_sms(sms_data: SMSData, user_id: str = Depends(get_current_user)):
    expense_info = await parse_sms_with_ai(sms_data.sms_text)
    return expense_info


@api_router.post("/statement/upload")
async def upload_statement(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user)
):
    try:
        file_content = await file.read()
        file_extension = file.filename.split('.')[-1].lower()
        
        text_content = ""
        
        # Parse based on file type
        if file_extension == 'pdf':
            # PDF parsing
            pdf_reader = PdfReader(io.BytesIO(file_content))
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
                
        elif file_extension == 'csv':
            # CSV parsing
            csv_data = file_content.decode('utf-8')
            text_content = csv_data
            
        elif file_extension in ['jpg', 'jpeg', 'png']:
            # Image OCR
            image = Image.open(io.BytesIO(file_content))
            text_content = pytesseract.image_to_string(image)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Parse with AI
        expenses = await parse_statement_with_ai(text_content)
        
        # Save expenses to database
        saved_expenses = []
        for exp_data in expenses:
            expense_id = str(uuid.uuid4())
            expense_doc = {
                "id": expense_id,
                "user_id": user_id,
                "amount": exp_data.get("amount", 0.0),
                "category": exp_data.get("category", "Other"),
                "description": exp_data.get("description", "Unknown"),
                "date": exp_data.get("date", datetime.now().strftime("%Y-%m-%d")),
                "payment_method": "Bank Statement",
                "created_at": datetime.utcnow()
            }
            await db.expenses.insert_one(expense_doc)
            saved_expenses.append(Expense(**expense_doc))
        
        return {
            "message": f"Successfully parsed {len(saved_expenses)} expenses",
            "expenses": saved_expenses
        }
        
    except Exception as e:
        logging.error(f"Statement upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing statement: {str(e)}")


# Analytics Routes
@api_router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(user_id: str = Depends(get_current_user)):
    expenses = await db.expenses.find({"user_id": user_id}).to_list(10000)
    
    if not expenses:
        return {
            "total_expenses": 0.0,
            "monthly_expenses": {},
            "category_breakdown": {}
        }
    
    # Calculate total
    total = sum(exp["amount"] for exp in expenses)
    
    # Monthly breakdown
    monthly = {}
    for exp in expenses:
        month_key = exp["date"][:7]  # YYYY-MM
        monthly[month_key] = monthly.get(month_key, 0) + exp["amount"]
    
    # Category breakdown
    category_totals = {}
    for exp in expenses:
        cat = exp["category"]
        category_totals[cat] = category_totals.get(cat, 0) + exp["amount"]
    
    return {
        "total_expenses": total,
        "monthly_expenses": monthly,
        "category_breakdown": category_totals
    }


# Health check
@api_router.get("/")
async def root():
    return {"message": "FinTool API is running"}


# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
