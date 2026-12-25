# DreamFarm — Environment Detail Pass

Map được nâng cấp trực tiếp là `/Game/DreamFarm/Maps/Farm_Blockout_A1`. Bản sao trước khi nâng cấp nằm tại `Saved/Farm_Blockout_A1_pre_detail.umap`.

## Kết quả

- B0 đã kiểm kê map và input bằng Unreal.
- B1 thêm khung cửa, bậu cửa, mái ngói, viền mái, thanh gỗ, bậc thềm, thùng và ghế. Tường nhà có lối mở thật.
- B2 thêm vật liệu nền, cát, đá và sỏi dạng instance.
- B3 thêm hai mesh cỏ và cụm cây cỏ. Chi tiết trang trí bỏ qua kênh Visibility.
- B4 thêm `FarmDoor`, trạng thái và xoay quanh bản lề, prompt UMG, phím E trong context input hiện có.
- B5 điều chỉnh vật liệu, nền xa, kiểm thử và đóng gói Windows Development.

Mesh tự tạo nằm trong `Content/DreamFarm/Environment/Meshes/Details`. Material mới nằm trong `Content/DreamFarm/Environment/Materials/Detail`. Mã cửa và HISM nằm trong `Source/DreamFarm/Farming`; prompt nằm trong `Source/DreamFarm/UI`. Các script tạo và kiểm tra nằm trong `Tools/Unreal`.

## Kiểm thử

| Kiểm tra | Kết quả |
| --- | --- |
| Build C++ UE 5.9 | Passed |
| Tải map và trace tại 5 điểm | Passed |
| PIE mở, đóng, chặn spam và collision cửa | Passed |
| PIE cuốc và tưới tại vùng trồng | Passed |
| Cook và đóng gói Windows Development | Passed |
| Bản đóng gói mở map mặc định và thoát | Passed, exit code 0 |
| Phím E và prompt qua thao tác bàn phím thực | Not Started |
| Đo hiệu năng có kiểm soát trước/sau | Not Started |

Log bản đóng gói ghi lỗi tạo pipeline D3D12 lúc thoát sau khi map đã chạy. Cần theo dõi khi thử trên máy đích. Kết quả offscreen không đại diện FPS chơi thực tế.

Ảnh camera PIE trước khi chỉnh vật liệu nằm trong `Saved/QA/Before_Polish_Closed.png` và `Before_Polish_Open.png`. Ảnh sau nâng cấp nằm trong `After_Detail_Closed.png` và `After_Detail_Open.png` cùng thư mục.

## Chơi thử

Mở `Farm_Blockout_A1`, nhấn Play, đến gần cửa, nhìn vào lối cửa và nhấn E. Phím 1 và 2 vẫn chọn cuốc và bình tưới. Bản đóng gói nằm trong `Saved/Builds/B5/Windows`.

Các chi tiết vẫn dùng phong cách hình khối cách điệu. Chưa có bộ mesh nội thất, xe cút kít hoặc bộ texture nghệ thuật chuyên dụng. Không sử dụng asset tải ngoài.
