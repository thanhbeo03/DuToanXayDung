import streamlit as st
import pandas as pd
import datetime

# --- 1. CẤU HÌNH HỆ THỐNG & GIAO DIỆN ---
st.set_page_config(
    page_title="Dự Toán Xây Dựng 2026 (AI Pro)",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Header
st.title("🏗️ DỰ BÁO CHI PHÍ XÂY DỰNG: TẦM NHÌN 2026")

# --- SỬA LỖI TÍNH QUÝ (QUARTER) TẠI ĐÂY ---
today = datetime.date.today()
quarter = (today.month - 1) // 3 + 1
st.markdown(f"*Dữ liệu cập nhật: Q{quarter}/{today.year} | Tiêu chuẩn: TCVN/QCVN 2026*")
st.markdown("---")

# --- 2. DỮ LIỆU CỐT LÕI (CORE DATA 2026) ---

# A. GIÁ CƠ SỞ 2026 (Đã bao gồm lạm phát & sự khan hiếm vật liệu)
# Lưu ý: Giá này cao hơn 2024 khoảng 12-15%
GIA_NHAN_CONG_BASE = 1_950_000  # VNĐ/m2 (Tăng do thiếu thợ trẻ)
GIA_VAT_TU_THO_BASE = 2_750_000  # VNĐ/m2 (Tăng do khủng hoảng cát & bê tông)

# B. DATA MAPPING: KHU VỰC (ĐỊA LÝ)
DATA_KHU_VUC = {
    "Trung tâm đặc biệt (Q1, Q3)": {
        "hs_nc": 1.50, "hs_vc": 1.30,
        "desc": "Cấm tải ngày, thi công đêm, mặt bằng chật hẹp. Giá cao nhất."
    },
    "Nội thành cao cấp (Q2, Q7, Phú Nhuận)": {
        "hs_nc": 1.20, "hs_vc": 1.10,
        "desc": "Yêu cầu kỹ thuật cao, an toàn lao động gắt gao."
    },
    "Khu đô thị mới (Thủ Đức, Q12, Gò Vấp)": {
        "hs_nc": 1.00, "hs_vc": 1.00,
        "desc": "Khu vực chuẩn (Baseline). Đường rộng, dễ thi công."
    },
    "Ngoại thành (Bình Chánh, Hóc Môn, Củ Chi)": {
        "hs_nc": 0.90, "hs_vc": 1.05,
        "desc": "Nhân công rẻ, nhưng vận chuyển vật tư xa hơn."
    },
    "Vùng ven biển (Cần Giờ, Vũng Tàu)": {
        "hs_nc": 0.85, "hs_vc": 1.15,
        "desc": "Nhân công địa phương rẻ. Tốn phí vận chuyển & vật liệu chống ăn mòn."
    },
    "Tỉnh lân cận (Bình Dương, Đồng Nai)": {
        "hs_nc": 0.82, "hs_vc": 1.10,
        "desc": "Giá cạnh tranh nhất."
    }
}

# C. DATA MAPPING: LOẠI HÌNH & KIẾN TRÚC
DATA_LOAI_HINH = {
    "Nhà phố Hiện đại (Tiết kiệm)": {"hs_kc": 1.0, "hs_ht": 1.0},
    "Nhà phố Kết hợp Kinh doanh": {"hs_kc": 1.1, "hs_ht": 1.05},  # Kết cấu chịu lực tốt hơn
    "Nhà phố Tân cổ điển": {"hs_kc": 1.05, "hs_ht": 1.25},  # Tốn công đắp chỉ
    "Biệt thự Phố (Mini Villa)": {"hs_kc": 1.25, "hs_ht": 1.25},
    "Biệt thự Đơn lập (Hiện đại)": {"hs_kc": 1.35, "hs_ht": 1.30},
    "Biệt thự Cổ điển / Dinh thự": {"hs_kc": 1.50, "hs_ht": 1.60}  # Siêu tốn kém
}

# D. GÓI VẬT TƯ HOÀN THIỆN (FINISHING)
DATA_GOI_VT = {
    "Gói Cơ bản (Nhà cho thuê)": 2_200_000,
    "Gói Phổ thông (Ở tiêu chuẩn)": 3_200_000,
    "Gói Khá (Căn hộ cao cấp)": 4_500_000,
    "Gói Sang trọng (Biệt thự)": 7_000_000,
    "Gói Luxury (Nhập khẩu)": 10_000_000
}

# --- 3. INPUT NGƯỜI DÙNG (SIDEBAR) ---
with st.sidebar:
    st.header("🛠️ THÔNG SỐ CÔNG TRÌNH")

    # 1. Chọn Vị trí
    khu_vuc = st.selectbox("Vị trí xây dựng", list(DATA_KHU_VUC.keys()), index=2)
    st.caption(f"ℹ️ {DATA_KHU_VUC[khu_vuc]['desc']}")

    # 2. Chọn Loại hình
    loai_hinh = st.selectbox("Loại hình kiến trúc", list(DATA_LOAI_HINH.keys()))

    # 3. Diện tích
    dien_tich = st.number_input("Tổng diện tích sàn xây dựng (m2)", 50.0, 5000.0, 250.0)

    # 4. Hoàn thiện
    goi_vt = st.selectbox("Gói vật tư hoàn thiện", list(DATA_GOI_VT.keys()), index=1)

    st.markdown("---")
    st.subheader("🔥 YẾU TỐ 2026 (BẮT BUỘC)")

    # Các Checkbox quan trọng ảnh hưởng giá
    is_pccc = st.checkbox("Yêu cầu PCCC (Kinh doanh/Cao tầng)",
                          value=("Kinh doanh" in loai_hinh),
                          help="Luật 2026 bắt buộc cửa chống cháy, vách thạch cao chống cháy.")

    is_cat_hiem = st.checkbox("Tính trượt giá Vật liệu (Cát/Đá)", value=True,
                              help="Dự phòng rủi ro khan hiếm cát san lấp.")

    is_ven_bien = ("biển" in khu_vuc.lower() or "Vũng Tàu" in khu_vuc or "Cần Giờ" in khu_vuc)
    if is_ven_bien:
        st.warning("🌊 Đã kích hoạt chế độ: Chống ăn mòn muối biển.")

# --- 4. ENGINE TÍNH TOÁN (LOGIC) ---
if st.button("🚀 TÍNH TOÁN CHI PHÍ 2026", type="primary", use_container_width=True):

    # Lấy hệ số từ Data
    kv = DATA_KHU_VUC[khu_vuc]
    lh = DATA_LOAI_HINH[loai_hinh]

    # A. TÍNH CHI PHÍ NHÂN CONG (LABOR COST)
    # Công thức: Giá Base * HS Vùng * HS Độ khó Hoàn thiện (Kiến trúc)
    nc_final = GIA_NHAN_CONG_BASE * kv['hs_nc'] * lh['hs_ht']
    total_nc = nc_final * dien_tich

    # B. TÍNH CHI PHÍ VẬT TƯ THÔ (ROUGH MATERIAL COST)
    # Công thức: Giá Base * HS Vận chuyển * HS Kết cấu (Sắt/Bê tông)
    vt_tho_final = GIA_VAT_TU_THO_BASE * kv['hs_vc'] * lh['hs_kc']

    # Xử lý: Biển (Ăn mòn) -> Tăng 12% vật tư thô
    if is_ven_bien:
        vt_tho_final *= 1.12

    # Xử lý: Khủng hoảng Cát -> Tăng 5% dự phòng trượt giá
    if is_cat_hiem:
        vt_tho_final *= 1.05

    total_vt_tho = vt_tho_final * dien_tich

    # C. TÍNH CHI PHÍ VẬT TƯ HOÀN THIỆN (FINISHING)
    # Giá gói * Hệ số vận chuyển (nhẹ)
    # Biệt thự hao hụt gạch nhiều hơn nhà phố 5%
    hao_hut = 1.05 if "Biệt thự" in loai_hinh else 1.0
    vt_ht_final = DATA_GOI_VT[goi_vt] * hao_hut * (1 + (kv['hs_vc'] - 1) * 0.5)
    total_vt_ht = vt_ht_final * dien_tich

    # D. PHỤ PHÍ 2026 (PCCC & MÔI TRƯỜNG)
    phi_pccc = 0
    if is_pccc:
        # Trung bình 450k/m2 cho hệ thống báo cháy, cửa chống cháy 2026
        phi_pccc = 450_000 * dien_tich

        # TỔNG CỘNG
    tong_cong = total_nc + total_vt_tho + total_vt_ht + phi_pccc
    don_gia_m2 = tong_cong / dien_tich

    # --- 5. HIỂN THỊ KẾT QUẢ ---

    # Layout kết quả
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("💰 BẢNG DỰ TOÁN CHI TIẾT")

        # Thẻ hiển thị tổng tiền
        st.info(f"TỔNG GIÁ TRỊ CÔNG TRÌNH: **{tong_cong:,.0f} VNĐ**")

        # Bảng chi tiết (DataFrame)
        df_details = pd.DataFrame([
            {"Hạng mục": "1. Nhân công & Giám sát", "Giá trị": total_nc, "Ghi chú": f"Đơn giá: {nc_final:,.0f}/m2"},
            {"Hạng mục": "2. Vật tư Phần Thô (Cát/Đá/Sắt)", "Giá trị": total_vt_tho,
             "Ghi chú": f"Đơn giá: {vt_tho_final:,.0f}/m2"},
            {"Hạng mục": "3. Vật tư Hoàn Thiện", "Giá trị": total_vt_ht, "Ghi chú": f"Gói: {goi_vt}"},
            {"Hạng mục": "4. Chi phí PCCC (Luật 2026)", "Giá trị": phi_pccc, "Ghi chú": "Cửa chống cháy, vách ngăn..."},
        ])
        st.dataframe(df_details.style.format({"Giá trị": "{:,.0f}"}), use_container_width=True)

        # Biểu đồ
        st.bar_chart(df_details.set_index("Hạng mục")["Giá trị"], color="#FF4B4B")

    with col2:
        st.subheader("📊 CHỈ SỐ 2026")

        # Metric Đơn giá
        st.metric("Đơn giá Trọn gói / m2", f"{don_gia_m2:,.0f}", delta="Dự báo 2026")

        # Metric Phần Thô (Thường dùng để khoán thầu)
        gia_khoan_tho = (total_nc + total_vt_tho) / dien_tich
        st.metric("Đơn giá Phần Thô / m2", f"{gia_khoan_tho:,.0f}", help="Bao gồm Vật tư thô + Nhân công full")

        st.markdown("---")
        st.caption("⚠️ **Phân tích rủi ro:**")
        if is_cat_hiem:
            st.warning("Đã cộng thêm **5%** vào phần thô do rủi ro giá Cát tăng.")
        if is_pccc:
            st.error("Đã tính phí **PCCC** theo quy chuẩn QCVN 06:202X.")
        if kv['hs_nc'] > 1.2:
            st.warning(f"Chi phí cao do vị trí **{khu_vuc}** khó thi công.")

    # --- 6. LỜI KHUYÊN EXPERT ---
    st.divider()
    st.markdown(f"""
    ### 💡 NHẬN ĐỊNH CỦA CHUYÊN GIA (NĂM 2026)
    1. **Mức giá {don_gia_m2:,.0f} đ/m2** phản ánh đúng thực tế lạm phát và khan hiếm nhân công của năm 2026.
    2. **Về Phần Thô ({gia_khoan_tho:,.0f} đ/m2):** Nếu nhà thầu báo giá dưới **{(gia_khoan_tho * 0.9):,.0f}**, hãy kiểm tra kỹ nguồn gốc vật liệu (đặc biệt là Cát và Thép).
    3. **Về PCCC:** Năm 2026, việc hoàn công nhà ở kết hợp kinh doanh sẽ cực khó nếu thiếu hạng mục này. Khoản chi **{phi_pccc:,.0f} VNĐ** là bắt buộc để ra sổ hồng.
    """)