import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_NAME = "inventory.db"

def init_database():
    """Khởi tạo database và các bảng cần thiết"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Bảng sản phẩm
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            unit TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Bảng nhập kho
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS imports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            supplier TEXT,
            note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')
    
    # Bảng xuất kho
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS exports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            customer TEXT,
            note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def add_product(code, name, unit):
    """Thêm sản phẩm mới"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO products (code, name, unit)
            VALUES (?, ?, ?)
        ''', (code, name, unit))
        conn.commit()
        return True, "Thêm sản phẩm thành công!"
    except sqlite3.IntegrityError:
        return False, "Mã sản phẩm đã tồn tại!"
    finally:
        conn.close()

def get_all_products():
    """Lấy danh sách tất cả sản phẩm"""
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query('SELECT * FROM products ORDER BY code', conn)
    conn.close()
    return df

def add_import(product_id, quantity, price, supplier="", note=""):
    """Thêm phiếu nhập kho"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO imports (product_id, quantity, price, supplier, note)
            VALUES (?, ?, ?, ?, ?)
        ''', (product_id, quantity, price, supplier, note))
        conn.commit()
        return True, "Nhập kho thành công!"
    except Exception as e:
        return False, f"Lỗi: {str(e)}"
    finally:
        conn.close()

def add_export(product_id, quantity, price, customer="", note=""):
    """Thêm phiếu xuất kho"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        # Kiểm tra tồn kho
        current_stock = get_stock(product_id)
        if current_stock < quantity:
            return False, f"Số lượng tồn kho không đủ! Tồn kho hiện tại: {current_stock}"
        
        cursor.execute('''
            INSERT INTO exports (product_id, quantity, price, customer, note)
            VALUES (?, ?, ?, ?, ?)
        ''', (product_id, quantity, price, customer, note))
        conn.commit()
        return True, "Xuất kho thành công!"
    except Exception as e:
        return False, f"Lỗi: {str(e)}"
    finally:
        conn.close()

def get_stock(product_id):
    """Tính tồn kho của một sản phẩm"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Tổng nhập
    cursor.execute('SELECT COALESCE(SUM(quantity), 0) FROM imports WHERE product_id = ?', (product_id,))
    total_import = cursor.fetchone()[0]
    
    # Tổng xuất
    cursor.execute('SELECT COALESCE(SUM(quantity), 0) FROM exports WHERE product_id = ?', (product_id,))
    total_export = cursor.fetchone()[0]
    
    conn.close()
    return total_import - total_export

def get_all_stock():
    """Lấy tồn kho của tất cả sản phẩm"""
    products = get_all_products()
    stock_data = []
    
    for _, product in products.iterrows():
        stock = get_stock(product['id'])
        stock_data.append({
            'Mã SP': product['code'],
            'Tên SP': product['name'],
            'Đơn vị': product['unit'],
            'Tồn kho': stock
        })
    
    return pd.DataFrame(stock_data)

def get_import_history(product_id=None):
    """Lấy lịch sử nhập kho"""
    conn = sqlite3.connect(DB_NAME)
    
    if product_id:
        query = '''
            SELECT i.id, p.code, p.name, i.quantity, i.price, 
                   i.supplier, i.note, i.created_at
            FROM imports i
            JOIN products p ON i.product_id = p.id
            WHERE i.product_id = ?
            ORDER BY i.created_at DESC
        '''
        df = pd.read_sql_query(query, conn, params=(product_id,))
    else:
        query = '''
            SELECT i.id, p.code, p.name, i.quantity, i.price, 
                   i.supplier, i.note, i.created_at
            FROM imports i
            JOIN products p ON i.product_id = p.id
            ORDER BY i.created_at DESC
        '''
        df = pd.read_sql_query(query, conn)
    
    conn.close()
    return df

def get_export_history(product_id=None):
    """Lấy lịch sử xuất kho"""
    conn = sqlite3.connect(DB_NAME)
    
    if product_id:
        query = '''
            SELECT e.id, p.code, p.name, e.quantity, e.price, 
                   e.customer, e.note, e.created_at
            FROM exports e
            JOIN products p ON e.product_id = p.id
            WHERE e.product_id = ?
            ORDER BY e.created_at DESC
        '''
        df = pd.read_sql_query(query, conn, params=(product_id,))
    else:
        query = '''
            SELECT e.id, p.code, p.name, e.quantity, e.price, 
                   e.customer, e.note, e.created_at
            FROM exports e
            JOIN products p ON e.product_id = p.id
            ORDER BY e.created_at DESC
        '''
        df = pd.read_sql_query(query, conn)
    
    conn.close()
    return df

def delete_product(product_id):
    """Xóa sản phẩm"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        # Kiểm tra xem có phiếu nhập/xuất không
        cursor.execute('SELECT COUNT(*) FROM imports WHERE product_id = ?', (product_id,))
        import_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM exports WHERE product_id = ?', (product_id,))
        export_count = cursor.fetchone()[0]
        
        if import_count > 0 or export_count > 0:
            return False, "Không thể xóa sản phẩm đã có lịch sử nhập/xuất!"
        
        cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
        conn.commit()
        return True, "Xóa sản phẩm thành công!"
    except Exception as e:
        return False, f"Lỗi: {str(e)}"
    finally:
        conn.close()
