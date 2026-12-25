# Kiểm thử cuốc và tưới đất

## Cách chơi thử

1. Build `DreamFarmEditor` và mở project trong UE 5.9.
2. Đặt `FarmableArea` trong map Third Person, điều chỉnh hộp bao phủ mặt đất.
3. Nhấn Play. Nhìn vào đất trong vùng và trong tầm thao tác.
4. Nhấn **1** chọn cuốc, nhấn chuột trái để tạo đất.
5. Nhấn **2** chọn bình tưới, nhìn vào vị trí đất vừa cuốc và nhấn chuột trái.

Input được tạo bằng Enhanced Input trong C++ khi nhân vật nhận input. Đất dùng cylinder từ Engine làm hình tạm. Chưa có hạt giống hoặc cây.

## Trạng thái

| Kiểm thử | Kết quả mong đợi | Trạng thái |
| --- | --- | --- |
| Build Win64 Development | Thành công | Passed |
| Cuốc trong vùng hợp lệ | Xuất hiện một mảnh đất | Not Started |
| Cuốc ngoài vùng hoặc quá xa | Không tạo đất | Not Started |
| Cuốc lại cùng vị trí | Không tạo thêm đất | Not Started |
| Tưới đất đã cuốc | Trạng thái Watered chuyển sang true | Not Started |
| Tưới lại hoặc tưới đất chưa cuốc | Không thay đổi trạng thái | Not Started |

Màu đất phụ thuộc material của cylinder. Có thể xem `bWatered` trên actor `FarmSoil` trong World Outliner khi đang Play để xác nhận trạng thái.
