# DreamFarm — Environment Detail và Door Interaction

## B0 — Audit

Map đang dùng là `/Game/DreamFarm/Maps/Farm_Blockout_A1`. Đã kiểm tra map bằng Unreal, ghi 273 actor trong `Saved/Logs/guide_audit.log`. Bản sao trước lượt bổ sung này nằm tại `Saved/Farm_Blockout_A1_pre_guide_pass.umap`. Audit này ghi trạng thái hiện tại sau các đợt nâng cấp trước.

Giữ nhà, hiên, cửa FarmDoor, khung kính, nền, đường đi, FarmableArea, nhân vật, camera và input hiện có. Các nhóm `REF_*` chứa nhà và cảnh quan đã nâng cấp. Không tạo map thay thế.

## B1–B5

- B1: Nhà hiện có mái ngói, hiên, cửa sổ và bậc thềm. Bổ sung xe vườn, chậu và bao đất.
- B2: Thêm ba mesh mảng đất không đều và các cụm sỏi. Mesh trang trí không nhận collision.
- B3: Giữ cỏ thấp/cao, đá và cây theo cụm hiện có. Bổ sung bằng HISM trong `FarmSceneryInstances`, tổng 282 instance trong 12 nhóm mới.
- B4: Giữ `FarmDoor`, trạng thái và tương tác hiện có. Cửa trước được kiểm tra mở/đóng trong PIE.
- B5: Kiểm tra trace, FPS và đóng gói Windows Development.

## File và asset

Mesh mới trong `/Game/DreamFarm/Environment/Meshes/Garden` gồm CartFrame, CartTray, CartWheel, ClayPot, SoilSack và SoilPatch0–2, với tiền tố `SM_Garden_`. Dùng lại vật liệu tại `Materials/Detail`, `Materials/A1` và `Materials/Reference` dưới `/Game/DreamFarm/Environment`.

Script tạo và áp dụng nằm trong `Tools/Unreal/generate_garden_details.py`, `import_garden_assets.py` và `apply_garden_guide.py`. Script kiểm thử nằm trong `measure_guide_pass.py` và `playtest_environment.py` cùng thư mục.

## Kết quả

- PIE: cửa mở/đóng, chống spam, va chạm bậc và vật thể, Free Placement, cuốc và tưới đều qua. Xem `Saved/Logs/guide_playtest.log`.
- Trace chạm nền tại 5 vị trí, gồm các vùng gần mảng đất/sỏi. Xem `Saved/Logs/guide_metrics.log`. Free Placement thực tế được kiểm tra tại vùng canh tác, chưa kiểm tra thao tác đặt ở mọi loại bề mặt.
- Đo trong Editor chạy offscreen, D3D12, RTX 4050 Laptop GPU, CPU 8 core. Khi ẩn nhóm mới đạt 60,0 FPS, khi hiện đạt 60,0 FPS, mỗi lượt khoảng 5 giây. Giới hạn 60 FPS khiến phép đo chưa thể xác định mức chênh lệch hiệu năng thực. Chưa có phép đo toàn bộ map trước mọi đợt nâng cấp.
- BuildCookRun thành công. Bản Windows tại `Saved/Builds/EnvironmentGuide/Windows/DreamFarm.exe`. Smoke test với NullRHI đã tải map và thoát thành công. Khi mở bản đồ họa, công cụ không nhận được cửa sổ có thể điều khiển nên chưa kiểm thử thao tác cửa bằng tay trong bản đóng gói.

## Hình ảnh

Ảnh gameplay sau lượt này nằm trong `Saved/QA/EnvironmentGuide`. Ảnh trước các đợt nâng cấp hiện có trong `Saved/QA/Before_Polish_Closed.png`. Ảnh trước và sau sử dụng góc nhìn khác nhau.

## Phần còn lại

Chuyển tiếp nền dùng mesh mảng riêng, chưa có material blend liên tục trên toàn địa hình. Kiểm thử prompt, đi qua cửa bằng thao tác người chơi trong bản đóng gói và đo FPS không giới hạn vẫn cần xác nhận. Cảnh và đạo cụ sử dụng mesh stylized tự tạo.
