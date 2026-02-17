import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import database as db

# Cấu hình trang
st.set_page_config(
    page_title="Quản Lý Kho Hàng Hóa",
    page_icon="📦",
    layout="wide"
)

# Khởi tạo database
db.init_database()

# Tiêu đề ứng dụng
st.title("📦 Hệ Thống Quản Lý Kho Hàng Hóa")
st.markdown("---")

# Sidebar navigation
st.sidebar.title("📋 Menu")
page = st.sidebar.selectbox(
    "Chọn chức năng",
    ["🏠 Trang chủ", "➕ Thêm sản phẩm", "📥 Nhập kho", "📤 Xuất kho", 
     "📊 Tồn kho", "📈 Lịch sử nhập", "📉 Lịch sử xuất", "📑 Báo cáo"]
)

# Trang chủ
if page == "🏠 Trang chủ":
    st.header("Chào mừng đến với hệ thống quản lý kho!")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Thống kê nhanh
    products = db.get_all_products()
    stock_data = db.get_all_stock()
    imports = db.get_import_history()
    exports = db.get_export_history()
    
    with col1:
        st.metric("Tổng sản phẩm", len(products))
    
    with col2:
        total_stock = stock_data['Tồn kho'].sum() if not stock_data.empty else 0
        st.metric("Tổng tồn kho", f"{total_stock:,.0f}")
    
    with col3:
        total_import = imports['quantity'].sum() if not imports.empty else 0
        st.metric("Tổng nhập", f"{total_import:,.0f}")
    
    with col4:
        total_export = exports['quantity'].sum() if not exports.empty else 0
        st.metric("Tổng xuất", f"{total_export:,.0f}")
    
    st.markdown("---")
    
    # Biểu đồ tồn kho
    if not stock_data.empty:
        st.subheader("📊 Biểu đồ tồn kho theo sản phẩm")
        fig = px.bar(
            stock_data.head(10),
            x='Tên SP',
            y='Tồn kho',
            title="Top 10 sản phẩm có tồn kho cao nhất"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Danh sách sản phẩm tồn kho thấp
    if not stock_data.empty:
        st.subheader("⚠️ Sản phẩm tồn kho thấp (< 10)")
        low_stock = stock_data[stock_data['Tồn kho'] < 10]
        if not low_stock.empty:
            st.dataframe(low_stock, use_container_width=True)
        else:
            st.info("Không có sản phẩm nào tồn kho thấp!")

# Thêm sản phẩm
elif page == "➕ Thêm sản phẩm":
    st.header("➕ Thêm sản phẩm mới")
    
    with st.form("add_product_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            code = st.text_input("Mã sản phẩm *", placeholder="VD: SP001")
            name = st.text_input("Tên sản phẩm *", placeholder="VD: Gạo ST25")
        
        with col2:
            unit = st.selectbox("Đơn vị tính *", ["Kg", "Tấn", "Thùng", "Hộp", "Chai", "Lon", "Cái", "Mét", "Khác"])
            if unit == "Khác":
                unit = st.text_input("Nhập đơn vị khác")
        
        submitted = st.form_submit_button("➕ Thêm sản phẩm", type="primary")
        
        if submitted:
            if code and name and unit:
                success, message = db.add_product(code, name, unit)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            else:
                st.warning("Vui lòng điền đầy đủ thông tin!")
    
    st.markdown("---")
    st.subheader("📋 Danh sách sản phẩm")
    products = db.get_all_products()
    if not products.empty:
        # Thêm cột xóa
        display_products = products.copy()
        display_products['Xóa'] = False
        
        edited_df = st.data_editor(
            display_products[['code', 'name', 'unit']],
            column_config={
                "code": "Mã SP",
                "name": "Tên SP",
                "unit": "Đơn vị"
            },
            hide_index=True,
            use_container_width=True
        )
        
        # Nút xóa sản phẩm
        if st.button("🗑️ Xóa sản phẩm đã chọn"):
            selected_indices = st.session_state.get('data_editor', {}).get('edited_rows', {})
            if selected_indices:
                st.warning("Chức năng xóa đang được phát triển. Vui lòng sử dụng form bên dưới.")
    else:
        st.info("Chưa có sản phẩm nào!")

# Nhập kho
elif page == "📥 Nhập kho":
    st.header("📥 Phiếu nhập kho")
    
    products = db.get_all_products()
    if products.empty:
        st.warning("Chưa có sản phẩm nào! Vui lòng thêm sản phẩm trước.")
    else:
        with st.form("import_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                product_options = {f"{row['code']} - {row['name']}": row['id'] 
                                 for _, row in products.iterrows()}
                selected_product = st.selectbox("Chọn sản phẩm *", list(product_options.keys()))
                product_id = product_options[selected_product]
                
                quantity = st.number_input("Số lượng *", min_value=0.01, step=0.01, format="%.2f")
                price = st.number_input("Đơn giá *", min_value=0.0, step=1000.0, format="%.0f")
            
            with col2:
                supplier = st.text_input("Nhà cung cấp", placeholder="VD: Công ty ABC")
                note = st.text_area("Ghi chú", placeholder="Nhập ghi chú nếu có")
            
            submitted = st.form_submit_button("📥 Lưu phiếu nhập", type="primary")
            
            if submitted:
                success, message = db.add_import(product_id, quantity, price, supplier, note)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
        
        st.markdown("---")
        
        # Hiển thị tồn kho hiện tại của sản phẩm đã chọn
        if 'selected_product' in locals():
            current_stock = db.get_stock(product_id)
            st.info(f"📦 Tồn kho hiện tại: **{current_stock:,.2f}** {products[products['id']==product_id]['unit'].values[0]}")

# Xuất kho
elif page == "📤 Xuất kho":
    st.header("📤 Phiếu xuất kho")
    
    products = db.get_all_products()
    if products.empty:
        st.warning("Chưa có sản phẩm nào! Vui lòng thêm sản phẩm trước.")
    else:
        with st.form("export_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                product_options = {f"{row['code']} - {row['name']}": row['id'] 
                                 for _, row in products.iterrows()}
                selected_product = st.selectbox("Chọn sản phẩm *", list(product_options.keys()))
                product_id = product_options[selected_product]
                
                # Hiển thị tồn kho
                current_stock = db.get_stock(product_id)
                product_unit = products[products['id']==product_id]['unit'].values[0]
                st.info(f"📦 Tồn kho hiện tại: **{current_stock:,.2f}** {product_unit}")
                
                quantity = st.number_input("Số lượng *", min_value=0.01, step=0.01, format="%.2f", 
                                         max_value=float(current_stock) if current_stock > 0 else None)
                price = st.number_input("Đơn giá *", min_value=0.0, step=1000.0, format="%.0f")
            
            with col2:
                customer = st.text_input("Khách hàng", placeholder="VD: Công ty XYZ")
                note = st.text_area("Ghi chú", placeholder="Nhập ghi chú nếu có")
            
            submitted = st.form_submit_button("📤 Lưu phiếu xuất", type="primary")
            
            if submitted:
                if quantity > current_stock:
                    st.error(f"Số lượng xuất vượt quá tồn kho! Tồn kho hiện tại: {current_stock:,.2f}")
                else:
                    success, message = db.add_export(product_id, quantity, price, customer, note)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

# Tồn kho
elif page == "📊 Tồn kho":
    st.header("📊 Báo cáo tồn kho")
    
    stock_data = db.get_all_stock()
    
    if stock_data.empty:
        st.info("Chưa có dữ liệu tồn kho!")
    else:
        # Tìm kiếm và lọc
        col1, col2 = st.columns([3, 1])
        with col1:
            search_term = st.text_input("🔍 Tìm kiếm sản phẩm", placeholder="Nhập mã hoặc tên sản phẩm")
        with col2:
            filter_type = st.selectbox("Lọc", ["Tất cả", "Còn hàng", "Hết hàng", "Tồn kho thấp"])
        
        # Lọc dữ liệu
        filtered_data = stock_data.copy()
        
        if search_term:
            mask = (filtered_data['Mã SP'].str.contains(search_term, case=False, na=False) |
                   filtered_data['Tên SP'].str.contains(search_term, case=False, na=False))
            filtered_data = filtered_data[mask]
        
        if filter_type == "Còn hàng":
            filtered_data = filtered_data[filtered_data['Tồn kho'] > 0]
        elif filter_type == "Hết hàng":
            filtered_data = filtered_data[filtered_data['Tồn kho'] == 0]
        elif filter_type == "Tồn kho thấp":
            filtered_data = filtered_data[filtered_data['Tồn kho'] < 10]
        
        # Hiển thị thống kê
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Tổng sản phẩm", len(filtered_data))
        with col2:
            total_value = filtered_data['Tồn kho'].sum()
            st.metric("Tổng số lượng", f"{total_value:,.0f}")
        with col3:
            out_of_stock = len(filtered_data[filtered_data['Tồn kho'] == 0])
            st.metric("Sản phẩm hết hàng", out_of_stock)
        
        st.markdown("---")
        
        # Hiển thị bảng
        st.dataframe(
            filtered_data,
            use_container_width=True,
            hide_index=True
        )
        
        # Biểu đồ
        if not filtered_data.empty:
            st.subheader("📈 Biểu đồ tồn kho")
            fig = px.bar(
                filtered_data.head(20),
                x='Tên SP',
                y='Tồn kho',
                title="Biểu đồ tồn kho",
                color='Tồn kho',
                color_continuous_scale='Blues'
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

# Lịch sử nhập
elif page == "📈 Lịch sử nhập":
    st.header("📈 Lịch sử nhập kho")
    
    imports = db.get_import_history()
    
    if imports.empty:
        st.info("Chưa có lịch sử nhập kho!")
    else:
        # Lọc theo sản phẩm
        products = db.get_all_products()
        product_options = ["Tất cả"] + [f"{row['code']} - {row['name']}" 
                                       for _, row in products.iterrows()]
        selected = st.selectbox("Lọc theo sản phẩm", product_options)
        
        if selected != "Tất cả":
            product_id = products[products.apply(
                lambda x: f"{x['code']} - {x['name']}" == selected, axis=1
            )]['id'].values[0]
            imports = db.get_import_history(product_id)
        
        # Thống kê
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Tổng số phiếu", len(imports))
        with col2:
            total_qty = imports['quantity'].sum() if not imports.empty else 0
            st.metric("Tổng số lượng", f"{total_qty:,.2f}")
        with col3:
            total_value = (imports['quantity'] * imports['price']).sum() if not imports.empty else 0
            st.metric("Tổng giá trị", f"{total_value:,.0f} đ")
        
        st.markdown("---")
        
        # Hiển thị bảng
        display_imports = imports.copy()
        display_imports.columns = ['ID', 'Mã SP', 'Tên SP', 'Số lượng', 'Đơn giá', 
                                  'Nhà cung cấp', 'Ghi chú', 'Ngày nhập']
        display_imports['Thành tiền'] = display_imports['Số lượng'] * display_imports['Đơn giá']
        
        st.dataframe(
            display_imports[['Mã SP', 'Tên SP', 'Số lượng', 'Đơn giá', 
                            'Thành tiền', 'Nhà cung cấp', 'Ngày nhập']],
            use_container_width=True,
            hide_index=True
        )

# Lịch sử xuất
elif page == "📉 Lịch sử xuất":
    st.header("📉 Lịch sử xuất kho")
    
    exports = db.get_export_history()
    
    if exports.empty:
        st.info("Chưa có lịch sử xuất kho!")
    else:
        # Lọc theo sản phẩm
        products = db.get_all_products()
        product_options = ["Tất cả"] + [f"{row['code']} - {row['name']}" 
                                       for _, row in products.iterrows()]
        selected = st.selectbox("Lọc theo sản phẩm", product_options)
        
        if selected != "Tất cả":
            product_id = products[products.apply(
                lambda x: f"{x['code']} - {x['name']}" == selected, axis=1
            )]['id'].values[0]
            exports = db.get_export_history(product_id)
        
        # Thống kê
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Tổng số phiếu", len(exports))
        with col2:
            total_qty = exports['quantity'].sum() if not exports.empty else 0
            st.metric("Tổng số lượng", f"{total_qty:,.2f}")
        with col3:
            total_value = (exports['quantity'] * exports['price']).sum() if not exports.empty else 0
            st.metric("Tổng giá trị", f"{total_value:,.0f} đ")
        
        st.markdown("---")
        
        # Hiển thị bảng
        display_exports = exports.copy()
        display_exports.columns = ['ID', 'Mã SP', 'Tên SP', 'Số lượng', 'Đơn giá', 
                                  'Khách hàng', 'Ghi chú', 'Ngày xuất']
        display_exports['Thành tiền'] = display_exports['Số lượng'] * display_exports['Đơn giá']
        
        st.dataframe(
            display_exports[['Mã SP', 'Tên SP', 'Số lượng', 'Đơn giá', 
                           'Thành tiền', 'Khách hàng', 'Ngày xuất']],
            use_container_width=True,
            hide_index=True
        )

# Báo cáo
elif page == "📑 Báo cáo":
    st.header("📑 Báo cáo tổng hợp")
    
    products = db.get_all_products()
    stock_data = db.get_all_stock()
    imports = db.get_import_history()
    exports = db.get_export_history()
    
    if products.empty:
        st.info("Chưa có dữ liệu để báo cáo!")
    else:
        # Tổng quan
        st.subheader("📊 Tổng quan")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Tổng sản phẩm", len(products))
        
        with col2:
            total_import_qty = imports['quantity'].sum() if not imports.empty else 0
            st.metric("Tổng nhập", f"{total_import_qty:,.0f}")
        
        with col3:
            total_export_qty = exports['quantity'].sum() if not exports.empty else 0
            st.metric("Tổng xuất", f"{total_export_qty:,.0f}")
        
        with col4:
            total_stock = stock_data['Tồn kho'].sum() if not stock_data.empty else 0
            st.metric("Tổng tồn kho", f"{total_stock:,.0f}")
        
        st.markdown("---")
        
        # Biểu đồ so sánh nhập/xuất
        if not imports.empty or not exports.empty:
            st.subheader("📈 So sánh nhập/xuất")
            
            # Chuẩn bị dữ liệu
            import_by_date = imports.groupby(imports['created_at'].str[:10])['quantity'].sum().reset_index()
            import_by_date.columns = ['Ngày', 'Nhập']
            import_by_date['Ngày'] = pd.to_datetime(import_by_date['Ngày'])
            
            export_by_date = exports.groupby(exports['created_at'].str[:10])['quantity'].sum().reset_index()
            export_by_date.columns = ['Ngày', 'Xuất']
            export_by_date['Ngày'] = pd.to_datetime(export_by_date['Ngày'])
            
            # Merge
            comparison = pd.merge(import_by_date, export_by_date, on='Ngày', how='outer').fillna(0)
            comparison = comparison.sort_values('Ngày')
            
            fig = px.line(
                comparison,
                x='Ngày',
                y=['Nhập', 'Xuất'],
                title="Biểu đồ nhập/xuất theo thời gian",
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Top sản phẩm
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Top 10 sản phẩm nhập nhiều nhất")
            if not imports.empty:
                top_imports = imports.groupby('name')['quantity'].sum().sort_values(ascending=False).head(10)
                st.dataframe(top_imports.reset_index(), use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có dữ liệu")
        
        with col2:
            st.subheader("🏆 Top 10 sản phẩm xuất nhiều nhất")
            if not exports.empty:
                top_exports = exports.groupby('name')['quantity'].sum().sort_values(ascending=False).head(10)
                st.dataframe(top_exports.reset_index(), use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có dữ liệu")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Hệ thống quản lý kho hàng hóa**")
st.sidebar.markdown("Version 1.0")
