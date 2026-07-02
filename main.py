"""  
STT | Dữ liệu/Endpoint gửi lên                     | Kết quả hiện tại (Mã HTTP + Body)     | Kết quả đúng mong muốn                         | Lỗi phát hiện 
---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
1   | PUT /orders/999/status với status="SHIPPING" | 200 OK, body chứa thông tin lỗi logic | 404 Not Found, thông báo lỗi                   | không dừng khi không tìm thấy đơn hàng
---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
2   | PUT /orders/1/status với status="TRONG_SANG" | 200 OK, body chứa thông tin lỗi       | 422 hoặc 400 Bad Request, báo lỗi trạng thái   | "Magic String", lọt luồng xử lý lỗi, dữ liệu vẫn tiếp tục chạy
"""


from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from enum import Enum

app = FastAPI()

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

class StatusUpdate(BaseModel):
    status: OrderStatus

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return next((o for o in orders_db if o["id"] == order_id), None)

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found!"
        )
        
    order["status"] = data.status.value
        
    return {
        "statusCode": 200, 
        "message": "Cập nhật thành công", 
        "data": order
    }