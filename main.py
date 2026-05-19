import os
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from passlib.context import CryptContext
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel

import database as db
from doc_gen import create_pro_doc

from fastapi.exceptions import RequestValidationError
from fastapi import status
from fastapi.responses import JSONResponse

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)


# --- ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ ДЛЯ ОБРАБОТКИ УЧЕБНО-ТЕМАТИЧЕСКОГО ПЛАНА (УТП) ---
def prepare_utp_table(raw_themes):
    utp_rows = []
    section_counter = 0
    theme_counter = 0
    total_theory, total_practice, total_all = 0, 0, 0

    for item in raw_themes:
        if item.get("type") == "section":
            section_counter += 1
            theme_counter = 0 
            row_num = str(section_counter)
            row_name = f"Раздел {section_counter}. {item.get('title')}"
            utp_rows.append({
                "num": row_num, "name": row_name, "total": "—",
                "theory": "—", "practice": "—", "control": "—", "is_section": True
            })
        else:
            theme_counter += 1
            row_num = f"{section_counter}.{theme_counter}"
            row_name = item.get("title")
            theory = int(item.get("theory_hours", 0) or 0)
            practice = int(item.get("practice_hours", 0) or 0)
            total_row = theory + practice
            control = item.get("attestation_form") or "—"
            
            total_theory += theory
            total_practice += practice
            total_all += total_row
            
            utp_rows.append({
                "num": row_num, "name": row_name, "total": total_row,
                "theory": theory, "practice": practice, "control": control, "is_section": False
            })
            
    return {
        "utp_rows": utp_rows, "total_all": total_all,
        "total_theory": total_theory, "total_practice": total_practice
    }


# --- СХЕМЫ ДЛЯ ВАЛИДАЦИИ ДАННЫХ (PYDANTIC) ---
class ThemeSchema(BaseModel):
    type: str  
    num: Optional[str] = None
    title: str
    theory_hours: int = 0
    practice_hours: int = 0
    attestation_form: Optional[str] = None
    content_description: Optional[str] = None

class EvaluationCriteriaSchema(BaseModel):
    criteria_name: str
    result_desc: str
    score: int = 0

class ProgramContentSchema(BaseModel):
    content_title: str
    total_hours: int = 0

class ProgramCreateSchema(BaseModel):
    title: str
    direction: Optional[str] = None
    age_group_id: Optional[int] = 1 # Изменено для работы с ID
    total_hours: int = 0
    study_form: Optional[str] = None
    academic_year: Optional[str] = None
    developers: Optional[str] = None
    
    protocol_name: Optional[str] = "Протокол педсовета"
    protocol_num: Optional[str] = None
    protocol_date: Optional[str] = None  
    director_name: Optional[str] = "А.А Шестаков"
    order_num: Optional[str] = None
    
    normative_docs: List[int] = []  
    relevance: Optional[str] = None
    goal: Optional[str] = None
    
    # Массивы строк
    tasks: List[str] = []  
    knowledge_results: List[str] = []  
    skills_results: List[str] = []     
    results_subject: List[str] = []  
    results_meta: List[str] = []  
    results_personal: List[str] = []  
    
    intermediate_attestation: Optional[str] = None
    schedule_mode: Optional[str] = None
    org_features: Optional[str] = None
    final_attestation: Optional[str] = None
    
    equipment: List[str] = []  
    themes: List[ThemeSchema] = []  

    control_forms: List[str] = [] 
    control_general_rules: Optional[str] = None
    final_assessment_rules: Optional[str] = None
    final_control_form: Optional[str] = None
    final_assessment_procedure: Optional[str] = None
    passed_description: Optional[str] = None
    failed_description: Optional[str] = None
    presentation_requirements: Optional[str] = None
    project_description: Optional[str] = None
    pass_score: Optional[int] = 10

    calendar_note: Optional[str] = None
    total_days: Optional[int] = 8
    calendar_matrix: Dict[str, Any] = {}  

    criteria: List[EvaluationCriteriaSchema] = []  
    contents: List[ProgramContentSchema] = []

class UserAuth(BaseModel):
    username: str
    password: str


app = FastAPI()

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    print(f"🛑 ОШИБКА ВАЛИДАЦИИ: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
    )

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
app.add_middleware(SessionMiddleware, secret_key="SUPER_SECRET_KEY_HACATON")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user_id = request.session.get("user_id")
    if not user_id: return RedirectResponse(url="/login", status_code=303)
    username = request.session.get("username")
    programs = db.get_user_programs(user_id=user_id)
    return templates.TemplateResponse(request, "index.html", {"programs": programs, "user": {"username": username}})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {})

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {})

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)

@app.get("/editor", response_class=HTMLResponse)
async def editor_page(request: Request):
    user_id = request.session.get("user_id")
    if not user_id: return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(request, "editor.html")

@app.get("/api/dictionaries")
async def api_get_dictionaries():
    return db.get_dictionaries()

import json # Убедись, что это есть в самом верху main.py, где остальные импорты!

@app.post("/api/programs/save")
async def api_save_program(program_data: ProgramCreateSchema, request: Request):
    user_id = request.session.get("user_id")
    if not user_id: 
        raise HTTPException(status_code=401, detail="Необходимо авторизоваться")
    
    try:
        program_dict = program_data.dict()
        themes_list = program_dict.pop('themes', [])
        criteria_list = program_dict.pop('criteria', [])
        contents_list = program_dict.pop('contents', [])
        
        # === ВОТ ЭТО СПАСЕТ MYSQL ОТ ОШИБКИ 1064 ===
        # Превращаем все питоновские списки в обычные текстовые строки формата JSON
        list_fields = [
            'normative_docs', 'tasks', 'knowledge_results', 'skills_results',
            'results_subject', 'results_meta', 'results_personal',
            'equipment', 'control_forms', 'calendar_matrix'
        ]
        for field in list_fields:
            if field in program_dict:
                # Сериализуем в строку, чтобы MySQL съела это как текст
                program_dict[field] = json.dumps(program_dict[field], ensure_ascii=False)
        
        # Отправляем в базу
        new_program_id = db.save_full_program(
            user_id=user_id, 
            p=program_dict, 
            themes=themes_list, 
            criteria=criteria_list, 
            contents=contents_list
        )
        return {"status": "success", "program_id": new_program_id}
        
    except Exception as e:
        import traceback
        traceback.print_exc() # Это выведет красивую ошибку в терминал, если что
        print(f"Ошибка сохранения: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/programs/download/{program_id}")
async def download_program(program_id: int, request: Request, bg_tasks: BackgroundTasks):
    user_id = request.session.get("user_id")
    if not user_id: raise HTTPException(status_code=401, detail="Авторизуйтесь")

    data = db.get_full_program_data(program_id)
    if not data or data.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Программа не найдена или нет прав")

    file_path = f"Хакатон (2).docx"
    try:
        age_categories = {1: "7-10 лет", 2: "11-14 лет", 3: "15-17 лет", 4: "10-17 лет"}
        rel_text = data.get("relevance") or ""
        paragraphs = rel_text.split("\n")
        p1 = paragraphs[0] if len(paragraphs) > 0 else ""
        p2 = "\n".join(paragraphs[1:]) if len(paragraphs) > 1 else ""

        utp_table_data = prepare_utp_table(data.get("themes") or [])

        word_context = {
            "protocol_number": data.get("protocol_num"),
            "protocol_date": data.get("protocol_date"),
            "director_name": data.get("director_name"),
            "order_text": f", приказ № {data.get('order_num')}" if data.get('order_num') else "",
            "program_name": data.get("title"),
            "direction": data.get("direction"),
            "age_category": age_categories.get(data.get("age_group_id", 4), "10-17 лет"),
            "total_hours": data.get("total_hours"),
            "education_form": data.get("study_form"),
            "developers": data.get("developers"),
            "year": data.get("academic_year"),
            "relevance_paragraph_1": p1,
            "relevance_paragraph_2": p2,
            "goal": data.get("goal"),
            "tasks": data.get("tasks", []),
            "utp_rows": utp_table_data["utp_rows"],
            "total_all": utp_table_data["total_all"],
            "total_theory": utp_table_data["total_theory"],
            "total_practice": utp_table_data["total_practice"],
            "classroom_description": data.get("org_features") or "Соответствует требованиям.",
            "classroom_equipment": data.get("equipment") or [],
            "learning_activities": "Лекции, практические занятия, проектная деятельность.",
            "staff_requirements": "Педагог дополнительного образования.",
            "control_general_rules": data.get("control_general_rules") or "",
            "final_assessment_rules": data.get("final_assessment_rules") or "",
            "passed_description": data.get("passed_description") or "",
            "failed_description": data.get("failed_description") or "",
            "program_content": [{"name": i.get("content_title"), "hours": i.get("total_hours")} for i in data.get("contents", [])],
            "assessment_criteria": [
                {"number": idx + 1, "name": c.get("criteria_name"), "description": f"{c.get('result_desc')} (Балл: {c.get('score')})"}
                for idx, c in enumerate(data.get("criteria", []))
            ]
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Ошибка генерации DOCX: {str(e)}")

    return FileResponse(file_path, filename=f"Program_{program_id}.docx", media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

@app.post("/api/signup")
async def api_signup(user: UserAuth, request: Request):
    if db.get_user_by_username(user.username): raise HTTPException(status_code=400, detail="Уже существует")
    user_id = db.create_user(user.username, get_password_hash(user.password))
    if not user_id: raise HTTPException(status_code=500, detail="Ошибка создания")
    request.session["user_id"], request.session["username"] = user_id, user.username
    return {"status": "success"}

@app.post("/api/login")
async def api_login(user: UserAuth, request: Request):
    db_user = db.get_user_by_username(user.username)
    if not db_user or not verify_password(user.password, db_user["password_hash"]):
        raise HTTPException(status_code=401, detail="Неверные данные")
    request.session["user_id"], request.session["username"] = db_user["id"], db_user["username"]
    return {"status": "success"}

@app.get("/api/programs/delete/{p_id}")
async def delete_item(p_id: int, request: Request):
    user_id = request.session.get("user_id")
    if not user_id: raise HTTPException(status_code=401)
    data = db.get_full_program_data(p_id)
    if not data or data.get("user_id") != user_id: raise HTTPException(status_code=403)
    db.delete_program(p_id)
    return RedirectResponse(url="/", status_code=303)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)