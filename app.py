"""
Computer-Store Web Application
Python Flask - CRUD Operations with SQLite
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'computer-store-secret-key-2024'

# ใช้ os.path เพื่อให้รันได้ทั้งบน Windows และ PythonAnywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'Computer-Store.db')

def get_db_connection():
    """เชื่อมต่อฐานข้อมูล SQLite"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """ตรวจสอบและสร้างฐานข้อมูลถ้ายังไม่มี"""
    if not os.path.exists(DB_PATH):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Categories
        cursor.execute('''CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL, description TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Suppliers
        cursor.execute('''CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_name TEXT NOT NULL, contact_name TEXT, email TEXT, phone TEXT,
            address TEXT, city TEXT, country TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Products
        cursor.execute('''CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL, category_id INTEGER, supplier_id INTEGER,
            price REAL NOT NULL, stock_quantity INTEGER DEFAULT 0, description TEXT,
            specifications TEXT, image_url TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(category_id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id))''')
        
        # Customers
        cursor.execute('''CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL, last_name TEXT NOT NULL, email TEXT UNIQUE,
            phone TEXT, address TEXT, city TEXT, country TEXT, postal_code TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Employees
        cursor.execute('''CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL, last_name TEXT NOT NULL, email TEXT UNIQUE,
            phone TEXT, position TEXT, hire_date DATE, salary REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Orders
        cursor.execute('''CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER, employee_id INTEGER, order_date DATE NOT NULL,
            status TEXT DEFAULT 'pending', total_amount REAL, shipping_address TEXT,
            shipping_city TEXT, shipping_country TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id))''')
        
        # Order Items
        cursor.execute('''CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER, product_id INTEGER, quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL, subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id))''')
        
        # Payments
        cursor.execute('''CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER, payment_method TEXT, payment_date DATE,
            amount REAL NOT NULL, status TEXT DEFAULT 'pending', transaction_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders(order_id))''')
        
        # Warranties
        cursor.execute('''CREATE TABLE IF NOT EXISTS warranties (
            warranty_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_item_id INTEGER, product_id INTEGER, customer_id INTEGER,
            warranty_start_date DATE, warranty_end_date DATE, warranty_type TEXT,
            status TEXT DEFAULT 'active', description TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id),
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id))''')
        
        conn.commit()
        conn.close()
        print(f"✓ สร้างฐานข้อมูลใหม่: {DB_PATH}")

# ==================== ROUTES ====================

@app.route('/')
def index():
    """หน้าหลัก - แสดงสินค้าแบบ Grid Card Layout พร้อมกรองหมวดหมู่"""
    conn = get_db_connection()
    
    # รับ category_id จาก query string (URL parameter)
    category_id = request.args.get('category')
    
    if category_id:
        # กรองสินค้าตามหมวดหมู่ที่เลือก
        products = conn.execute('''
            SELECT p.*, c.category_name, s.supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            WHERE p.category_id = ?
            ORDER BY p.product_id DESC
        ''', (category_id,)).fetchall()
    else:
        # แสดงสินค้าทั้งหมด
        products = conn.execute('''
            SELECT p.*, c.category_name, s.supplier_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.category_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            ORDER BY p.product_id DESC
        ''').fetchall()
    
    # ดึงข้อมูล categories สำหรับ filter
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    
    conn.close()
    return render_template('index.html', products=products, categories=categories, page='home', selected_category=category_id)

# ==================== PRODUCTS CRUD ====================

@app.route('/products')
def products():
    """หน้าแสดงรายการสินค้าทั้งหมด"""
    conn = get_db_connection()
    products = conn.execute('''
        SELECT p.*, c.category_name, s.supplier_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
        ORDER BY p.product_id DESC
    ''').fetchall()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_name').fetchall()
    conn.close()
    return render_template('index.html', products=products, categories=categories, suppliers=suppliers, page='products')

@app.route('/product/add', methods=['POST'])
def product_add():
    """เพิ่มสินค้าใหม่"""
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO products (product_name, category_id, supplier_id, price, stock_quantity, description, specifications, image_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        request.form['product_name'],
        request.form['category_id'],
        request.form['supplier_id'],
        float(request.form['price']),
        int(request.form['stock_quantity']),
        request.form['description'],
        request.form['specifications'],
        request.form['image_url']
    ))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มสินค้าสำเร็จ!', 'success')
    return redirect(url_for('products'))

@app.route('/product/edit/<int:id>', methods=['GET', 'POST'])
def product_edit(id):
    """แก้ไขสินค้า"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        conn.execute('''
            UPDATE products SET product_name=?, category_id=?, supplier_id=?, price=?, 
            stock_quantity=?, description=?, specifications=?, image_url=?
            WHERE product_id=?
        ''', (
            request.form['product_name'],
            request.form['category_id'],
            request.form['supplier_id'],
            float(request.form['price']),
            int(request.form['stock_quantity']),
            request.form['description'],
            request.form['specifications'],
            request.form['image_url'],
            id
        ))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขสินค้าสำเร็จ!', 'success')
        return redirect(url_for('products'))
    
    product = conn.execute('SELECT * FROM products WHERE product_id = ?', (id,)).fetchone()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name').fetchall()
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_name').fetchall()
    conn.close()
    return render_template('index.html', product=product, categories=categories, suppliers=suppliers, page='product_edit')

@app.route('/product/delete/<int:id>')
def product_delete(id):
    """ลบสินค้า"""
    conn = get_db_connection()
    conn.execute('DELETE FROM products WHERE product_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบสินค้าสำเร็จ!', 'success')
    return redirect(url_for('products'))

# ==================== CATEGORIES CRUD ====================

@app.route('/categories')
def categories_list():
    """หน้าแสดงรายการหมวดหมู่"""
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_id').fetchall()
    conn.close()
    return render_template('index.html', categories=categories, page='categories')

@app.route('/category/add', methods=['POST'])
def category_add():
    """เพิ่มหมวดหมู่"""
    conn = get_db_connection()
    conn.execute('INSERT INTO categories (category_name, description) VALUES (?, ?)',
        (request.form['category_name'], request.form['description']))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มหมวดหมู่สำเร็จ!', 'success')
    return redirect(url_for('categories_list'))

@app.route('/category/edit/<int:id>', methods=['GET', 'POST'])
def category_edit(id):
    """แก้ไขหมวดหมู่"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        conn.execute('UPDATE categories SET category_name=?, description=? WHERE category_id=?',
            (request.form['category_name'], request.form['description'], id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขหมวดหมู่สำเร็จ!', 'success')
        return redirect(url_for('categories_list'))
    
    category = conn.execute('SELECT * FROM categories WHERE category_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', category=category, page='category_edit')

@app.route('/category/delete/<int:id>')
def category_delete(id):
    """ลบหมวดหมู่"""
    conn = get_db_connection()
    conn.execute('DELETE FROM categories WHERE category_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบหมวดหมู่สำเร็จ!', 'success')
    return redirect(url_for('categories_list'))

# ==================== SUPPLIERS CRUD ====================

@app.route('/suppliers')
def suppliers_list():
    """หน้าแสดงรายการผู้จัดจำหน่าย"""
    conn = get_db_connection()
    suppliers = conn.execute('SELECT * FROM suppliers ORDER BY supplier_id').fetchall()
    conn.close()
    return render_template('index.html', suppliers=suppliers, page='suppliers')

@app.route('/supplier/add', methods=['POST'])
def supplier_add():
    """เพิ่มผู้จัดจำหน่าย"""
    conn = get_db_connection()
    conn.execute('''INSERT INTO suppliers (supplier_name, contact_name, email, phone, address, city, country) 
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (request.form['supplier_name'], request.form['contact_name'], request.form['email'],
         request.form['phone'], request.form['address'], request.form['city'], request.form['country']))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มผู้จัดจำหน่ายสำเร็จ!', 'success')
    return redirect(url_for('suppliers_list'))

@app.route('/supplier/edit/<int:id>', methods=['GET', 'POST'])
def supplier_edit(id):
    """แก้ไขผู้จัดจำหน่าย"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        conn.execute('''UPDATE suppliers SET supplier_name=?, contact_name=?, email=?, phone=?, address=?, city=?, country=? 
            WHERE supplier_id=?''',
            (request.form['supplier_name'], request.form['contact_name'], request.form['email'],
             request.form['phone'], request.form['address'], request.form['city'], request.form['country'], id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขผู้จัดจำหน่ายสำเร็จ!', 'success')
        return redirect(url_for('suppliers_list'))
    
    supplier = conn.execute('SELECT * FROM suppliers WHERE supplier_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', supplier=supplier, page='supplier_edit')

@app.route('/supplier/delete/<int:id>')
def supplier_delete(id):
    """ลบผู้จัดจำหน่าย"""
    conn = get_db_connection()
    conn.execute('DELETE FROM suppliers WHERE supplier_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบผู้จัดจำหน่ายสำเร็จ!', 'success')
    return redirect(url_for('suppliers_list'))

# ==================== CUSTOMERS CRUD ====================

@app.route('/customers')
def customers_list():
    """หน้าแสดงรายการลูกค้า"""
    conn = get_db_connection()
    customers = conn.execute('SELECT * FROM customers ORDER BY customer_id').fetchall()
    conn.close()
    return render_template('index.html', customers=customers, page='customers')

@app.route('/customer/add', methods=['POST'])
def customer_add():
    """เพิ่มลูกค้า"""
    conn = get_db_connection()
    conn.execute('''INSERT INTO customers (first_name, last_name, email, phone, address, city, country, postal_code) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (request.form['first_name'], request.form['last_name'], request.form['email'],
         request.form['phone'], request.form['address'], request.form['city'], 
         request.form['country'], request.form['postal_code']))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มลูกค้าสำเร็จ!', 'success')
    return redirect(url_for('customers_list'))

@app.route('/customer/edit/<int:id>', methods=['GET', 'POST'])
def customer_edit(id):
    """แก้ไขลูกค้า"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        conn.execute('''UPDATE customers SET first_name=?, last_name=?, email=?, phone=?, address=?, city=?, country=?, postal_code=? 
            WHERE customer_id=?''',
            (request.form['first_name'], request.form['last_name'], request.form['email'],
             request.form['phone'], request.form['address'], request.form['city'], 
             request.form['country'], request.form['postal_code'], id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขลูกค้าสำเร็จ!', 'success')
        return redirect(url_for('customers_list'))
    
    customer = conn.execute('SELECT * FROM customers WHERE customer_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', customer=customer, page='customer_edit')

@app.route('/customer/delete/<int:id>')
def customer_delete(id):
    """ลบลูกค้า"""
    conn = get_db_connection()
    conn.execute('DELETE FROM customers WHERE customer_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบลูกค้าสำเร็จ!', 'success')
    return redirect(url_for('customers_list'))

# ==================== EMPLOYEES CRUD ====================

@app.route('/employees')
def employees_list():
    """หน้าแสดงรายการพนักงาน"""
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees ORDER BY employee_id').fetchall()
    conn.close()
    return render_template('index.html', employees=employees, page='employees')

@app.route('/employee/add', methods=['POST'])
def employee_add():
    """เพิ่มพนักงาน"""
    conn = get_db_connection()
    conn.execute('''INSERT INTO employees (first_name, last_name, email, phone, position, hire_date, salary) 
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (request.form['first_name'], request.form['last_name'], request.form['email'],
         request.form['phone'], request.form['position'], request.form['hire_date'], 
         float(request.form['salary'])))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มพนักงานสำเร็จ!', 'success')
    return redirect(url_for('employees_list'))

@app.route('/employee/edit/<int:id>', methods=['GET', 'POST'])
def employee_edit(id):
    """แก้ไขพนักงาน"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        conn.execute('''UPDATE employees SET first_name=?, last_name=?, email=?, phone=?, position=?, hire_date=?, salary=? 
            WHERE employee_id=?''',
            (request.form['first_name'], request.form['last_name'], request.form['email'],
             request.form['phone'], request.form['position'], request.form['hire_date'], 
             float(request.form['salary']), id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขพนักงานสำเร็จ!', 'success')
        return redirect(url_for('employees_list'))
    
    employee = conn.execute('SELECT * FROM employees WHERE employee_id = ?', (id,)).fetchone()
    conn.close()
    return render_template('index.html', employee=employee, page='employee_edit')

@app.route('/employee/delete/<int:id>')
def employee_delete(id):
    """ลบพนักงาน"""
    conn = get_db_connection()
    conn.execute('DELETE FROM employees WHERE employee_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบพนักงานสำเร็จ!', 'success')
    return redirect(url_for('employees_list'))

# ==================== ORDERS CRUD ====================

@app.route('/orders')
def orders_list():
    """หน้าแสดงรายการคำสั่งซื้อ"""
    conn = get_db_connection()
    orders = conn.execute('''
        SELECT o.*, c.first_name || ' ' || c.last_name as customer_name, 
               e.first_name || ' ' || e.last_name as employee_name
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        LEFT JOIN employees e ON o.employee_id = e.employee_id
        ORDER BY o.order_id DESC
    ''').fetchall()
    customers = conn.execute('SELECT customer_id, first_name, last_name FROM customers ORDER BY first_name').fetchall()
    employees = conn.execute('SELECT employee_id, first_name, last_name FROM employees ORDER BY first_name').fetchall()
    conn.close()
    return render_template('index.html', orders=orders, customers=customers, employees=employees, page='orders')

@app.route('/order/add', methods=['POST'])
def order_add():
    """เพิ่มคำสั่งซื้อ"""
    conn = get_db_connection()
    conn.execute('''INSERT INTO orders (customer_id, employee_id, order_date, status, total_amount, shipping_address, shipping_city, shipping_country) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (request.form['customer_id'], request.form['employee_id'], request.form['order_date'],
         request.form['status'], float(request.form['total_amount']), request.form['shipping_address'],
         request.form['shipping_city'], request.form['shipping_country']))
    conn.commit()
    conn.close()
    flash('✓ เพิ่มคำสั่งซื้อสำเร็จ!', 'success')
    return redirect(url_for('orders_list'))

@app.route('/order/edit/<int:id>', methods=['GET', 'POST'])
def order_edit(id):
    """แก้ไขคำสั่งซื้อ"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        conn.execute('''UPDATE orders SET customer_id=?, employee_id=?, order_date=?, status=?, total_amount=?, shipping_address=?, shipping_city=?, shipping_country=? 
            WHERE order_id=?''',
            (request.form['customer_id'], request.form['employee_id'], request.form['order_date'],
             request.form['status'], float(request.form['total_amount']), request.form['shipping_address'],
             request.form['shipping_city'], request.form['shipping_country'], id))
        conn.commit()
        conn.close()
        flash('✓ แก้ไขคำสั่งซื้อสำเร็จ!', 'success')
        return redirect(url_for('orders_list'))
    
    order = conn.execute('SELECT * FROM orders WHERE order_id = ?', (id,)).fetchone()
    customers = conn.execute('SELECT customer_id, first_name, last_name FROM customers ORDER BY first_name').fetchall()
    employees = conn.execute('SELECT employee_id, first_name, last_name FROM employees ORDER BY first_name').fetchall()
    conn.close()
    return render_template('index.html', order=order, customers=customers, employees=employees, page='order_edit')

@app.route('/order/delete/<int:id>')
def order_delete(id):
    """ลบคำสั่งซื้อ"""
    conn = get_db_connection()
    conn.execute('DELETE FROM orders WHERE order_id = ?', (id,))
    conn.commit()
    conn.close()
    flash('✓ ลบคำสั่งซื้อสำเร็จ!', 'success')
    return redirect(url_for('orders_list'))

# ==================== THEME ROUTE ====================

@app.route('/set-theme/<theme>')
def set_theme(theme):
    """ตั้งค่าธีม"""
    session['theme'] = theme
    return redirect(request.referrer or url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)