from fastapi import APIRouter

router = APIRouter()

@router.get("/jobs/{id}")
def get_job_status(id):
  pass

@router.post("/jobs")
def post_new_job():
  pass