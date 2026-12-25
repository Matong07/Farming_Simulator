# Kiểm thử Free Placement

## Thiết lập trong Unreal Editor

1. Mở project bằng UE 5.9 sau khi build `DreamFarmEditor`.
2. Mở map Third Person và kéo `FarmableArea` từ Place Actors vào map.
3. Chỉnh Location và Scale của actor để hộp bao phủ bề mặt đất cần canh tác. Điểm trúng trace phải nằm trong hộp ở cả ba trục.
4. Nhấn Play. Nhân vật dùng Blueprint kế thừa `DreamFarmCharacter` sẽ có component `FarmPlacement` tự động.
5. Di chuyển và xoay camera để quan sát vòng tròn debug. Xanh là hợp lệ, đỏ là không hợp lệ. Vòng tròn chỉ dùng để kiểm thử trong bản có debug drawing.

## Trạng thái kiểm thử

| Trường hợp | Kết quả mong đợi | Trạng thái |
| --- | --- | --- |
| Build DreamFarmEditor Win64 Development | Build thành công | Passed |
| Nhìn vào đất trong vùng và trong tầm | Vòng xanh | Not Started |
| Di chuyển điểm ngắm liên tục | Vòng di chuyển tự do | Not Started |
| Nhìn vào đất ngoài vùng | Vòng đỏ | Not Started |
| Đứng quá xa điểm ngắm | Vòng đỏ | Not Started |
| Nhìn vào bề mặt dốc hơn MaxSlopeDegrees | Vòng đỏ | Not Started |
| Đặt vật cản có chặn Visibility tại vị trí thao tác | Vòng đỏ khi vùng kiểm tra bị chắn | Not Started |
| Nhìn lên trời | Vòng biến mất | Not Started |

Build đã chạy thành công trên UE 5.9, Visual Studio 2022 Build Tools và Windows SDK 10.0.26100.0. Chưa xác minh các trường hợp chơi trong Editor.

## Phạm vi hiện tại

Vùng canh tác dùng box có thể xoay và đổi kích thước. Placement kiểm tra mỗi 0,1 giây bằng trace Visibility, khoảng cách, độ dốc và overlap. Các giá trị có thể chỉnh trong defaults của component. Preview hiện là debug drawing. Chưa có hành động cuốc đất, dữ liệu đất hoặc quy tắc khoảng cách giữa cây. Những phần này sẽ được bổ sung cùng hệ thống đất và công cụ.
