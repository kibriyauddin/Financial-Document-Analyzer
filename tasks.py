"""
Celery tasks for background processing
"""
from celery_app import celery_app
from crewai import Crew, Process
from agents import financial_analyst
from task import analyze_financial_document as analyze_task
from database import SessionLocal, AnalysisResult
from datetime import datetime
import os


@celery_app.task(bind=True, name='tasks.analyze_document')
def analyze_document_task(self, task_id: str, file_path: str, query: str, filename: str):
    """
    Background task to analyze financial document
    
    Args:
        task_id: Unique task identifier
        file_path: Path to the uploaded PDF file
        query: Analysis query from user
        filename: Original filename
    """
    db = SessionLocal()
    
    try:
        # Update status to processing
        analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
        if analysis:
            analysis.status = "processing"
            db.commit()
        
        # Run the crew analysis
        financial_crew = Crew(
            agents=[financial_analyst],
            tasks=[analyze_task],
            process=Process.sequential,
        )
        
        result = financial_crew.kickoff({'query': query, 'file_path': file_path})
        
        # Update database with result
        if analysis:
            analysis.status = "completed"
            analysis.result = str(result)
            analysis.completed_at = datetime.utcnow()
            db.commit()
        
        # Clean up uploaded file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        
        return {
            "status": "completed",
            "task_id": task_id,
            "result": str(result)
        }
        
    except Exception as e:
        # Update database with error
        analysis = db.query(AnalysisResult).filter(AnalysisResult.task_id == task_id).first()
        if analysis:
            analysis.status = "failed"
            analysis.error_message = str(e)
            analysis.completed_at = datetime.utcnow()
            db.commit()
        
        # Clean up uploaded file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        
        raise
    
    finally:
        db.close()
