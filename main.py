from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends
from sqlalchemy.orm import Session
import os
import uuid

from database import init_db, get_db, AnalysisResult
from tasks import analyze_document_task

app = FastAPI(title="Financial Document Analyzer")

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    db: Session = Depends(get_db)
):
    """
    Submit a financial document for analysis (async processing)
    Returns a task_id to check status later
    """
    
    # Generate unique task ID
    task_id = str(uuid.uuid4())
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Save uploaded file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Validate query
        if query == "" or query is None:
            query = "Analyze this financial document for investment insights"
        
        # Create database record
        analysis = AnalysisResult(
            task_id=task_id,
            filename=file.filename,
            query=query.strip(),
            status="pending"
        )
        db.add(analysis)
        db.commit()
        
        # Submit task to Celery
        analyze_document_task.apply_async(
            args=[task_id, file_path, query.strip(), file.filename],
            task_id=task_id
        )
        
        return {
            "status": "submitted",
            "task_id": task_id,
            "message": "Analysis task submitted. Use /status/{task_id} to check progress."
        }
        
    except Exception as e:
        # Clean up file if task submission fails
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Error submitting analysis task: {str(e)}")

@app.get("/status/{task_id}")
async def get_task_status(task_id: str, db: Session = Depends(get_db)):
    """
    Check the status of an analysis task
    """
    analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Task not found")
    
    response = {
        "task_id": analysis.task_id,
        "filename": analysis.filename,
        "query": analysis.query,
        "status": analysis.status,
        "created_at": analysis.created_at.isoformat(),
    }
    
    if analysis.status == "completed":
        response["result"] = analysis.result
        response["completed_at"] = analysis.completed_at.isoformat() if analysis.completed_at else None
    elif analysis.status == "failed":
        response["error"] = analysis.error_message
        response["completed_at"] = analysis.completed_at.isoformat() if analysis.completed_at else None
    
    return response

@app.get("/results")
async def list_results(
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    List all analysis results (paginated)
    """
    total = db.query(AnalysisResult).count()
    results = db.query(AnalysisResult).order_by(
        AnalysisResult.created_at.desc()
    ).offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "results": [
            {
                "task_id": r.task_id,
                "filename": r.filename,
                "query": r.query,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
                "completed_at": r.completed_at.isoformat() if r.completed_at else None
            }
            for r in results
        ]
    }

@app.delete("/results/{task_id}")
async def delete_result(task_id: str, db: Session = Depends(get_db)):
    """
    Delete an analysis result
    """
    analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(analysis)
    db.commit()
    
    return {"message": "Result deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
