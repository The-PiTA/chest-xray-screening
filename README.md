# Tầm soát bất thường X-ray phổi

> **PiTA Team** · Object detection hỗ trợ xác định vùng cần xem xét trên X-ray ngực

![Pipeline YOLO object detection](docs/images/detection-pipeline.svg)

## Bài toán

Đọc X-ray ngực không chỉ là trả lời “có” hoặc “không”. Một hệ thống hỗ trợ tầm soát cần chỉ ra **vùng nào** và **nhãn nào** khiến mô hình cần chú ý để bác sĩ có điểm bắt đầu khi rà soát ảnh. Dự án dùng YOLO object detection trên dữ liệu công khai VinBigData Chest X-ray Abnormalities Detection để tạo bounding box, nhãn và độ tin cậy cho từng vùng.

Kết quả là đầu vào tham khảo cho quy trình đọc ảnh, không phải chẩn đoán, kết luận bệnh lý hay khuyến nghị điều trị.

## Insight dữ liệu

Báo cáo phân tích nhãn cho thấy tập dữ liệu mất cân bằng đáng kể:

| Nhãn | Số lượng | Tỷ lệ |
| --- | ---: | ---: |
| No finding | 31.818 | 46,85% |
| Aortic enlargement | 7.162 | 10,54% |
| Cardiomegaly | 5.427 | 7,99% |
| Pleural thickening | 4.842 | 7,12% |
| Pneumothorax | 226 | 0,33% |

Vì vậy, không dùng accuracy đơn lẻ để đánh giá mô hình. Cần xem precision, recall, mAP theo lớp và đặc biệt chú ý các nhãn hiếm. Báo cáo HTML đầy đủ không được đưa vào repository vì chứa toàn bộ biểu đồ và dữ liệu phân tích; phần tóm tắt được giữ lại tại [ghi chú dữ liệu](docs/data-note.md).

Một điểm kỹ thuật quan trọng: taxonomy phân tích có 15 nhãn gồm `No finding`, trong khi checkpoint hiện có chỉ xuất 12 nhãn. Ứng dụng đọc nhãn trực tiếp từ checkpoint khi suy luận, tránh gán nhầm nhãn dữ liệu thành khả năng thực tế của model.

## Trải nghiệm demo

Giao diện được thiết kế như một **radiology workbench**: ảnh X-ray ở trung tâm, bounding box đồng bộ với danh sách vùng cần xem xét, thông tin độ tin cậy ở bên phải và tải ảnh ở bên trái.

- Mở ứng dụng là thấy ngay ảnh mẫu công khai và overlay object detection.
- Ảnh tải lên chỉ được gửi khi người dùng nhấn **Phân tích ảnh**; ứng dụng không tạo thư mục lưu ảnh.
- Khi có checkpoint cục bộ, backend chạy YOLO thật trên ảnh tải lên.
- Nếu không có checkpoint, giao diện nêu rõ trạng thái thay vì giả kết quả trên ảnh người dùng.

## Chạy ứng dụng

Yêu cầu: Python 3.9+.

```powershell
cd Prj\chest-xray-screening\backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8050
```

Mở [http://127.0.0.1:8050](http://127.0.0.1:8050).

Hoặc từ thư mục source:

```powershell
.\scripts\run_demo.ps1
```

## Chạy suy luận YOLO trên ảnh tải lên

Checkpoint không được đưa vào Git vì dung lượng lớn. Sau khi có checkpoint được phép sử dụng, đặt tệp tại:

```text
models/local/best.pt
```

Adapter tự đọc danh sách nhãn từ checkpoint. Không sửa danh sách nhãn bằng tay trong frontend hay backend.

## API

`GET /api/studies/sample` trả về ảnh mẫu và các box đã lưu để kiểm tra luồng hiển thị.

`POST /api/studies/analyze`

```json
{
  "image_data_url": "data:image/png;base64,...",
  "confidence": 0.35
}
```

Endpoint chỉ chạy khi có `models/local/best.pt`; response trả `label`, `confidence`, `bbox` và kích thước ảnh. Điểm confidence không phải xác suất bệnh.

## Cấu trúc repository

```text
chest-xray-screening/
├── backend/            # FastAPI và adapter YOLO
├── data/sample/        # Một ảnh X-ray công khai tối thiểu
├── docs/               # Pipeline, ghi chú dữ liệu và checkpoint
├── frontend/           # Radiology workbench không cần Node.js
├── models/local/       # Vị trí checkpoint cục bộ (bị Git ignore)
├── scripts/            # Lệnh chạy Windows
├── LICENSE             # Giấy phép cho mã nguồn
└── README.md
```

## Dữ liệu, bản quyền và sử dụng có trách nhiệm

- Mã nguồn được phát hành theo [MIT License](LICENSE).
- Dataset VinBigData/VinDr-CXR, ảnh và checkpoint tuân theo điều khoản riêng của nguồn dữ liệu; không mặc định được cấp lại theo MIT License.
- Repository không chứa dữ liệu đầy đủ, dữ liệu bệnh nhân, DICOM hàng loạt, nhãn gốc, checkpoint YOLO hoặc log huấn luyện.
- Không dùng công cụ này để thay thế bác sĩ chẩn đoán hình ảnh, tự quyết định điều trị, sàng lọc độc lập hay xử lý tình huống khẩn cấp.

Nguồn dữ liệu: [VinBigData Chest X-ray Abnormalities Detection trên Kaggle](https://www.kaggle.com/c/vinbigdata-chest-xray-abnormalities-detection) và [VinDr-CXR trên PhysioNet](https://physionet.org/content/vindr-cxr/1.0.0/).
