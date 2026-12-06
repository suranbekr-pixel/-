from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
import schemas
import models
from ai_model import predict_sign_image
from security import get_current_user
from typing import Optional

router = APIRouter(prefix="/pdd", tags=["ПДД"])

@router.post("/predict/", response_model=schemas.SignPredictResponse)
async def check_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(get_current_user)
):
    """
    Жол белгисинин сүрөтүн таануу жана анын маалыматын кайтаруу.
    Распознавание дорожного знака по загруженному изображению.
    """
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Жүктөлгөн файл сүрөт форматында болушу керек (jpg, png, webp)"
        )

    try:
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Файл бош")

        result = predict_sign_image(image_bytes, filename=file.filename or "")

        # Log AI Prediction to Database
        try:
            log_entry = models.AIPredictionLog(
                user_id=current_user.id if current_user else None,
                image_url=file.filename,
                predicted_label=result["class_name"],
                confidence=0.98
            )
            db.add(log_entry)
            db.commit()
        except Exception:
            db.rollback()

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI катасы: {str(e)}")
