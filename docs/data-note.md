# Ghi chú dữ liệu và checkpoint

Phân tích nhãn trong `data_statistic.html` được tóm tắt ở README. Dữ liệu gốc, file nhãn đầy đủ, ảnh DICOM/PNG hàng loạt, log huấn luyện và các checkpoint lớn không nằm trong repository này.

Ảnh trong `data/sample/` là một ví dụ công khai tối thiểu để kiểm tra luồng hiển thị. Trước khi dùng VinBigData/VinDr-CXR ở môi trường khác, cần đọc và tuân thủ điều khoản truy cập của nguồn dữ liệu.

Checkpoint kiểm thử từng có 12 nhãn đầu ra: `Pneumothorax`, `Atelectasis`, `Calcification`, `Pulmonary fibrosis`, `Consolidation`, `ILD`, `Infiltration`, `Lung Opacity`, `Nodule/Mass`, `Other lesion`, `Pleural effusion`, `Pleural thickening`. Các nhãn này không đồng nhất với toàn bộ taxonomy của bộ dữ liệu, vì vậy ứng dụng luôn đọc tên nhãn trực tiếp từ checkpoint khi suy luận.
