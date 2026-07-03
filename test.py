from fastapi import FastAPI, HTTPException, status, Request, Query
from fastapi.responses import JSONResponse 
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled"}
]

class CreateFlight(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)

@app.get('/flights')
def get_flights(request: Request, status_param: Optional[str] = Query(None, alias="status")):
    lst = flights_db.copy()

    if status_param:
        lst = [f for f in lst if f["status"] == status_param]
    
    return {
        "statusCode": status.HTTP_200_OK,
        "message": "Lấy danh sách chuyến bay thành công!",
        "data": lst,
        "error": None,
        "path": str(request.url.path)
    }

@app.post('/flights', status_code=status.HTTP_201_CREATED)
def create_flight(request: Request, flight_data: CreateFlight):
    for f in flights_db:
        if flight_data.flight_number == f['flight_number']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": "Lỗi: Số hiệu chuyến bay này đã tồn tại trên hệ thống điều hành!",
                    "error": "ERR-AIR-01: Flight number conflict in current active schedule database."
                }
            )
    
    next_id = max((f['id'] for f in flights_db), default=0) + 1
    
    new_flight = {
        "id": next_id,
        "flight_number": flight_data.flight_number,
        "destination": flight_data.destination,
        "available_seats": flight_data.available_seats,
        "status": "scheduled"
    }
    
    flights_db.append(new_flight)

    return {
        "statusCode": status.HTTP_201_CREATED,
        "message": "Khởi tạo chuyến bay mới thành công!",
        "data": new_flight,
        "error": None,
        "path": str(request.url.path)
    }

@app.delete('/flights/{flight_id}', status_code=status.HTTP_200_OK)
def delete_flight_by_id(request: Request, flight_id: int):
    target_flight = None
    for f in flights_db:
        if f["id"] == flight_id:
            target_flight = f
            break

    if not target_flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": "Lỗi: Không tìm thấy mã chuyến bay yêu cầu để hủy!",
                "error": "ERR-AIR-02: Target flight ID is missing from system scope."
            }
        )
    
    flights_db.remove(target_flight)
    
    return {
        "statusCode": status.HTTP_200_OK,
        "message": "Hủy chuyến bay thành công!",
        "data": None,
        "error": None,
        "path": str(request.url.path)
    }

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "statusCode": exc.status_code,
                "message": exc.detail.get("message"),
                "data": None,
                "error": exc.detail.get("error"),
                "path": str(request.url.path)
            }
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail,
            "data": None,
            "error": str(exc.detail),
            "path": str(request.url.path)
        }
    )