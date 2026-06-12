from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import JSONResponse
from fastapi.responses import HTMLResponse

from app.api.encoding_api import router as encoding_router
from app.api.hash_api import router as hash_router
from app.api.publickey_api import router as publickey_router
from app.api.symmetric_api import router as symmetric_router
from app.config import APP_NAME, APP_VERSION
from app.constants import CODE_BAD_REQUEST, CODE_INTERNAL_ERROR
from app.utils.errors import CryptoServiceError
from app.utils.response import error_response

app = FastAPI(title=APP_NAME, version=APP_VERSION, docs_url=None)


@app.get("/")
def root():
    return {
        "code": 200,
        "message": "success",
        "algorithm": "platform",
        "data": {
            "name": APP_NAME,
            "version": APP_VERSION,
            "docs": "/docs",
        },
    }


@app.get("/docs", include_in_schema=False)
def custom_swagger_ui_html() -> HTMLResponse:
    html = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{APP_NAME} - Swagger UI",
        swagger_ui_parameters={
            "defaultModelsExpandDepth": -1,
            "displayRequestDuration": True,
        },
    )
    dark_style = """
    <style>
      :root {
        --bg: #0b1220;
        --panel: #111827;
        --panel-2: #1f2937;
        --border: #334155;
        --text: #f3eadb;
        --muted: #c2b59b;
        --accent: #60a5fa;
        --accent-2: #22c55e;
        --danger: #f87171;
      }
      html, body, .swagger-ui {
        background: var(--bg) !important;
        color: var(--text) !important;
      }
      .swagger-ui .topbar {
        background: #08101d !important;
        border-bottom: 1px solid var(--border);
      }
      .swagger-ui .info .version,
      .swagger-ui .info .version-stamp,
      .swagger-ui .info .main > small {
        display: none !important;
      }
      .swagger-ui .topbar a,
      .swagger-ui .info .title,
      .swagger-ui .info p,
      .swagger-ui .info li,
      .swagger-ui .opblock-tag,
      .swagger-ui .opblock-summary-path,
      .swagger-ui .opblock-summary-description,
      .swagger-ui .parameter__name,
      .swagger-ui .parameter__type,
      .swagger-ui .response-col_status,
      .swagger-ui .response-col_description,
      .swagger-ui label,
      .swagger-ui h1,
      .swagger-ui h2,
      .swagger-ui h3,
      .swagger-ui h4,
      .swagger-ui h5,
      .swagger-ui td,
      .swagger-ui th {
        color: var(--text) !important;
      }
      .swagger-ui .info a,
      .swagger-ui a.nostyle,
      .swagger-ui .tab li button.tablinks {
        color: var(--accent) !important;
      }
      .swagger-ui .scheme-container,
      .swagger-ui .opblock,
      .swagger-ui .responses-inner,
      .swagger-ui .model-box,
      .swagger-ui section.models,
      .swagger-ui .opblock .opblock-section-header,
      .swagger-ui .dialog-ux .modal-ux,
      .swagger-ui .model-container,
      .swagger-ui table tbody tr td,
      .swagger-ui table thead tr th {
        background: var(--panel) !important;
        border-color: var(--border) !important;
        box-shadow: none !important;
      }
      .swagger-ui .opblock-tag {
        border-bottom: 1px solid var(--border) !important;
      }
      .swagger-ui .opblock.opblock-post,
      .swagger-ui .opblock.opblock-get {
        background: rgba(17, 24, 39, 0.92) !important;
      }
      .swagger-ui .opblock .opblock-summary {
        border-color: var(--border) !important;
      }
      .swagger-ui input[type=text],
      .swagger-ui textarea,
      .swagger-ui select {
        background: var(--panel-2) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
      }
      .swagger-ui .btn {
        background: var(--panel-2) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
      }
      .swagger-ui .btn.execute {
        background: var(--accent) !important;
        color: #08101d !important;
        border-color: var(--accent) !important;
      }
      .swagger-ui .btn.authorize {
        background: var(--accent-2) !important;
        color: #08101d !important;
        border-color: var(--accent-2) !important;
      }
      .swagger-ui .responses-table .response-col_status {
        color: var(--accent) !important;
      }
      .swagger-ui .highlight-code,
      .swagger-ui .microlight,
      .swagger-ui pre,
      .swagger-ui code {
        background: #020617 !important;
        color: #f4ead7 !important;
      }
      .swagger-ui .model-toggle:after,
      .swagger-ui .expand-methods,
      .swagger-ui .expand-operation {
        background: transparent !important;
      }
      .swagger-ui .opblock-description-wrapper p,
      .swagger-ui .renderedMarkdown p,
      .swagger-ui .renderedMarkdown code {
        color: var(--muted) !important;
      }
    </style>
    """
    content = html.body.replace(b"</head>", dark_style.encode("utf-8") + b"</head>")
    return HTMLResponse(content=content, media_type="text/html")


@app.exception_handler(CryptoServiceError)
async def crypto_error_handler(request: Request, exc: CryptoServiceError):
    return JSONResponse(status_code=200, content=error_response(exc.code, exc.message))


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=200,
        content=error_response(CODE_BAD_REQUEST, "parameter validation failed"),
    )


@app.exception_handler(Exception)
async def general_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=200,
        content=error_response(CODE_INTERNAL_ERROR, "internal execution error"),
    )


app.include_router(encoding_router)
app.include_router(hash_router)
app.include_router(symmetric_router)
app.include_router(publickey_router)
