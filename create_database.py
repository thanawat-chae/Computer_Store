"""
สคริปต์สร้างฐานข้อมูล SQLite - Computer Store
"""
import sqlite3
from datetime import datetime, timedelta
import random

# สร้างการเชื่อมต่อฐานข้อมูล
conn = sqlite3.connect('d:\\งาน\\Computer Store\\Computer-Store.db')
cursor = conn.cursor()

# ลบตารางเดิมถ้ามีอยู่
cursor.execute('DROP TABLE IF EXISTS warranties')
cursor.execute('DROP TABLE IF EXISTS payments')
cursor.execute('DROP TABLE IF EXISTS order_items')
cursor.execute('DROP TABLE IF EXISTS orders')
cursor.execute('DROP TABLE IF EXISTS employees')
cursor.execute('DROP TABLE IF EXISTS customers')
cursor.execute('DROP TABLE IF EXISTS products')
cursor.execute('DROP TABLE IF EXISTS suppliers')
cursor.execute('DROP TABLE IF EXISTS categories')

# =====================
# 1. ตาราง categories
# =====================
cursor.execute('''
CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL,
    description TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

categories_data = [
    ('Laptop', 'โน้ตบุ๊กและแล็ปท็อป'),
    ('Desktop', 'คอมพิวเตอร์ตั้งโต๊ะ'),
    ('Monitor', 'จอมอนิเตอร์'),
    ('Keyboard', 'คีย์บอร์ด'),
    ('Mouse', 'เมาส์'),
    ('Headset', 'หูฟังและไมโครโฟน'),
    ('Storage', 'อุปกรณ์จัดเก็บข้อมูล'),
    ('Network', 'อุปกรณ์เครือข่าย'),
    ('Printer', 'เครื่องพิมพ์'),
    ('Accessory', 'อุปกรณ์เสริม'),
]

cursor.executemany('INSERT INTO categories (category_name, description) VALUES (?, ?)', categories_data)
cursor.execute('''
CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL,
    contact_name TEXT,
    email TEXT,
    phone TEXT,
    address TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

suppliers_data = [
    ('TechSupply Co.', 'John Smith', 'john@techsupply.com', '02-123-4567', '123 Tech Street, Bangkok'),
    ('Digital Source Ltd.', 'Mary Johnson', 'mary@digitalsource.com', '02-234-5678', '456 Digital Ave, Bangkok'),
    ('Computer World', 'David Lee', 'david@compworld.com', '02-345-6789', '789 Computer Rd, Bangkok'),
    ('Gadget Pro', 'Sarah Wilson', 'sarah@gadgetpro.com', '02-456-7890', '321 Gadget Lane, Bangkok'),
    ('IT Solutions', 'Mike Brown', 'mike@itsolutions.com', '02-567-8901', '654 IT Plaza, Bangkok'),
    ('Tech Import', 'Lisa Chen', 'lisa@techimport.com', '02-678-9012', '987 Import Blvd, Bangkok'),
    ('Byte Store', 'Tom Harris', 'tom@bytestore.com', '02-789-0123', '159 Byte Street, Bangkok'),
    ('Data Tech', 'Amy Davis', 'amy@datatech.com', '02-890-1234', '753 Data Road, Bangkok'),
    ('Hardware Hub', 'Chris Martin', 'chris@hardwarehub.com', '02-901-2345', '246 Hardware Ave, Bangkok'),
    ('System Plus', 'Kevin Taylor', 'kevin@systemplus.com', '02-012-3456', '864 System Lane, Bangkok'),
]

cursor.executemany('INSERT INTO suppliers (supplier_name, contact_name, email, phone, address) VALUES (?, ?, ?, ?, ?)', suppliers_data)

# =====================
# 3. ตาราง products
# =====================
cursor.execute('''
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    category_id INTEGER,
    supplier_id INTEGER,
    price REAL NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    description TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
)
''')

products_data = [
    ('MacBook Pro 14"', 1, 1, 59000, 25, 'MacBook Pro M3 14-inch, 16GB RAM, 512GB SSD'),
    ('Dell XPS 15', 1, 2, 45000, 15, 'Dell XPS 15 Intel Core i7, 32GB RAM, 1TB SSD'),
    ('HP Pavilion', 1, 3, 28000, 30, 'HP Pavilion Intel Core i5, 16GB RAM, 512GB SSD'),
    ('ASUS ROG Desktop', 2, 4, 65000, 10, 'ASUS ROG Intel i9, 64GB RAM, 2TB SSD'),
    ('Acer Aspire Desktop', 2, 5, 22000, 20, 'Acer Aspire Intel i5, 16GB RAM, 512GB SSD'),
    ('LG UltraWide 34"', 3, 1, 15000, 40, 'LG 34-inch UltraWide Monitor, 3440x1440'),
    ('Samsung Odyssey G7', 3, 2, 18000, 25, 'Samsung 27-inch Gaming Monitor, 240Hz'),
    ('Dell Mechanical Keyboard', 4, 6, 3500, 50, 'Dell Mechanical Gaming Keyboard, RGB'),
    ('Logitech MX Keys', 4, 7, 2500, 60, 'Logitech Wireless Keyboard, Backlit'),
    ('Razer DeathAdder', 5, 8, 1500, 80, 'Razer Gaming Mouse, 16000 DPI'),
    ('Logitech G502', 5, 7, 1800, 70, 'Logitech Gaming Mouse, 25600 DPI'),
    ('SteelSeries Arctis 7', 6, 4, 4500, 35, 'SteelSeries Gaming Headset, Wireless'),
    ('Corsair Void Pro', 6, 6, 3200, 40, 'Corsair Surround Gaming Headset'),
    ('WD Black 1TB', 7, 8, 2500, 100, 'WD Black 1TB NVMe SSD'),
    ('Seagate Barracuda 2TB', 7, 9, 1800, 120, 'Seagate 2TB HDD, 7200RPM'),
    ('ASUS RT-AX88U', 8, 5, 8500, 30, 'ASUS WiFi 6 Router, 6000Mbps'),
    ('TP-Link Deco X20', 8, 7, 4500, 45, 'TP-Link Mesh WiFi System'),
    ('HP LaserJet Pro', 9, 3, 12000, 15, 'HP Laser Printer, 40ppm'),
    ('Canon Pixma G3070', 9, 2, 5500, 25, 'Canon Ink Tank Printer'),
    ('USB-C Hub', 10, 6, 1200, 150, 'USB-C 7-in-1 Hub, HDMI, USB 3.0'),
]

cursor.executemany('INSERT INTO products (product_name, category_id, supplier_id, price, stock_quantity, description) VALUES (?, ?, ?, ?, ?, ?)', products_data)

# =====================
# 4. ตาราง customers
# =====================
cursor.execute('''
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    address TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

customers_data = [
    ('สมชาย', 'วงศ์สกุล', 'somchai@example.com', '081-234-5678', '123 ถ.พหลโยธิน กรุงเทพ'),
    ('สมหญิง', 'ใจดี', 'sanying@example.com', '082-345-6789', '456 ถ.สุขุมวิท กรุงเทพ'),
    ('วิชัย', 'รักษา', 'wichai@example.com', '083-456-7890', '789 ถ.ราชดำเนิน กรุงเทพ'),
    ('อนุชา', 'ศรีสุวรรณ', 'anucha@example.com', '084-567-8901', '321 ถ.เจริญกรุง กรุงเทพ'),
    ('ประเสริฐ', 'กล้าหาญ', 'prasert@example.com', '085-678-9012', '654 ถ.พระราม 4 กรุงเทพ'),
    ('นภา', 'ใจงาม', 'napa@example.com', '086-789-0123', '987 ถ.ลาดพร้าว กรุงเทพ'),
    ('มาลี', 'สว่างงาม', 'malee@example.com', '087-890-1234', '159 ถ.สีลม กรุงเทพ'),
    ('สุนีย์', 'รัตนา', 'sunee@example.com', '088-901-2345', '246 ถ.วิทยุ กรุงเทพ'),
    ('ธนพล', 'ชัยวัฒน์', 'thanapol@example.com', '089-012-3456', '753 ถ.อโศก กรุงเทพ'),
    ('พิมพ์', 'ชลธร', 'pimchontor@example.com', '090-123-4567', '864 ถ.เพลินจิต กรุงเทพ'),
]

cursor.executemany('INSERT INTO customers (first_name, last_name, email, phone, address) VALUES (?, ?, ?, ?, ?)', customers_data)

# =====================
# 5. ตาราง employees
# =====================
cursor.execute('''
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    position TEXT,
    salary REAL,
    hire_date TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

employees_data = [
    ('กิตติ', 'ธรรมวิเศษ', 'kittikhun@computerstore.com', '061-111-1111', 'ผู้จัดการ', 50000, '2020-01-15'),
    ('ปิยะ', 'บุตรา', 'piyabut@computerstore.com', '061-222-2222', 'พนักงานขาย', 25000, '2021-03-20'),
    ('ศิริพร', 'แก้วใส', 'siriporn@computerstore.com', '061-333-3333', 'พนักงานขาย', 22000, '2021-06-10'),
    ('สุรศักดิ์', 'นาคะ', 'surasak@computerstore.com', '061-444-4444', 'ช่างเทคนิค', 28000, '2020-08-05'),
    ('วรรณี', 'สมบูรณ์', 'wannee@computerstore.com', '061-555-5555', 'พนักงานบัญชี', 26000, '2021-02-28'),
    ('อภิชาติ', 'หงษ์ทอง', 'apichart@computerstore.com', '061-666-6666', 'พนักงานขาย', 23000, '2022-01-10'),
    ('จิราพร', 'วงศ์อนุกูล', 'jiraporn@computerstore.com', '061-777-7777', 'พนักงานขาย', 21000, '2022-04-15'),
    ('สมศักดิ์', 'เจริญ', 'somsak@computerstore.com', '061-888-8888', 'หัวหน้าคลังสินค้า', 30000, '2020-05-20'),
    ('นารี', 'รัตนชัย', 'naree@computerstore.com', '061-999-9999', 'พนักงานบริการลูกค้า', 20000, '2022-07-01'),
    ('ธีระ', 'วิริยะ', 'theera@computerstore.com', '062-111-2222', 'พนักงานขาย', 21500, '2022-09-12'),
]

cursor.executemany('INSERT INTO employees (first_name, last_name, email, phone, position, salary, hire_date) VALUES (?, ?, ?, ?, ?, ?, ?)', employees_data)

# =====================
# 6. ตาราง orders
# =====================
cursor.execute('''
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    employee_id INTEGER,
    order_date TEXT NOT NULL,
    total_amount REAL NOT NULL,
    status TEXT DEFAULT 'pending',
    shipping_address TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
)
''')

# สร้าง orders
base_date = datetime(2024, 1, 1)
orders_data = []
for i in range(1, 11):
    order_date = (base_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
    customer_id = random.randint(1, 10)
    employee_id = random.randint(1, 10)
    total_amount = random.uniform(5000, 80000)
    status = random.choice(['pending', 'processing', 'shipped', 'delivered', 'completed'])
    shipping_address = f"123 ถ.สุขุมวิท กรุงเทพ {i}"
    orders_data.append((customer_id, employee_id, order_date, round(total_amount, 2), status, shipping_address))

cursor.executemany('INSERT INTO orders (customer_id, employee_id, order_date, total_amount, status, shipping_address) VALUES (?, ?, ?, ?, ?, ?)', orders_data)

# =====================
# 7. ตาราง order_items
# =====================
cursor.execute('''
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    subtotal REAL NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
)
''')

order_items_data = []
for order_id in range(1, 11):
    num_items = random.randint(1, 5)
    for _ in range(num_items):
        product_id = random.randint(1, 20)
        quantity = random.randint(1, 5)
        unit_price = random.uniform(1500, 60000)
        subtotal = quantity * unit_price
        order_items_data.append((order_id, product_id, quantity, round(unit_price, 2), round(subtotal, 2)))

cursor.executemany('INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal) VALUES (?, ?, ?, ?, ?)', order_items_data)

# =====================
# 8. ตาราง payments
# =====================
cursor.execute('''
CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    payment_method TEXT NOT NULL,
    amount REAL NOT NULL,
    payment_date TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
)
''')

payments_data = []
for order_id in range(1, 11):
    payment_method = random.choice(['cash', 'credit_card', 'bank_transfer', 'e-wallet'])
    amount = random.uniform(5000, 80000)
    payment_date = (base_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
    status = random.choice(['pending', 'completed', 'failed'])
    payments_data.append((order_id, payment_method, round(amount, 2), payment_date, status))

cursor.executemany('INSERT INTO payments (order_id, payment_method, amount, payment_date, status) VALUES (?, ?, ?, ?, ?)', payments_data)

# =====================
# 9. ตาราง warranties
# =====================
cursor.execute('''
CREATE TABLE warranties (
    warranty_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_item_id INTEGER,
    product_id INTEGER,
    customer_id INTEGER,
    warranty_start_date TEXT NOT NULL,
    warranty_end_date TEXT NOT NULL,
    warranty_type TEXT,
    status TEXT DEFAULT 'active',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
)
''')

warranties_data = []
for i in range(1, 11):
    order_item_id = random.randint(1, 30)
    product_id = random.randint(1, 20)
    customer_id = random.randint(1, 10)
    warranty_start = base_date + timedelta(days=random.randint(0, 180))
    warranty_end = warranty_start + timedelta(days=random.choice([365, 730, 1095]))
    warranty_type = random.choice(['standard', 'extended', 'premium'])
    status = random.choice(['active', 'expired', 'claimed'])
    warranties_data.append((
        order_item_id, product_id, customer_id,
        warranty_start.strftime('%Y-%m-%d'),
        warranty_end.strftime('%Y-%m-%d'),
        warranty_type, status
    ))

cursor.executemany('INSERT INTO warranties (order_item_id, product_id, customer_id, warranty_start_date, warranty_end_date, warranty_type, status) VALUES (?, ?, ?, ?, ?, ?, ?)', warranties_data)

# บันทึกการเปลี่ยนแปลง
conn.commit()

print("✅ สร้างฐานข้อมูล Computer-Store.db สำเร็จ!")
print("\n📊 สรุปจำนวน Record ในแต่ละตาราง:")
print("-" * 40)

# นับจำนวน record ในแต่ละตาราง
tables = ['categories', 'suppliers', 'products', 'customers', 'employees', 'orders', 'order_items', 'payments', 'warranties']
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  {table}: {count} records")

conn.close()