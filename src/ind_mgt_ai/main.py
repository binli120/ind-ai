import pyfiglet
from dotenv import load_dotenv
from fastapi import FastAPI
from loguru import logger
from openinference.instrumentation.langchain import LangChainInstrumentor
from phoenix.otel import register
from starlette.middleware.cors import CORSMiddleware

from ind_mgt_ai.config import Config

# Add this import or define the function as needed
from ind_mgt_ai.routes.search import router as search_router
from ind_mgt_ai.routes.upload import router as upload_router
from ind_mgt_ai.utils.vdb import initialize_all_vector_dbs

# try:
#     from loguru import logger
#     import commands.podcast_commands
#
#     logger.info("IND Management AI Platform started")
# except Exception as e:
#     from loguru import logger
#
#     logger.error(f"Failed to start IND Management AI Platform: {e}")
load_dotenv(verbose=True)
config = Config()

initialize_all_vector_dbs(config=config)
logger.info("IND Management AI Platform started")
# add langchain phoenix tracer
tracer_provider = register(
    project_name="ind_rag",
)
LangChainInstrumentor().instrument(tracer_provider=tracer_provider)

# show message
f = pyfiglet.figlet_format("IND Management AI Platform", font="slant")
logger.info(f"Welcome to {f}")
app = FastAPI(
    title="IND Management AI Platform",
    description="API for IND Management AI Platform",
    version="0.1.0",
)

# Add Cors middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api/upload", tags=["Upload"])
app.include_router(search_router, prefix="/api/search", tags=["Search"])


@app.get("/")
async def root():
    return {"message": "IND Management AI Platform is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
