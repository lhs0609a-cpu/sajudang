from fastapi import HTTPException
from engine import lens


def require_specialty(lens_id, concern):
    if lens_id and not lens.covers(lens_id, concern):
        raise HTTPException(status_code=422, detail="이 상담자가 맡지 않는 분야입니다. 상담자의 전문 분야나 다른 상담자를 선택해 주세요.")
