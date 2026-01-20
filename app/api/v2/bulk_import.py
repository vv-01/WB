from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import csv
import io

from app.core.database import SessionLocal
from app.crud import superpower as crud_superpower
from app.crud import latent_trait as crud_latent_trait
from app.schemas.superpower import SuperpowerCreate
from app.schemas.latent_trait import LatentTraitInferenceCreate
from app.models.theme import Theme
from app.models.subject_area import SubjectArea
from app.models.question import Question

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/combined")
async def import_combined(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Bulk import combined data (Superpowers, Questions, and Latent Trait Inferences) from a single CSV file.
    
    CSV Format:
    [SUPERPOWERS]
    SuperpowerID,SubType,Type,InFlow,OutOfFlow,Likes,Dislikes,Challenges,BroughtAliveBy
    1,The Listener,INTERPERSONAL,...
    
    [QUESTIONS]
    QuestionID,Question,Type,The Listener,The Connector,...
    Q1,When someone shares...,INTERPERSONAL,0.4,0.15,...
    """
    if not file.filename.endswith(('.csv', '.xlsx')):
        raise HTTPException(status_code=400, detail="File must be CSV or Excel format")
    
    try:
        contents = await file.read()
        
        # Handle both CSV and Excel files
        if file.filename.endswith('.csv'):
            stream = io.StringIO(contents.decode('utf-8'))
            lines = stream.readlines()
        else:
            raise HTTPException(status_code=400, detail="Please use CSV format for now")
        
        # Collect section buffers preserving CSV formatting and quotes
        sp_buffer = []
        q_buffer = []
        current_section = None

        for raw_line in lines:
            line = raw_line.rstrip('\n')
            if not line or line.lstrip().startswith('#'):
                continue
            if line.strip() == '[SUPERPOWERS]':
                current_section = 'superpowers'
                continue
            if line.strip() == '[QUESTIONS]':
                current_section = 'questions'
                continue
            if current_section == 'superpowers':
                sp_buffer.append(line)
            elif current_section == 'questions':
                q_buffer.append(line)
        
        # Parse superpowers section with DictReader (handles quotes)
        imported_sp = 0
        skipped_sp = 0
        errors = []

        crud_latent_trait.delete_all_traits(db)
        crud_superpower.delete_all_superpowers(db)

        superpower_map = {}

        if sp_buffer:
            sp_stream = io.StringIO('\n'.join(sp_buffer))
            sp_reader = csv.DictReader(sp_stream)
            for row_num, row in enumerate(sp_reader, start=2):
                try:
                    required = ['SuperpowerID', 'SubType', 'Type', 'InFlow', 'OutOfFlow', 'Likes', 'Dislikes', 'Challenges', 'BroughtAliveBy']
                    if not all(k in row for k in required):
                        errors.append(f"Superpowers Row {row_num}: Missing required fields")
                        skipped_sp += 1
                        continue
                    sub_type = (row.get('SubType') or '').strip()
                    if not sub_type:
                        errors.append(f"Superpowers Row {row_num}: Empty SubType")
                        skipped_sp += 1
                        continue
                    existing = crud_superpower.get_superpower_by_subtype(db, sub_type)
                    if existing:
                        errors.append(f"Superpowers Row {row_num}: '{sub_type}' already exists")
                        skipped_sp += 1
                        continue
                    superpower = SuperpowerCreate(
                        sub_type=sub_type,
                        type=(row.get('Type') or '').strip(),
                        in_flow=(row.get('InFlow') or '').strip(),
                        out_of_flow=(row.get('OutOfFlow') or '').strip(),
                        likes=(row.get('Likes') or '').strip(),
                        dislikes=(row.get('Dislikes') or '').strip(),
                        challenges=(row.get('Challenges') or '').strip(),
                        brought_alive_by=(row.get('BroughtAliveBy') or '').strip()
                    )
                    created_sp = crud_superpower.create_superpower(db, superpower)
                    superpower_map[sub_type] = created_sp.id
                    imported_sp += 1
                except Exception as e:
                    db.rollback()
                    errors.append(f"Superpowers Row {row_num}: {str(e)}")
                    skipped_sp += 1

        # Ensure default theme and subject area exist for questions
        def get_or_create_global_subject(db: Session):
            theme = db.query(Theme).filter(Theme.theme_name == 'Global').first()
            if not theme:
                theme = Theme(theme_name='Global', description='Default theme for bulk import')
                db.add(theme)
                db.commit()
                db.refresh(theme)
            subject = db.query(SubjectArea).filter(SubjectArea.theme_id == theme.theme_id, SubjectArea.name == 'Global').first()
            if not subject:
                subject = SubjectArea(theme_id=theme.theme_id, name='Global', description='Default subject area for bulk import')
                db.add(subject)
                db.commit()
                db.refresh(subject)
            return subject

        global_subject = get_or_create_global_subject(db)
        
        # Parse questions section using DictReader
        imported_q = 0
        skipped_q = 0
        imported_traits = 0

        if q_buffer:
            q_stream = io.StringIO('\n'.join(q_buffer))
            q_reader = csv.DictReader(q_stream)

            # Determine superpower columns from reader.fieldnames
            fieldnames = q_reader.fieldnames or []
            sp_columns = [fn for fn in fieldnames if fn not in ('QuestionID', 'Question', 'Type')]

            for row_num, row in enumerate(q_reader, start=2):
                qid_str = (row.get('QuestionID') or '').strip()
                q_text = (row.get('Question') or '').strip()
                if not qid_str or not q_text:
                    errors.append(f"Questions Row {row_num}: Missing QuestionID or Question text")
                    skipped_q += 1
                    continue
                
                # Extract numeric id
                try:
                    question_id = int(qid_str.replace('Q', '').replace('q', ''))
                except ValueError:
                    errors.append(f"Questions Row {row_num}: Invalid question ID '{qid_str}'")
                    skipped_q += 1
                    continue

                # Create question record
                try:
                    q = Question(
                        question_id=question_id,
                        subject_id=global_subject.subject_id,
                        text=q_text,
                        weight=1.0,
                        scale_min=1,
                        scale_max=5,
                        is_active=True,
                    )
                    db.add(q)
                    db.commit()
                    db.refresh(q)
                    imported_q += 1
                except Exception as e:
                    db.rollback()
                    errors.append(f"Questions Row {row_num}: Failed to create question - {str(e)}")
                    skipped_q += 1
                    continue

                # Create latent trait inferences for each superpower weight
                for sp_name in sp_columns:
                    weight_str = (row.get(sp_name) or '').strip()
                    if not weight_str or weight_str == '0':
                        continue
                    try:
                        weight = float(weight_str)
                    except ValueError:
                        errors.append(f"Questions Row {row_num}, Column '{sp_name}': Invalid weight '{weight_str}'")
                        continue
                    sp_id = superpower_map.get(sp_name)
                    if not sp_id:
                        errors.append(f"Questions Row {row_num}: Superpower '{sp_name}' not found")
                        continue
                    try:
                        trait = LatentTraitInferenceCreate(
                            question_id=question_id,
                            superpower_id=sp_id,
                            weight=weight,
                        )
                        crud_latent_trait.create_latent_trait(db, trait)
                        imported_traits += 1
                    except Exception as e:
                        db.rollback()
                        errors.append(f"Questions Row {row_num}: Failed to create trait for '{sp_name}' - {str(e)}")
        
        return {
            "message": "Combined data imported successfully",
            "superpowers": {"imported": imported_sp, "skipped": skipped_sp},
            "questions": {"imported": imported_q, "skipped": skipped_q},
            "latent_traits": {"imported": imported_traits},
            "total_errors": len(errors),
            "errors": errors[:20],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")
