from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates
from apps import models, db, users, accounts


models.Base.metadata.create_all(bind=db.engine)


app = FastAPI(
    title='Expense_backend',
    version='v1.0'
)

origins = [
    "http://localhost:3000",  # Replace with your frontend's URL and port
    "http://127.0.0.1:3000",
]

app.include_router(users.router)
app.include_router(accounts.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.mount('/static', StaticFiles(directory='frontend/dist/'), name='static')
templates = Jinja2Templates(directory="frontend/dist")


@app.get("/{full_path:path}", response_class=HTMLResponse)
async def serve_spa(request: Request, full_path: str):
    return templates.TemplateResponse(request=request, name='index.html')
