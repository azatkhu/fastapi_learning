from app.data.db import students
from app.data.model import Student

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.students import Students
from app.models.users import Users


def get_student_by_id(
    db: Session, 
    id: int
) -> None|Student:
    
    return db.scalar(select(Students).where(Students.id == id))
    #return db.query(Students).filter(Students.id == id).first()
    # for student in students:
    #     if student.id == id:
            
    #         return student
        
    # return None

def get_student_stats(db: Session):
    
    stats = []
    
    for subject, column in (
        ("Informatics", Students.inf_score),
        ("Math Analasis", Students.math_score),
        ("History", Students.history_score),
    ):
        row = db.execute(
            select(func.avg(column), func.max(column), func.min(column))
        ).one()

        stats.append({"subject": subject, "avg": row[0], "max": row[1], "min": row[2]})

    return stats 

def get_students():
    
    return students

def update_student_by_id(
    db: Session, 
    student_id: int, 
    student_data: dict
):
    
    student = get_student_by_id(db, student_id)
    
    #for key, value in student_data.items():
    #    setattr(Students, key, value)
    student.inf_score = student_data["inf_score"]
    student.math_score = student_data["math_score"]
    student.history_score = student_data["history_score"]    
    db.commit()
