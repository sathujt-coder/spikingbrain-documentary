import json,csv,pathlib
p=pathlib.Path(__file__).parent
chapters=[('Mở đầu', '''Mạng neuron xanh phát sáng dần trong không gian tối; camera tiến vào một synapse
Xung sáng chạy qua mạng neuron; chuyển hình tương đồng sang đường mạch chip
Máy chủ GPU với luồng token dữ liệu dày đặc; camera lùi để thấy hai luồng xử lý đối lập
Hai luồng hội tụ vào một mô hình chip và não; chừa khoảng trống cho tiêu đề'''),('1. SpikingBrain là gì', '''Cận cảnh neuron sinh học truyền tín hiệu điện; minh họa không phải ảnh hiển vi thực
Mạng neuron sinh học chuyển hình sang mạng neural nhân tạo dạng nhiều lớp
Dòng ký tự biến thành các khối token và vector trừu tượng
Vector đi qua các tầng phép toán ma trận dày đặc
Ba cụm mô hình: neuron phát xung, trạng thái attention, lưới kích hoạt thưa
Các khối trọng số mô hình cũ được chuyển đổi sang kiến trúc mới; dữ liệu huấn luyện tiếp đi vào
Ba cụm hội tụ thành kiến trúc lai, camera di chuyển vào cụm attention'''),('2. Transformer', '''Tài liệu lập trình trừu tượng cuộn trên màn hình; phân chia thành token
Token biến thành vector nhiều chiều, xếp theo thứ tự
Ba phép chiếu từ vector tạo ba luồng Q K V; không sinh chữ
Luồng Q so sánh với K; độ sáng biểu thị mức tương đồng
Ma trận tương đồng chuẩn hóa, các giá trị V được tổng hợp có trọng số
Ma trận 1000 token minh họa bằng lưới thu nhỏ; hậu kỳ chèn 1 triệu vị trí
Lưới mở rộng hai chiều khi context tăng 10 lần; hậu kỳ chèn 100 triệu vị trí
Nửa tam giác tương lai mờ đi để minh họa causal mask
Ma trận chia tile, dữ liệu di chuyển qua bộ nhớ nhanh; minh họa FlashAttention
KV cache tích lũy qua từng token và tăng dung lượng; chuyển sang một neuron'''),('3. Spiking Neural Networks', '''Neuron nhận các xung từ nhiều nhánh, một xung đi vào thân neuron
Điện thế tích lũy trong một kho trạng thái với vạch ngưỡng
Khung minh họa Integrate and Fire với mức ban đầu bằng 0
Xung đầu tiên đi vào và mức tích lũy lên 20; chừa chỗ chèn nhãn hậu kỳ
Xung thứ hai làm mức tăng lên 50, chưa phát xung
Xung thứ ba đưa mức lên 110, vượt ngưỡng 100
Neuron phát đúng một xung; thanh trạng thái trở về mức 10 theo subtractive reset
Vạch ngưỡng thay đổi để minh họa khái niệm ngưỡng thích nghi
Lưới kích hoạt dense chuyển thành lưới thưa với nhiều vị trí tối
So sánh đường tính toán nhân-cộng với đường cộng theo sự kiện
Mảng 100 điểm với phần lớn điểm tắt; tỷ lệ 69,15% sẽ được chèn chính xác hậu kỳ
GPU dense vẫn xử lý cả lưới; phần cứng phù hợp chỉ xử lý vị trí có sự kiện
Chip neuromorphic trừu tượng nhận các xung rời rạc; camera theo xung vào vùng trạng thái'''),('4. Linear Attention', '''Hai dãy token giống nhau xuất hiện để so sánh hai phương pháp
Full attention: lưới tam giác tương tác mở rộng theo số token
Cận cảnh vector key và value tạo một cập nhật trạng thái tích lũy
Trạng thái cũ kết hợp một đóng góp key-value mới
Luồng query đọc trạng thái; đồ họa hậu kỳ thêm công thức tổng quát
Bộ chuẩn hóa z tích lũy song song với trạng thái S
Mỗi token mới tiếp tục cập nhật trạng thái với kích thước minh họa cố định
Hai mô hình song song: lưới attention tăng hai chiều, trạng thái tăng số lần cập nhật tuyến tính
KV cache full attention dài dần, trạng thái linear giữ kích thước minh họa
Một chi tiết màu vàng trong tài liệu được hòa vào trạng thái nén
Query tìm chi tiết nhỏ, trạng thái nén có thể không khôi phục đúng
Một khối truy xuất chọn lọc kết hợp với trạng thái nén, dẫn sang benchmark'''),('5. Benchmark tốc độ và năng lượng', '''Dòng token dài đi vào model; thanh xử lý prefill tiến dần
Token đầu tiên xuất hiện, rồi các token tiếp theo xuất hiện từng cái
Hai timeline prefill và decode cạnh nhau; để trống chèn TTFT
Cụm GPU H100 minh họa; các thanh thời gian benchmark 256K xuất hiện không chữ
Cụm GPU tăng theo context; thanh benchmark 512K hiện ra
Cụm GPU lớn hơn; thanh benchmark 1M hiện ra
Đường benchmark tiếp tục bằng nét đứt tới 4M, nhấn mạnh ngoại suy không phải đo trực tiếp
So sánh thời gian tạo token đầu tiên với thời gian hoàn thành toàn câu trả lời
Lưới xung thưa và phép MAC FP16 cạnh nhau; hậu kỳ chèn 69,15% và 97,7% đúng phạm vi
Camera mở rộng từ một phép toán sang toàn máy chủ, RAM, CPU và làm mát
Cụm GPU MetaX minh họa trung tính, luồng dữ liệu huấn luyện tiếp nối
Kết quả nhanh nhưng sai bị gửi vào vòng repair, đối lập kết quả đúng được chấp nhận
Bốn tiêu chí tốc độ, chất lượng, bộ nhớ, chi phí hiện dưới dạng biểu tượng; chuyển sang hybrid'''),('6. SpikingBrain 2.0', '''Kiến trúc thế hệ đầu biến đổi thành mô hình 5B mới; hậu kỳ chèn năm 2026
Token hình ảnh và văn bản đi vào hai luồng của vision-language model
Chuỗi dữ liệu chia thành các block có ranh giới rõ
Query chiếu sáng một số block liên quan; minh họa MoBA
Các block được chọn tham gia attention, các block khác mờ đi
Trạng thái linear attention mở rộng có chọn lọc; minh họa SSE
Cửa sổ cục bộ cùng trạng thái dài được kết hợp; minh họa SWA
Hai loại tầng attention xen kẽ trong kiến trúc hybrid DSSA
Hai đường mã hóa activation tách nhánh tới GPU và neuromorphic hardware
Biểu tượng benchmark kiến thức, code, context cho kết quả khác nhau; không dựng số liệu giả'''),('7. Triển khai local', '''Checkpoint mô hình được đưa vào máy tính và máy chủ local
Năm tỷ tham số minh họa bằng các khối bộ nhớ; hậu kỳ chèn 10 GB FP16
Cùng số khối nén lại thành 8-bit và 4-bit; hậu kỳ chèn 5 GB và 2,5 GB lý thuyết
Bộ nhớ bổ sung cho runtime, activation, attention state và OS xuất hiện
Server local khởi chạy runtime vLLM với plugin model; không tạo giao diện giả như thật
Các ứng dụng Python JavaScript Flutter gửi request đến API local
Laptop Apple Silicon cạnh GPU server; biểu tượng tương thích chưa xác minh
Benchmark chạy offline với các đồng hồ bộ nhớ, latency, chất lượng và kết quả'''),('8. ORBIT AI Studio', '''Toàn cảnh văn phòng AI giả lập có 12 khu vực, mỗi khu 2 agent
Nhóm nghiên cứu và phân tích nhận tài liệu, lập kế hoạch và chuyển giao
Agent thiết kế, lập trình, QA, Security và DevOps tạo các artifact
Tài liệu, mã nguồn và log tích lũy dần qua nhiều vòng làm việc
Hàng đợi đưa tác vụ vào model router rồi phân luồng đến các model dùng chung
SpikingBrain xử lý tài liệu dài, coding model xử lý nhiệm vụ code
Hai agent review độc lập; kết quả không đạt quay lại repair và retest
Quality Gate chặn kết quả chưa đạt, artifact đạt chuẩn đi ra; minh họa đề xuất không phải hệ thống đã nghiệm thu'''),('Kết luận', '''Não và chip hội tụ thành một kiến trúc tính toán hiệu quả; GPU và Transformer vẫn tồn tại song song
Camera lùi khỏi mạng neuron, hình ảnh ổn định để hậu kỳ thêm kết luận và nguồn khoa học''')]
style='Scientific documentary, polished 3D motion graphics, dark navy background, cyan and violet data paths, warm amber only for threshold or warning, consistent soft volumetric lighting, clean geometry, 16:9, no text, no letters, no numbers, no logos, no narration, no music. Do not fabricate benchmark readings or actual lab footage. Leave lower 18% unobstructed for subtitles. Aim for 10 seconds if supported; never exceed provider limits.'
rows=[]
for chapter,body in chapters:
 for shot in body.splitlines():
  n=len(rows)+1
  prev=rows[-1]['visual'] if rows else 'Opening from black.'
  rows.append({'id':f'SB-{n:03d}','chapter':chapter,'planned_start_seconds':(n-1)*10,'planned_duration_seconds':10,'visual':shot,'prompt':f'{style}\nPrevious scene: {prev}\nCurrent scene: {shot}. Start from the previous accepted clip last frame if reference is supported, preserve art direction and visual motif, transition naturally, finish with a stable frame for the next clip. For chapter boundaries use a deliberate match cut instead of forcing continuity.','status':'NOT_GENERATED','video_path':'','actual_duration_seconds':None})
assert len(rows)==87,len(rows)
(p/'shots.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
with (p/'shots.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(len(rows),p/'shots.json',p/'shots.csv')
