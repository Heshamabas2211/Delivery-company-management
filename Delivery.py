import sys
import sqlite3
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QTabWidget, QComboBox, QDateEdit, QMessageBox, QFormLayout,
                             QGroupBox, QHeaderView, QFileDialog, QStackedWidget)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QIcon, QColor
import pandas as pd
from datetime import datetime
import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt

class DeliveryCompanyApp(QMainWindow):
    def __init__(self):
        super().__init__()
      

        # ✅ أظهر شاشة تسجيل الدخول
        self.show_login()


    def show_login(self):
        self.login_window = QWidget()
        self.login_window.setWindowTitle("تسجيل الدخول")
       # self.login_window.setGeometry(200, 200, 400, 200)

        layout = QVBoxLayout()

        label = QLabel("اسم المستخدم:")
        self.username_input = QLineEdit()

        label2 = QLabel("كلمة المرور:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)

        login_btn = QPushButton("تسجيل الدخول")
        login_btn.setStyleSheet("background-color: #2980b9; color: white; font-size: 16px;")
        login_btn.clicked.connect(self.check_login)

        layout.addWidget(label)
        layout.addWidget(self.username_input)
        layout.addWidget(label2)
        layout.addWidget(self.password_input)
        layout.addWidget(login_btn)

        self.login_window.setLayout(layout)
        self.login_window.show()


    def check_login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if username == "admin" and password == "1234567890":
            self.login_window.close()  # إغلاق نافذة تسجيل الدخول
            self.setLayoutDirection(Qt.RightToLeft)
            self.setWindowTitle("نظام إدارة شركة توصيل طلبات")
            self.setGeometry(100, 100, 1200, 800)
            self.setWindowIcon(QIcon("delivery_icon.png"))  # استبدلها بأيقونة فعلية
            # ✅ تفعيل الواجهة الرئيسية
            self.create_database()
            self.init_ui()
            self.load_data()
            self.show()

        else:
            QMessageBox.warning(None, "خطأ", "اسم المستخدم أو كلمة المرور غير صحيحة!")
        
    def create_database(self):
        self.conn = sqlite3.connect("delivery_company.db")
        self.cursor = self.conn.cursor()
        
        # جدول المندوبين
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS delivery_staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            address TEXT,
            vehicle_type TEXT NOT NULL,
            vehicle_number TEXT NOT NULL,
            hire_date TEXT NOT NULL,
            salary REAL NOT NULL,
            status TEXT NOT NULL,
            notes TEXT
        )
        """)
        
        # جدول العملاء
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            address TEXT NOT NULL,
            registration_date TEXT NOT NULL,
            notes TEXT
        )
        """)
        
        # جدول الطلبات
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            delivery_staff_id INTEGER,
            order_date TEXT NOT NULL,
            delivery_date TEXT,
            pickup_address TEXT NOT NULL,
            delivery_address TEXT NOT NULL,
            items_description TEXT NOT NULL,
            weight REAL,
            price REAL NOT NULL,
            delivery_fee REAL NOT NULL,
            status TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (delivery_staff_id) REFERENCES delivery_staff(id)
        )
        """)
        
        # جدول الرواتب
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS salaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id INTEGER NOT NULL,
            month INTEGER NOT NULL,
            year INTEGER NOT NULL,
            base_salary REAL NOT NULL,
            bonuses REAL DEFAULT 0,
            deductions REAL DEFAULT 0,
            total REAL NOT NULL,
            payment_date TEXT,
            status TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY (staff_id) REFERENCES delivery_staff(id)
        )
        """)
        
        # جدول المصروفات
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            staff_id INTEGER,
            FOREIGN KEY (staff_id) REFERENCES delivery_staff(id)
        )
        """)
        
        self.conn.commit()
    
    def init_ui(self):
        # إنشاء الواجهة الرئيسية
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # التصميم العام
        main_layout = QVBoxLayout()
        main_widget.setLayout(main_layout)
        
        # شريط العنوان
        title_bar = QLabel("نظام إدارة شركة توصيل طلبات")
        title_bar.setStyleSheet("""
            background-color: #2c3e50;
            color: white;
            padding: 15px;
            font-size: 20px;
            font-weight: bold;
            qproperty-alignment: AlignCenter;
            border-radius: 5px;
        """)
        main_layout.addWidget(title_bar)
        
        # تبويبات النظام
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # تبويب المندوبين
        self.create_delivery_staff_tab()
        
        # تبويب العملاء
        self.create_customers_tab()
        
        # تبويب الطلبات
        self.create_orders_tab()
        
        # تبويب الرواتب
        self.create_salaries_tab()
        
        # تبويب المصروفات
        self.create_expenses_tab()
        
        # تبويب التقارير
        self.create_reports_tab()
        
        # تبويب الإعدادات
        self.create_settings_tab()
        self.create_help_tab()
        # إضافة تبويبات إلى الواجهة
        self.tabs.addTab(self.delivery_staff_tab, "المندوبين")
        self.tabs.addTab(self.customers_tab, "العملاء")
        self.tabs.addTab(self.orders_tab, "الطلبات")
        self.tabs.addTab(self.salaries_tab, "الرواتب")
        self.tabs.addTab(self.expenses_tab, "المصروفات")
        self.tabs.addTab(self.reports_tab, "التقارير")
        self.tabs.addTab(self.settings_tab, "الإعدادات")
        self.tabs.addTab(self.help_tab, "عن المطور")
        
        # شريط الحالة
        self.statusBar().showMessage("heshamabas541996@gmail.com -..- +201210299785")
    
    def create_delivery_staff_tab(self):
        self.delivery_staff_tab = QWidget()
        layout = QVBoxLayout()
        self.delivery_staff_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("إدارة المندوبين")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # نموذج إضافة/تعديل مندوب
        form_group = QGroupBox("بيانات المندوب")
        form_layout = QFormLayout()
        
        self.staff_id = QLineEdit()
        self.staff_id.setVisible(False)
        self.staff_name = QLineEdit()
        self.staff_phone = QLineEdit()
        self.staff_email = QLineEdit()
        self.staff_address = QLineEdit()
        self.staff_vehicle_type = QComboBox()
        self.staff_vehicle_type.addItems(["دراجة نارية", "سيارة", "شاحنة صغيرة"])
        self.staff_vehicle_number = QLineEdit()
        self.staff_hire_date = QDateEdit()
        self.staff_hire_date.setDate(QDate.currentDate())
        self.staff_salary = QLineEdit()
        self.staff_status = QComboBox()
        self.staff_status.addItems(["نشط", "غير نشط", "إجازة", "مستعجل"])
        self.staff_notes = QLineEdit()
        
        form_layout.addRow("رقم المندوب (تلقائي):", self.staff_id)
        form_layout.addRow("اسم المندوب:", self.staff_name)
        form_layout.addRow("رقم الهاتف:", self.staff_phone)
        form_layout.addRow("البريد الإلكتروني:", self.staff_email)
        form_layout.addRow("العنوان:", self.staff_address)
        form_layout.addRow("نوع المركبة:", self.staff_vehicle_type)
        form_layout.addRow("رقم المركبة:", self.staff_vehicle_number)
        form_layout.addRow("تاريخ التعيين:", self.staff_hire_date)
        form_layout.addRow("الراتب الأساسي (ريال سعودي):", self.staff_salary)
        form_layout.addRow("الحالة:", self.staff_status)
        form_layout.addRow("ملاحظات:", self.staff_notes)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # أزرار التحكم
        button_layout = QHBoxLayout()
        
        self.add_staff_btn = QPushButton("إضافة مندوب")
        self.add_staff_btn.setStyleSheet("background-color: #27ae60; color: white;")
        self.add_staff_btn.clicked.connect(self.add_delivery_staff)
        
        self.update_staff_btn = QPushButton("تحديث البيانات")
        self.update_staff_btn.setStyleSheet("background-color: #f39c12; color: white;")
        self.update_staff_btn.clicked.connect(self.update_delivery_staff)
        
        self.delete_staff_btn = QPushButton("حذف المندوب")
        self.delete_staff_btn.setStyleSheet("background-color: #e74c3c; color: white;")
        self.delete_staff_btn.clicked.connect(self.delete_delivery_staff)
        
        self.clear_staff_btn = QPushButton("مسح الحقول")
        self.clear_staff_btn.setStyleSheet("background-color: #95a5a6; color: white;")
        self.clear_staff_btn.clicked.connect(self.clear_staff_fields)
        
        button_layout.addWidget(self.add_staff_btn)
        button_layout.addWidget(self.update_staff_btn)
        button_layout.addWidget(self.delete_staff_btn)
        button_layout.addWidget(self.clear_staff_btn)
        
        layout.addLayout(button_layout)
        
        # جدول عرض المندوبين
        self.staff_table = QTableWidget()
        self.staff_table.setColumnCount(10)
        self.staff_table.setHorizontalHeaderLabels([
            "ID", "الاسم", "الهاتف", "نوع المركبة", "رقم المركبة", 
            "تاريخ التعيين", "الراتب", "الحالة", "البريد الإلكتروني", "العنوان"
        ])
        self.staff_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.staff_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.staff_table.setSelectionMode(QTableWidget.SingleSelection)
        self.staff_table.cellClicked.connect(self.load_staff_data)
        
        layout.addWidget(self.staff_table)
    
    def create_customers_tab(self):
        self.customers_tab = QWidget()
        layout = QVBoxLayout()
        self.customers_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("إدارة العملاء")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # نموذج إضافة/تعديل عميل
        form_group = QGroupBox("بيانات العميل")
        form_layout = QFormLayout()
        
        self.customer_id = QLineEdit()
        self.customer_id.setVisible(False)
        self.customer_name = QLineEdit()
        self.customer_phone = QLineEdit()
        self.customer_email = QLineEdit()
        self.customer_address = QLineEdit()
        self.customer_reg_date = QDateEdit()
        self.customer_reg_date.setDate(QDate.currentDate())
        self.customer_notes = QLineEdit()
        
        form_layout.addRow("رقم العميل (تلقائي):", self.customer_id)
        form_layout.addRow("اسم العميل:", self.customer_name)
        form_layout.addRow("رقم الهاتف:", self.customer_phone)
        form_layout.addRow("البريد الإلكتروني:", self.customer_email)
        form_layout.addRow("العنوان:", self.customer_address)
        form_layout.addRow("تاريخ التسجيل:", self.customer_reg_date)
        form_layout.addRow("ملاحظات:", self.customer_notes)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # أزرار التحكم
        button_layout = QHBoxLayout()
        
        self.add_customer_btn = QPushButton("إضافة عميل")
        self.add_customer_btn.setStyleSheet("background-color: #27ae60; color: white;")
        self.add_customer_btn.clicked.connect(self.add_customer)
        
        self.update_customer_btn = QPushButton("تحديث البيانات")
        self.update_customer_btn.setStyleSheet("background-color: #f39c12; color: white;")
        self.update_customer_btn.clicked.connect(self.update_customer)
        
        self.delete_customer_btn = QPushButton("حذف العميل")
        self.delete_customer_btn.setStyleSheet("background-color: #e74c3c; color: white;")
        self.delete_customer_btn.clicked.connect(self.delete_customer)
        
        self.clear_customer_btn = QPushButton("مسح الحقول")
        self.clear_customer_btn.setStyleSheet("background-color: #95a5a6; color: white;")
        self.clear_customer_btn.clicked.connect(self.clear_customer_fields)
        
        button_layout.addWidget(self.add_customer_btn)
        button_layout.addWidget(self.update_customer_btn)
        button_layout.addWidget(self.delete_customer_btn)
        button_layout.addWidget(self.clear_customer_btn)
        
        layout.addLayout(button_layout)
        
        # جدول عرض العملاء
        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(7)
        self.customers_table.setHorizontalHeaderLabels([
            "ID", "الاسم", "الهاتف", "البريد الإلكتروني", "العنوان", "تاريخ التسجيل", "ملاحظات"
        ])
        self.customers_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.customers_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.customers_table.setSelectionMode(QTableWidget.SingleSelection)
        self.customers_table.cellClicked.connect(self.load_customer_data)
        
        layout.addWidget(self.customers_table)
    
    def create_orders_tab(self):
        self.orders_tab = QWidget()
        layout = QVBoxLayout()
        self.orders_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("إدارة الطلبات")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # نموذج إضافة/تعديل طلب
        form_group = QGroupBox("بيانات الطلب")
        form_layout = QFormLayout()
        
        self.order_id = QLineEdit()
        self.order_id.setVisible(False)
        self.order_customer = QComboBox()
        self.order_delivery_staff = QComboBox()
        self.order_date = QDateEdit()
        self.order_date.setDate(QDate.currentDate())
        self.order_delivery_date = QDateEdit()
        self.order_delivery_date.setDate(QDate.currentDate())
        self.order_pickup_address = QLineEdit()
        self.order_delivery_address = QLineEdit()
        self.order_items = QLineEdit()
        self.order_weight = QLineEdit()
        self.order_price = QLineEdit()
        self.order_delivery_fee = QLineEdit()
        self.order_status = QComboBox()
        self.order_status.addItems(["قيد المعالجة", "تم التجهيز", "قيد التوصيل", "تم التوصيل", "ملغى"])
        self.order_payment_method = QComboBox()
        self.order_payment_method.addItems(["نقدي", "تحويل بنكي", "بطاقة ائتمان"])
        self.order_payment_status = QComboBox()
        self.order_payment_status.addItems(["مدفوع", "غير مدفوع", "جزئي"])
        self.order_notes = QLineEdit()
        
        form_layout.addRow("رقم الطلب (تلقائي):", self.order_id)
        form_layout.addRow("العميل:", self.order_customer)
        form_layout.addRow("مندوب التوصيل:", self.order_delivery_staff)
        form_layout.addRow("تاريخ الطلب:", self.order_date)
        form_layout.addRow("تاريخ التوصيل:", self.order_delivery_date)
        form_layout.addRow("عنوان الاستلام:", self.order_pickup_address)
        form_layout.addRow("عنوان التوصيل:", self.order_delivery_address)
        form_layout.addRow("وصف الطلب:", self.order_items)
        form_layout.addRow("الوزن (كجم):", self.order_weight)
        form_layout.addRow("سعر الطلب (ريال سعودي):", self.order_price)
        form_layout.addRow("رسوم التوصيل (ريال سعودي):", self.order_delivery_fee)
        form_layout.addRow("حالة الطلب:", self.order_status)
        form_layout.addRow("طريقة الدفع:", self.order_payment_method)
        form_layout.addRow("حالة الدفع:", self.order_payment_status)
        form_layout.addRow("ملاحظات:", self.order_notes)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # أزرار التحكم
        button_layout = QHBoxLayout()
        
        self.add_order_btn = QPushButton("إضافة طلب")
        self.add_order_btn.setStyleSheet("background-color: #27ae60; color: white;")
        self.add_order_btn.clicked.connect(self.add_order)
        
        self.update_order_btn = QPushButton("تحديث البيانات")
        self.update_order_btn.setStyleSheet("background-color: #f39c12; color: white;")
        self.update_order_btn.clicked.connect(self.update_order)
        
        self.delete_order_btn = QPushButton("حذف الطلب")
        self.delete_order_btn.setStyleSheet("background-color: #e74c3c; color: white;")
        self.delete_order_btn.clicked.connect(self.delete_order)
        
        self.clear_order_btn = QPushButton("مسح الحقول")
        self.clear_order_btn.setStyleSheet("background-color: #95a5a6; color: white;")
        self.clear_order_btn.clicked.connect(self.clear_order_fields)
        
        button_layout.addWidget(self.add_order_btn)
        button_layout.addWidget(self.update_order_btn)
        button_layout.addWidget(self.delete_order_btn)
        button_layout.addWidget(self.clear_order_btn)
        
        layout.addLayout(button_layout)
        
        # جدول عرض الطلبات
        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(10)
        self.orders_table.setHorizontalHeaderLabels([
            "ID", "العميل", "مندوب التوصيل", "تاريخ الطلب", "حالة الطلب", 
            "سعر الطلب", "رسوم التوصيل", "طريقة الدفع", "حالة الدفع", "ملاحظات"
        ])
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.orders_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.orders_table.setSelectionMode(QTableWidget.SingleSelection)
        self.orders_table.cellClicked.connect(self.load_order_data)
        
        layout.addWidget(self.orders_table)
    
    def create_salaries_tab(self):
        self.salaries_tab = QWidget()
        layout = QVBoxLayout()
        self.salaries_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("إدارة الرواتب")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # نموذج إضافة/تعديل راتب
        form_group = QGroupBox("بيانات الراتب")
        form_layout = QFormLayout()
        
        self.salary_id = QLineEdit()
        self.salary_id.setVisible(False)
        self.salary_staff = QComboBox()
        self.salary_month = QComboBox()
        self.salary_month.addItems(["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", 
                                  "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"])
        self.salary_year = QLineEdit()
        self.salary_year.setText(str(QDate.currentDate().year()))
        self.salary_base = QLineEdit()
        self.salary_bonuses = QLineEdit()
        self.salary_bonuses.setText("0")
        self.salary_deductions = QLineEdit()
        self.salary_deductions.setText("0")
        self.salary_total = QLineEdit()
        self.salary_payment_date = QDateEdit()
        self.salary_payment_date.setDate(QDate.currentDate())
        self.salary_status = QComboBox()
        self.salary_status.addItems(["مدفوع", "غير مدفوع", "متأخر"])
        self.salary_notes = QLineEdit()
        
        form_layout.addRow("رقم الراتب (تلقائي):", self.salary_id)
        form_layout.addRow("المندوب:", self.salary_staff)
        form_layout.addRow("الشهر:", self.salary_month)
        form_layout.addRow("السنة:", self.salary_year)
        form_layout.addRow("الراتب الأساسي (ريال سعودي):", self.salary_base)
        form_layout.addRow("المكافآت (ريال سعودي):", self.salary_bonuses)
        form_layout.addRow("الخصومات (ريال سعودي):", self.salary_deductions)
        form_layout.addRow("الإجمالي (ريال سعودي):", self.salary_total)
        form_layout.addRow("تاريخ الدفع:", self.salary_payment_date)
        form_layout.addRow("حالة الدفع:", self.salary_status)
        form_layout.addRow("ملاحظات:", self.salary_notes)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # أزرار التحكم
        button_layout = QHBoxLayout()
        
        self.add_salary_btn = QPushButton("إضافة راتب")
        self.add_salary_btn.setStyleSheet("background-color: #27ae60; color: white;")
        self.add_salary_btn.clicked.connect(self.add_salary)
        
        self.update_salary_btn = QPushButton("تحديث البيانات")
        self.update_salary_btn.setStyleSheet("background-color: #f39c12; color: white;")
        self.update_salary_btn.clicked.connect(self.update_salary)
        
        self.delete_salary_btn = QPushButton("حذف الراتب")
        self.delete_salary_btn.setStyleSheet("background-color: #e74c3c; color: white;")
        self.delete_salary_btn.clicked.connect(self.delete_salary)
        
        self.clear_salary_btn = QPushButton("مسح الحقول")
        self.clear_salary_btn.setStyleSheet("background-color: #95a5a6; color: white;")
        self.clear_salary_btn.clicked.connect(self.clear_salary_fields)
        
        self.calculate_salary_btn = QPushButton("حساب الراتب")
        self.calculate_salary_btn.setStyleSheet("background-color: #3498db; color: white;")
        self.calculate_salary_btn.clicked.connect(self.calculate_salary)
        
        button_layout.addWidget(self.add_salary_btn)
        button_layout.addWidget(self.update_salary_btn)
        button_layout.addWidget(self.delete_salary_btn)
        button_layout.addWidget(self.clear_salary_btn)
        button_layout.addWidget(self.calculate_salary_btn)
        
        layout.addLayout(button_layout)
        
        # جدول عرض الرواتب
        self.salaries_table = QTableWidget()
        self.salaries_table.setColumnCount(9)
        self.salaries_table.setHorizontalHeaderLabels([
            "ID", "المندوب", "الشهر", "السنة", "الراتب الأساسي", 
            "المكافآت", "الخصومات", "الإجمالي", "حالة الدفع"
        ])
        self.salaries_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.salaries_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.salaries_table.setSelectionMode(QTableWidget.SingleSelection)
        self.salaries_table.cellClicked.connect(self.load_salary_data)
        
        layout.addWidget(self.salaries_table)
    
    def create_expenses_tab(self):
        self.expenses_tab = QWidget()
        layout = QVBoxLayout()
        self.expenses_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("إدارة المصروفات")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # نموذج إضافة/تعديل مصروف
        form_group = QGroupBox("بيانات المصروف")
        form_layout = QFormLayout()
        
        self.expense_id = QLineEdit()
        self.expense_id.setVisible(False)
        self.expense_type = QComboBox()
        self.expense_type.addItems(["وقود", "صيانة", "معدات", "أخرى"])
        self.expense_amount = QLineEdit()
        self.expense_date = QDateEdit()
        self.expense_date.setDate(QDate.currentDate())
        self.expense_description = QLineEdit()
        self.expense_staff = QComboBox()
        
        form_layout.addRow("رقم المصروف (تلقائي):", self.expense_id)
        form_layout.addRow("نوع المصروف:", self.expense_type)
        form_layout.addRow("المبلغ (ريال سعودي):", self.expense_amount)
        form_layout.addRow("التاريخ:", self.expense_date)
        form_layout.addRow("الوصف:", self.expense_description)
        form_layout.addRow("المندوب (اختياري):", self.expense_staff)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # أزرار التحكم
        button_layout = QHBoxLayout()
        
        self.add_expense_btn = QPushButton("إضافة مصروف")
        self.add_expense_btn.setStyleSheet("background-color: #27ae60; color: white;")
        self.add_expense_btn.clicked.connect(self.add_expense)
        
        self.update_expense_btn = QPushButton("تحديث البيانات")
        self.update_expense_btn.setStyleSheet("background-color: #f39c12; color: white;")
        self.update_expense_btn.clicked.connect(self.update_expense)
        
        self.delete_expense_btn = QPushButton("حذف المصروف")
        self.delete_expense_btn.setStyleSheet("background-color: #e74c3c; color: white;")
        self.delete_expense_btn.clicked.connect(self.delete_expense)
        
        self.clear_expense_btn = QPushButton("مسح الحقول")
        self.clear_expense_btn.setStyleSheet("background-color: #95a5a6; color: white;")
        self.clear_expense_btn.clicked.connect(self.clear_expense_fields)
        
        button_layout.addWidget(self.add_expense_btn)
        button_layout.addWidget(self.update_expense_btn)
        button_layout.addWidget(self.delete_expense_btn)
        button_layout.addWidget(self.clear_expense_btn)
        
        layout.addLayout(button_layout)
        
        # جدول عرض المصروفات
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(6)
        self.expenses_table.setHorizontalHeaderLabels([
            "ID", "النوع", "المبلغ", "التاريخ", "الوصف", "المندوب"
        ])
        self.expenses_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.expenses_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.expenses_table.setSelectionMode(QTableWidget.SingleSelection)
        self.expenses_table.cellClicked.connect(self.load_expense_data)
        
        layout.addWidget(self.expenses_table)
    
    def create_reports_tab(self):
        self.reports_tab = QWidget()
        layout = QVBoxLayout()
        self.reports_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("التقارير والإحصائيات")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # خيارات التقرير
        report_options = QGroupBox("خيارات التقرير")
        report_options_layout = QHBoxLayout()
        
        self.report_type = QComboBox()
        self.report_type.addItems([
            "تقرير المندوبين",
            "تقرير العملاء",
            "تقرير الطلبات",
            "تقرير الرواتب",
            "تقرير المصروفات",
            "إحصائية الطلبات حسب الحالة",
            "إحصائية المبيعات الشهرية",
            "إحصائية رواتب المندوبين"
        ])
        
        self.report_start_date = QDateEdit()
        self.report_start_date.setDate(QDate.currentDate().addMonths(-1))
        self.report_end_date = QDateEdit()
        self.report_end_date.setDate(QDate.currentDate())
        
        self.generate_report_btn = QPushButton("إنشاء التقرير")
        self.generate_report_btn.setStyleSheet("background-color: #3498db; color: white;")
        self.generate_report_btn.clicked.connect(self.generate_report)
        
        self.export_report_btn = QPushButton("تصدير إلى Excel")
        self.export_report_btn.setStyleSheet("background-color: #2ecc71; color: white;")
        self.export_report_btn.clicked.connect(self.export_report)
        
        report_options_layout.addWidget(QLabel("نوع التقرير:"))
        report_options_layout.addWidget(self.report_type)
        report_options_layout.addWidget(QLabel("من تاريخ:"))
        report_options_layout.addWidget(self.report_start_date)
        report_options_layout.addWidget(QLabel("إلى تاريخ:"))
        report_options_layout.addWidget(self.report_end_date)
        report_options_layout.addWidget(self.generate_report_btn)
        report_options_layout.addWidget(self.export_report_btn)
        
        report_options.setLayout(report_options_layout)
        layout.addWidget(report_options)
        
        # جدول عرض التقرير
        self.report_table = QTableWidget()
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.report_table)
        
        # ملخص التقرير
        self.report_summary = QLabel()
        self.report_summary.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.report_summary)
    
    def create_settings_tab(self):
        self.settings_tab = QWidget()
        layout = QVBoxLayout()
        self.settings_tab.setLayout(layout)
        
        # عنوان التبويب
        title = QLabel("إعدادات النظام")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)
        
        # إعدادات الشركة
        company_settings = QGroupBox("إعدادات الشركة")
        company_layout = QFormLayout()
        
        self.company_name = QLineEdit("")
        self.company_address = QLineEdit()
        self.company_phone = QLineEdit()
        self.company_email = QLineEdit()
        self.company_logo = QLineEdit()
        self.company_logo.setReadOnly(True)
        
        browse_logo_btn = QPushButton("استعراض")
        browse_logo_btn.clicked.connect(self.browse_logo)
        
        logo_layout = QHBoxLayout()
        logo_layout.addWidget(self.company_logo)
        logo_layout.addWidget(browse_logo_btn)
        
        company_layout.addRow("اسم الشركة:", self.company_name)
        company_layout.addRow("عنوان الشركة:", self.company_address)
        company_layout.addRow("هاتف الشركة:", self.company_phone)
        company_layout.addRow("بريد الشركة:", self.company_email)
        company_layout.addRow("شعار الشركة:", logo_layout)
        
        company_settings.setLayout(company_layout)
        layout.addWidget(company_settings)
        
        # إعدادات النظام
        system_settings = QGroupBox("إعدادات النظام")
        system_layout = QFormLayout()
        
        self.currency = QLineEdit("ريال سعودي")
        self.currency.setReadOnly(True)
        self.default_delivery_fee = QLineEdit("15")
        self.default_salary = QLineEdit("3000")
        self.backup_path = QLineEdit()
        self.backup_path.setReadOnly(True)
        
        browse_backup_btn = QPushButton("استعراض")
        browse_backup_btn.clicked.connect(self.browse_backup_path)
        
        backup_layout = QHBoxLayout()
        backup_layout.addWidget(self.backup_path)
        backup_layout.addWidget(browse_backup_btn)
        
        system_layout.addRow("العملة:", self.currency)
        system_layout.addRow("رسوم التوصيل الافتراضية:", self.default_delivery_fee)
        system_layout.addRow("الراتب الافتراضي:", self.default_salary)
        system_layout.addRow("مسار النسخ الاحتياطي:", backup_layout)
        
        system_settings.setLayout(system_layout)
        layout.addWidget(system_settings)
        
        # أزرار الحفظ
        save_buttons = QHBoxLayout()
        
        save_settings_btn = QPushButton("حفظ الإعدادات")
        save_settings_btn.setStyleSheet("background-color: #3498db; color: white;")
        save_settings_btn.clicked.connect(self.save_settings)
        
        backup_now_btn = QPushButton("إنشاء نسخة احتياطية الآن")
        backup_now_btn.setStyleSheet("background-color: #2ecc71; color: white;")
        backup_now_btn.clicked.connect(self.create_backup)
        
        restore_backup_btn = QPushButton("استعادة نسخة احتياطية")
        restore_backup_btn.setStyleSheet("background-color: #f39c12; color: white;")
        restore_backup_btn.clicked.connect(self.restore_backup)
        
        save_buttons.addWidget(save_settings_btn)
        save_buttons.addWidget(backup_now_btn)
        save_buttons.addWidget(restore_backup_btn)
        
        layout.addLayout(save_buttons)
    def create_help_tab(self):
        self.help_tab = QWidget()
        layout = QVBoxLayout()
        self.help_tab.setLayout(layout)

        # خلفية التبويب بالكامل
        self.help_tab.setStyleSheet("""
            background-color: #f0f4f7;
        """)

        # إطار خارجي جميل
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-radius: 12px;
                border: 2px solid #0078d7;
                padding: 20px;
            }
        """)
        frame_layout = QVBoxLayout()
        frame.setLayout(frame_layout)

        # العنوان بتنسيق أجمل
        title = QLabel("💻 برمجة وتطوير بواسطة مهندس البرمجيات هشام عباس")
        title.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #0078d7;
            }
        """)
        title.setAlignment(Qt.AlignCenter)
        frame_layout.addWidget(title)

        # رقم الواتساب
        whatsapp = QLabel("📱 واتساب: 00201210299785")
        whatsapp.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: #333333;
            }
        """)
        whatsapp.setAlignment(Qt.AlignCenter)
        frame_layout.addWidget(whatsapp)

        # إضافة الإطار للتخطيط العام
        layout.addWidget(frame)

        
         
    
    def load_data(self):
        # تحميل بيانات المندوبين
        self.load_delivery_staff()
        
        # تحميل بيانات العملاء
        self.load_customers()
        
        # تحميل بيانات الطلبات
        self.load_orders()
        
        # تحميل بيانات الرواتب
        self.load_salaries()
        
        # تحميل بيانات المصروفات
        self.load_expenses()
    
    def load_delivery_staff(self):
        self.cursor.execute("SELECT id, name, phone, vehicle_type, vehicle_number, hire_date, salary, status, email, address FROM delivery_staff")
        staff = self.cursor.fetchall()
        
        self.staff_table.setRowCount(len(staff))
        for row_idx, row_data in enumerate(staff):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.staff_table.setItem(row_idx, col_idx, item)
        
        # تحديث القوائم المنسدلة التي تعتمد على المندوبين
        self.update_staff_comboboxes()
    
    def load_customers(self):
        self.cursor.execute("SELECT id, name, phone, email, address, registration_date, notes FROM customers")
        customers = self.cursor.fetchall()
        
        self.customers_table.setRowCount(len(customers))
        for row_idx, row_data in enumerate(customers):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.customers_table.setItem(row_idx, col_idx, item)
        
        # تحديث القوائم المنسدلة التي تعتمد على العملاء
        self.update_customer_comboboxes()
    
    def load_orders(self):
        self.cursor.execute("""
        SELECT o.id, c.name, d.name, o.order_date, o.status, o.price, o.delivery_fee, 
               o.payment_method, o.payment_status, o.notes
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.id
        LEFT JOIN delivery_staff d ON o.delivery_staff_id = d.id
        ORDER BY o.order_date DESC
        """)
        orders = self.cursor.fetchall()
        
        self.orders_table.setRowCount(len(orders))
        for row_idx, row_data in enumerate(orders):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.orders_table.setItem(row_idx, col_idx, item)
    
    def load_salaries(self):
        self.cursor.execute("""
        SELECT s.id, d.name, s.month, s.year, s.base_salary, s.bonuses, s.deductions, s.total, s.status
        FROM salaries s
        JOIN delivery_staff d ON s.staff_id = d.id
        ORDER BY s.year DESC, s.month DESC
        """)
        salaries = self.cursor.fetchall()
        
        self.salaries_table.setRowCount(len(salaries))
        for row_idx, row_data in enumerate(salaries):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.salaries_table.setItem(row_idx, col_idx, item)
    
    def load_expenses(self):
        self.cursor.execute("""
        SELECT e.id, e.type, e.amount, e.date, e.description, 
               CASE WHEN d.name IS NULL THEN '--' ELSE d.name END
        FROM expenses e
        LEFT JOIN delivery_staff d ON e.staff_id = d.id
        ORDER BY e.date DESC
        """)
        expenses = self.cursor.fetchall()
        
        self.expenses_table.setRowCount(len(expenses))
        for row_idx, row_data in enumerate(expenses):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.expenses_table.setItem(row_idx, col_idx, item)
    
    def update_staff_comboboxes(self):
        # تحديث القوائم المنسدلة للمندوبين في جميع الأماكن
        self.cursor.execute("SELECT id, name FROM delivery_staff ORDER BY name")
        staff = self.cursor.fetchall()
        
        # تحديث قائمة المندوبين في تبويب الطلبات
        self.order_delivery_staff.clear()
        self.order_delivery_staff.addItem("-- اختر مندوب --", 0)
        for staff_id, staff_name in staff:
            self.order_delivery_staff.addItem(staff_name, staff_id)
        
        # تحديث قائمة المندوبين في تبويب الرواتب
        self.salary_staff.clear()
        for staff_id, staff_name in staff:
            self.salary_staff.addItem(staff_name, staff_id)
        
        # تحديث قائمة المندوبين في تبويب المصروفات
        self.expense_staff.clear()
        self.expense_staff.addItem("-- لا ينطبق --", 0)
        for staff_id, staff_name in staff:
            self.expense_staff.addItem(staff_name, staff_id)
    
    def update_customer_comboboxes(self):
        # تحديث القوائم المنسدلة للعملاء
        self.cursor.execute("SELECT id, name FROM customers ORDER BY name")
        customers = self.cursor.fetchall()
        
        self.order_customer.clear()
        for customer_id, customer_name in customers:
            self.order_customer.addItem(customer_name, customer_id)
    
    def add_delivery_staff(self):
        name = self.staff_name.text().strip()
        phone = self.staff_phone.text().strip()
        email = self.staff_email.text().strip()
        address = self.staff_address.text().strip()
        vehicle_type = self.staff_vehicle_type.currentText()
        vehicle_number = self.staff_vehicle_number.text().strip()
        hire_date = self.staff_hire_date.date().toString("yyyy-MM-dd")
        salary = self.staff_salary.text().strip()
        status = self.staff_status.currentText()
        notes = self.staff_notes.text().strip()
        
        if not name or not phone or not vehicle_number or not salary:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            salary = float(salary)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيمة رقمية للراتب!")
            return
        
        self.cursor.execute("""
        INSERT INTO delivery_staff 
        (name, phone, email, address, vehicle_type, vehicle_number, hire_date, salary, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, phone, email, address, vehicle_type, vehicle_number, hire_date, salary, status, notes))
        
        self.conn.commit()
        self.load_delivery_staff()
        self.clear_staff_fields()
        QMessageBox.information(self, "نجاح", "تمت إضافة المندوب بنجاح!")
    
    def update_delivery_staff(self):
        staff_id = self.staff_id.text().strip()
        if not staff_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار مندوب لتحديث بياناته!")
            return
        
        name = self.staff_name.text().strip()
        phone = self.staff_phone.text().strip()
        email = self.staff_email.text().strip()
        address = self.staff_address.text().strip()
        vehicle_type = self.staff_vehicle_type.currentText()
        vehicle_number = self.staff_vehicle_number.text().strip()
        hire_date = self.staff_hire_date.date().toString("yyyy-MM-dd")
        salary = self.staff_salary.text().strip()
        status = self.staff_status.currentText()
        notes = self.staff_notes.text().strip()
        
        if not name or not phone or not vehicle_number or not salary:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            salary = float(salary)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيمة رقمية للراتب!")
            return
        
        self.cursor.execute("""
        UPDATE delivery_staff 
        SET name=?, phone=?, email=?, address=?, vehicle_type=?, vehicle_number=?, 
            hire_date=?, salary=?, status=?, notes=?
        WHERE id=?
        """, (name, phone, email, address, vehicle_type, vehicle_number, hire_date, salary, status, notes, staff_id))
        
        self.conn.commit()
        self.load_delivery_staff()
        QMessageBox.information(self, "نجاح", "تم تحديث بيانات المندوب بنجاح!")
    
    def delete_delivery_staff(self):
        staff_id = self.staff_id.text().strip()
        if not staff_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار مندوب لحذفه!")
            return
        
        reply = QMessageBox.question(self, "تأكيد", "هل أنت متأكد من حذف هذا المندوب؟", 
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            # التحقق من وجود طلبات مرتبطة بهذا المندوب
            self.cursor.execute("SELECT COUNT(*) FROM orders WHERE delivery_staff_id=?", (staff_id,))
            order_count = self.cursor.fetchone()[0]
            
            if order_count > 0:
                QMessageBox.warning(self, "تحذير", "لا يمكن حذف هذا المندوب لأنه مرتبط بطلبات!")
                return
            
            self.cursor.execute("DELETE FROM delivery_staff WHERE id=?", (staff_id,))
            self.conn.commit()
            self.load_delivery_staff()
            self.clear_staff_fields()
            QMessageBox.information(self, "نجاح", "تم حذف المندوب بنجاح!")
    
    def load_staff_data(self, row):
        staff_id = self.staff_table.item(row, 0).text()
        
        self.cursor.execute("SELECT * FROM delivery_staff WHERE id=?", (staff_id,))
        staff_data = self.cursor.fetchone()
        
        if staff_data:
            self.staff_id.setText(str(staff_data[0]))
            self.staff_name.setText(staff_data[1])
            self.staff_phone.setText(staff_data[2])
            self.staff_email.setText(staff_data[3] if staff_data[3] else "")
            self.staff_address.setText(staff_data[4] if staff_data[4] else "")
            
            index = self.staff_vehicle_type.findText(staff_data[5])
            if index >= 0:
                self.staff_vehicle_type.setCurrentIndex(index)
                
            self.staff_vehicle_number.setText(staff_data[6])
            
            hire_date = QDate.fromString(staff_data[7], "yyyy-MM-dd")
            self.staff_hire_date.setDate(hire_date)
            
            self.staff_salary.setText(str(staff_data[8]))
            
            index = self.staff_status.findText(staff_data[9])
            if index >= 0:
                self.staff_status.setCurrentIndex(index)
                
            self.staff_notes.setText(staff_data[10] if staff_data[10] else "")
    
    def clear_staff_fields(self):
        self.staff_id.clear()
        self.staff_name.clear()
        self.staff_phone.clear()
        self.staff_email.clear()
        self.staff_address.clear()
        self.staff_vehicle_type.setCurrentIndex(0)
        self.staff_vehicle_number.clear()
        self.staff_hire_date.setDate(QDate.currentDate())
        self.staff_salary.clear()
        self.staff_status.setCurrentIndex(0)
        self.staff_notes.clear()
    
    def add_customer(self):
        name = self.customer_name.text().strip()
        phone = self.customer_phone.text().strip()
        email = self.customer_email.text().strip()
        address = self.customer_address.text().strip()
        reg_date = self.customer_reg_date.date().toString("yyyy-MM-dd")
        notes = self.customer_notes.text().strip()
        
        if not name or not phone or not address:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        self.cursor.execute("""
        INSERT INTO customers 
        (name, phone, email, address, registration_date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (name, phone, email, address, reg_date, notes))
        
        self.conn.commit()
        self.load_customers()
        self.clear_customer_fields()
        QMessageBox.information(self, "نجاح", "تمت إضافة العميل بنجاح!")
    
    def update_customer(self):
        customer_id = self.customer_id.text().strip()
        if not customer_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار عميل لتحديث بياناته!")
            return
        
        name = self.customer_name.text().strip()
        phone = self.customer_phone.text().strip()
        email = self.customer_email.text().strip()
        address = self.customer_address.text().strip()
        reg_date = self.customer_reg_date.date().toString("yyyy-MM-dd")
        notes = self.customer_notes.text().strip()
        
        if not name or not phone or not address:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        self.cursor.execute("""
        UPDATE customers 
        SET name=?, phone=?, email=?, address=?, registration_date=?, notes=?
        WHERE id=?
        """, (name, phone, email, address, reg_date, notes, customer_id))
        
        self.conn.commit()
        self.load_customers()
        QMessageBox.information(self, "نجاح", "تم تحديث بيانات العميل بنجاح!")
    
    def delete_customer(self):
        customer_id = self.customer_id.text().strip()
        if not customer_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار عميل لحذفه!")
            return
        
        reply = QMessageBox.question(self, "تأكيد", "هل أنت متأكد من حذف هذا العميل؟", 
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            # التحقق من وجود طلبات مرتبطة بهذا العميل
            self.cursor.execute("SELECT COUNT(*) FROM orders WHERE customer_id=?", (customer_id,))
            order_count = self.cursor.fetchone()[0]
            
            if order_count > 0:
                QMessageBox.warning(self, "تحذير", "لا يمكن حذف هذا العميل لأنه مرتبط بطلبات!")
                return
            
            self.cursor.execute("DELETE FROM customers WHERE id=?", (customer_id,))
            self.conn.commit()
            self.load_customers()
            self.clear_customer_fields()
            QMessageBox.information(self, "نجاح", "تم حذف العميل بنجاح!")
    
    def load_customer_data(self, row):
        customer_id = self.customers_table.item(row, 0).text()
        
        self.cursor.execute("SELECT * FROM customers WHERE id=?", (customer_id,))
        customer_data = self.cursor.fetchone()
        
        if customer_data:
            self.customer_id.setText(str(customer_data[0]))
            self.customer_name.setText(customer_data[1])
            self.customer_phone.setText(customer_data[2])
            self.customer_email.setText(customer_data[3] if customer_data[3] else "")
            self.customer_address.setText(customer_data[4])
            
            reg_date = QDate.fromString(customer_data[5], "yyyy-MM-dd")
            self.customer_reg_date.setDate(reg_date)
            
            self.customer_notes.setText(customer_data[6] if customer_data[6] else "")
    
    def clear_customer_fields(self):
        self.customer_id.clear()
        self.customer_name.clear()
        self.customer_phone.clear()
        self.customer_email.clear()
        self.customer_address.clear()
        self.customer_reg_date.setDate(QDate.currentDate())
        self.customer_notes.clear()
    
    def add_order(self):
        customer_id = self.order_customer.currentData()
        delivery_staff_id = self.order_delivery_staff.currentData()
        if delivery_staff_id == 0:
            delivery_staff_id = None
        
        order_date = self.order_date.date().toString("yyyy-MM-dd")
        delivery_date = self.order_delivery_date.date().toString("yyyy-MM-dd")
        pickup_address = self.order_pickup_address.text().strip()
        delivery_address = self.order_delivery_address.text().strip()
        items_description = self.order_items.text().strip()
        weight = self.order_weight.text().strip()
        price = self.order_price.text().strip()
        delivery_fee = self.order_delivery_fee.text().strip()
        status = self.order_status.currentText()
        payment_method = self.order_payment_method.currentText()
        payment_status = self.order_payment_status.currentText()
        notes = self.order_notes.text().strip()
        
        if not customer_id or not pickup_address or not delivery_address or not items_description or not price or not delivery_fee:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            price = float(price)
            delivery_fee = float(delivery_fee)
            weight = float(weight) if weight else 0.0
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيم رقمية للسعر ورسوم التوصيل والوزن!")
            return
        
        self.cursor.execute("""
        INSERT INTO orders 
        (customer_id, delivery_staff_id, order_date, delivery_date, pickup_address, 
         delivery_address, items_description, weight, price, delivery_fee, 
         status, payment_method, payment_status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (customer_id, delivery_staff_id, order_date, delivery_date, pickup_address, 
              delivery_address, items_description, weight, price, delivery_fee, 
              status, payment_method, payment_status, notes))
        
        self.conn.commit()
        self.load_orders()
        self.clear_order_fields()
        QMessageBox.information(self, "نجاح", "تمت إضافة الطلب بنجاح!")
    
    def update_order(self):
        order_id = self.order_id.text().strip()
        if not order_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار طلب لتحديث بياناته!")
            return
        
        customer_id = self.order_customer.currentData()
        delivery_staff_id = self.order_delivery_staff.currentData()
        if delivery_staff_id == 0:
            delivery_staff_id = None
        
        order_date = self.order_date.date().toString("yyyy-MM-dd")
        delivery_date = self.order_delivery_date.date().toString("yyyy-MM-dd")
        pickup_address = self.order_pickup_address.text().strip()
        delivery_address = self.order_delivery_address.text().strip()
        items_description = self.order_items.text().strip()
        weight = self.order_weight.text().strip()
        price = self.order_price.text().strip()
        delivery_fee = self.order_delivery_fee.text().strip()
        status = self.order_status.currentText()
        payment_method = self.order_payment_method.currentText()
        payment_status = self.order_payment_status.currentText()
        notes = self.order_notes.text().strip()
        
        if not customer_id or not pickup_address or not delivery_address or not items_description or not price or not delivery_fee:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            price = float(price)
            delivery_fee = float(delivery_fee)
            weight = float(weight) if weight else 0.0
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيم رقمية للسعر ورسوم التوصيل والوزن!")
            return
        
        self.cursor.execute("""
        UPDATE orders 
        SET customer_id=?, delivery_staff_id=?, order_date=?, delivery_date=?, 
            pickup_address=?, delivery_address=?, items_description=?, weight=?, 
            price=?, delivery_fee=?, status=?, payment_method=?, payment_status=?, notes=?
        WHERE id=?
        """, (customer_id, delivery_staff_id, order_date, delivery_date, 
              pickup_address, delivery_address, items_description, weight, 
              price, delivery_fee, status, payment_method, payment_status, notes, order_id))
        
        self.conn.commit()
        self.load_orders()
        QMessageBox.information(self, "نجاح", "تم تحديث بيانات الطلب بنجاح!")
    
    def delete_order(self):
        order_id = self.order_id.text().strip()
        if not order_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار طلب لحذفه!")
            return
        
        reply = QMessageBox.question(self, "تأكيد", "هل أنت متأكد من حذف هذا الطلب؟", 
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM orders WHERE id=?", (order_id,))
            self.conn.commit()
            self.load_orders()
            self.clear_order_fields()
            QMessageBox.information(self, "نجاح", "تم حذف الطلب بنجاح!")
    
    def load_order_data(self, row):
        order_id = self.orders_table.item(row, 0).text()
        
        self.cursor.execute("SELECT * FROM orders WHERE id=?", (order_id,))
        order_data = self.cursor.fetchone()
        
        if order_data:
            self.order_id.setText(str(order_data[0]))
            
            index = self.order_customer.findData(order_data[1])
            if index >= 0:
                self.order_customer.setCurrentIndex(index)
            
            if order_data[2]:
                index = self.order_delivery_staff.findData(order_data[2])
                if index >= 0:
                    self.order_delivery_staff.setCurrentIndex(index)
            else:
                self.order_delivery_staff.setCurrentIndex(0)
            
            order_date = QDate.fromString(order_data[3], "yyyy-MM-dd")
            self.order_date.setDate(order_date)
            
            delivery_date = QDate.fromString(order_data[4], "yyyy-MM-dd") if order_data[4] else QDate.currentDate()
            self.order_delivery_date.setDate(delivery_date)
            
            self.order_pickup_address.setText(order_data[5])
            self.order_delivery_address.setText(order_data[6])
            self.order_items.setText(order_data[7])
            self.order_weight.setText(str(order_data[8]) if order_data[8] else "")
            self.order_price.setText(str(order_data[9]))
            self.order_delivery_fee.setText(str(order_data[10]))
            
            index = self.order_status.findText(order_data[11])
            if index >= 0:
                self.order_status.setCurrentIndex(index)
            
            index = self.order_payment_method.findText(order_data[12])
            if index >= 0:
                self.order_payment_method.setCurrentIndex(index)
            
            index = self.order_payment_status.findText(order_data[13])
            if index >= 0:
                self.order_payment_status.setCurrentIndex(index)
            
            self.order_notes.setText(order_data[14] if order_data[14] else "")
    
    def clear_order_fields(self):
        self.order_id.clear()
        self.order_customer.setCurrentIndex(0)
        self.order_delivery_staff.setCurrentIndex(0)
        self.order_date.setDate(QDate.currentDate())
        self.order_delivery_date.setDate(QDate.currentDate())
        self.order_pickup_address.clear()
        self.order_delivery_address.clear()
        self.order_items.clear()
        self.order_weight.clear()
        self.order_price.clear()
        self.order_delivery_fee.clear()
        self.order_status.setCurrentIndex(0)
        self.order_payment_method.setCurrentIndex(0)
        self.order_payment_status.setCurrentIndex(0)
        self.order_notes.clear()
    
    def add_salary(self):
        staff_id = self.salary_staff.currentData()
        month = self.salary_month.currentIndex() + 1
        year = self.salary_year.text().strip()
        base_salary = self.salary_base.text().strip()
        bonuses = self.salary_bonuses.text().strip()
        deductions = self.salary_deductions.text().strip()
        total = self.salary_total.text().strip()
        payment_date = self.salary_payment_date.date().toString("yyyy-MM-dd")
        status = self.salary_status.currentText()
        notes = self.salary_notes.text().strip()
        
        if not staff_id or not year or not base_salary or not total:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            base_salary = float(base_salary)
            bonuses = float(bonuses) if bonuses else 0.0
            deductions = float(deductions) if deductions else 0.0
            total = float(total)
            year = int(year)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيم رقمية صحيحة!")
            return
        
        # التحقق من عدم تكرار الراتب لنفس المندوب لنفس الشهر والسنة
        self.cursor.execute("""
        SELECT COUNT(*) FROM salaries 
        WHERE staff_id=? AND month=? AND year=?
        """, (staff_id, month, year))
        
        if self.cursor.fetchone()[0] > 0:
            QMessageBox.warning(self, "تحذير", "تم تسجيل راتب لهذا المندوب لهذا الشهر من قبل!")
            return
        
        self.cursor.execute("""
        INSERT INTO salaries 
        (staff_id, month, year, base_salary, bonuses, deductions, total, payment_date, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (staff_id, month, year, base_salary, bonuses, deductions, total, payment_date, status, notes))
        
        self.conn.commit()
        self.load_salaries()
        self.clear_salary_fields()
        QMessageBox.information(self, "نجاح", "تمت إضافة الراتب بنجاح!")
    
    def update_salary(self):
        salary_id = self.salary_id.text().strip()
        if not salary_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار راتب لتحديث بياناته!")
            return
        
        staff_id = self.salary_staff.currentData()
        month = self.salary_month.currentIndex() + 1
        year = self.salary_year.text().strip()
        base_salary = self.salary_base.text().strip()
        bonuses = self.salary_bonuses.text().strip()
        deductions = self.salary_deductions.text().strip()
        total = self.salary_total.text().strip()
        payment_date = self.salary_payment_date.date().toString("yyyy-MM-dd")
        status = self.salary_status.currentText()
        notes = self.salary_notes.text().strip()
        
        if not staff_id or not year or not base_salary or not total:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            base_salary = float(base_salary)
            bonuses = float(bonuses) if bonuses else 0.0
            deductions = float(deductions) if deductions else 0.0
            total = float(total)
            year = int(year)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيم رقمية صحيحة!")
            return
        
        self.cursor.execute("""
        UPDATE salaries 
        SET staff_id=?, month=?, year=?, base_salary=?, bonuses=?, deductions=?, 
            total=?, payment_date=?, status=?, notes=?
        WHERE id=?
        """, (staff_id, month, year, base_salary, bonuses, deductions, 
              total, payment_date, status, notes, salary_id))
        
        self.conn.commit()
        self.load_salaries()
        QMessageBox.information(self, "نجاح", "تم تحديث بيانات الراتب بنجاح!")
    
    def delete_salary(self):
        salary_id = self.salary_id.text().strip()
        if not salary_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار راتب لحذفه!")
            return
        
        reply = QMessageBox.question(self, "تأكيد", "هل أنت متأكد من حذف هذا الراتب؟", 
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM salaries WHERE id=?", (salary_id,))
            self.conn.commit()
            self.load_salaries()
            self.clear_salary_fields()
            QMessageBox.information(self, "نجاح", "تم حذف الراتب بنجاح!")
    
    def calculate_salary(self):
        staff_id = self.salary_staff.currentData()
        month = self.salary_month.currentIndex() + 1
        year = self.salary_year.text().strip()
        
        if not staff_id or not year:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار مندوب وإدخال السنة!")
            return
        
        try:
            year = int(year)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال سنة صحيحة!")
            return
        
        # الحصول على الراتب الأساسي للمندوب
        self.cursor.execute("SELECT salary FROM delivery_staff WHERE id=?", (staff_id,))
        result = self.cursor.fetchone()
        
        if not result:
            QMessageBox.warning(self, "تحذير", "لم يتم العثور على بيانات المندوب!")
            return
        
        base_salary = float(result[0])
        
        # حساب عدد الطلبات التي قام بها المندوب خلال الشهر المحدد
        self.cursor.execute("""
        SELECT COUNT(*), SUM(delivery_fee) 
        FROM orders 
        WHERE delivery_staff_id=? 
        AND strftime('%m', order_date)=? 
        AND strftime('%Y', order_date)=?
        """, (staff_id, f"{month:02d}", str(year)))
        
        result = self.cursor.fetchone()
        orders_count = result[0] if result[0] else 0
        total_delivery_fees = result[1] if result[1] else 0.0
        
        # حساب المكافآت (10% من رسوم التوصيل)
        bonuses = total_delivery_fees * 0.1
        
        # حساب المصروفات الخاصة بالمندوب لهذا الشهر
        self.cursor.execute("""
        SELECT SUM(amount) 
        FROM expenses 
        WHERE staff_id=? 
        AND strftime('%m', date)=? 
        AND strftime('%Y', date)=?
        """, (staff_id, f"{month:02d}", str(year)))
        
        result = self.cursor.fetchone()
        expenses = result[0] if result[0] else 0.0
        
        # حساب الإجمالي
        total = base_salary + bonuses - expenses
        
        # تعبئة الحقول
        self.salary_base.setText(str(base_salary))
        self.salary_bonuses.setText(str(round(bonuses, 2)))
        self.salary_deductions.setText(str(expenses))
        self.salary_total.setText(str(round(total, 2)))
        
        QMessageBox.information(self, "نجاح", f"تم حساب الراتب لـ {orders_count} طلب بإجمالي رسوم توصيل {total_delivery_fees} ريال")
    
    def load_salary_data(self, row):
        salary_id = self.salaries_table.item(row, 0).text()
        
        self.cursor.execute("SELECT * FROM salaries WHERE id=?", (salary_id,))
        salary_data = self.cursor.fetchone()
        
        if salary_data:
            self.salary_id.setText(str(salary_data[0]))
            
            index = self.salary_staff.findData(salary_data[1])
            if index >= 0:
                self.salary_staff.setCurrentIndex(index)
            
            self.salary_month.setCurrentIndex(salary_data[2] - 1)
            self.salary_year.setText(str(salary_data[3]))
            self.salary_base.setText(str(salary_data[4]))
            self.salary_bonuses.setText(str(salary_data[5]))
            self.salary_deductions.setText(str(salary_data[6]))
            self.salary_total.setText(str(salary_data[7]))
            
            payment_date = QDate.fromString(salary_data[8], "yyyy-MM-dd") if salary_data[8] else QDate.currentDate()
            self.salary_payment_date.setDate(payment_date)
            
            index = self.salary_status.findText(salary_data[9])
            if index >= 0:
                self.salary_status.setCurrentIndex(index)
            
            self.salary_notes.setText(salary_data[10] if salary_data[10] else "")
    
    def clear_salary_fields(self):
        self.salary_id.clear()
        self.salary_staff.setCurrentIndex(0)
        self.salary_month.setCurrentIndex(QDate.currentDate().month() - 1)
        self.salary_year.setText(str(QDate.currentDate().year()))
        self.salary_base.clear()
        self.salary_bonuses.setText("0")
        self.salary_deductions.setText("0")
        self.salary_total.clear()
        self.salary_payment_date.setDate(QDate.currentDate())
        self.salary_status.setCurrentIndex(0)
        self.salary_notes.clear()
    
    def add_expense(self):
        expense_type = self.expense_type.currentText()
        amount = self.expense_amount.text().strip()
        date = self.expense_date.date().toString("yyyy-MM-dd")
        description = self.expense_description.text().strip()
        staff_id = self.expense_staff.currentData()
        if staff_id == 0:
            staff_id = None
        
        if not amount or not expense_type:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            amount = float(amount)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيمة رقمية للمبلغ!")
            return
        
        self.cursor.execute("""
        INSERT INTO expenses 
        (type, amount, date, description, staff_id)
        VALUES (?, ?, ?, ?, ?)
        """, (expense_type, amount, date, description, staff_id))
        
        self.conn.commit()
        self.load_expenses()
        self.clear_expense_fields()
        QMessageBox.information(self, "نجاح", "تمت إضافة المصروف بنجاح!")
    
    def update_expense(self):
        expense_id = self.expense_id.text().strip()
        if not expense_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار مصروف لتحديث بياناته!")
            return
        
        expense_type = self.expense_type.currentText()
        amount = self.expense_amount.text().strip()
        date = self.expense_date.date().toString("yyyy-MM-dd")
        description = self.expense_description.text().strip()
        staff_id = self.expense_staff.currentData()
        if staff_id == 0:
            staff_id = None
        
        if not amount or not expense_type:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال جميع الحقول المطلوبة!")
            return
        
        try:
            amount = float(amount)
        except ValueError:
            QMessageBox.warning(self, "تحذير", "الرجاء إدخال قيمة رقمية للمبلغ!")
            return
        
        self.cursor.execute("""
        UPDATE expenses 
        SET type=?, amount=?, date=?, description=?, staff_id=?
        WHERE id=?
        """, (expense_type, amount, date, description, staff_id, expense_id))
        
        self.conn.commit()
        self.load_expenses()
        QMessageBox.information(self, "نجاح", "تم تحديث بيانات المصروف بنجاح!")
    
    def delete_expense(self):
        expense_id = self.expense_id.text().strip()
        if not expense_id:
            QMessageBox.warning(self, "تحذير", "الرجاء اختيار مصروف لحذفه!")
            return
        
        reply = QMessageBox.question(self, "تأكيد", "هل أنت متأكد من حذف هذا المصروف؟", 
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
            self.conn.commit()
            self.load_expenses()
            self.clear_expense_fields()
            QMessageBox.information(self, "نجاح", "تم حذف المصروف بنجاح!")
    
    def load_expense_data(self, row):
        expense_id = self.expenses_table.item(row, 0).text()
        
        self.cursor.execute("SELECT * FROM expenses WHERE id=?", (expense_id,))
        expense_data = self.cursor.fetchone()
        
        if expense_data:
            self.expense_id.setText(str(expense_data[0]))
            
            index = self.expense_type.findText(expense_data[1])
            if index >= 0:
                self.expense_type.setCurrentIndex(index)
            
            self.expense_amount.setText(str(expense_data[2]))
            
            expense_date = QDate.fromString(expense_data[3], "yyyy-MM-dd")
            self.expense_date.setDate(expense_date)
            
            self.expense_description.setText(expense_data[4] if expense_data[4] else "")
            
            if expense_data[5]:
                index = self.expense_staff.findData(expense_data[5])
                if index >= 0:
                    self.expense_staff.setCurrentIndex(index)
            else:
                self.expense_staff.setCurrentIndex(0)
    
    def clear_expense_fields(self):
        self.expense_id.clear()
        self.expense_type.setCurrentIndex(0)
        self.expense_amount.clear()
        self.expense_date.setDate(QDate.currentDate())
        self.expense_description.clear()
        self.expense_staff.setCurrentIndex(0)
    
    def generate_report(self):
        report_type = self.report_type.currentText()
        start_date = self.report_start_date.date().toString("yyyy-MM-dd")
        end_date = self.report_end_date.date().toString("yyyy-MM-dd")
        
        if report_type == "تقرير المندوبين":
            self.generate_delivery_staff_report()
        elif report_type == "تقرير العملاء":
            self.generate_customers_report()
        elif report_type == "تقرير الطلبات":
            self.generate_orders_report(start_date, end_date)
        elif report_type == "تقرير الرواتب":
            self.generate_salaries_report(start_date, end_date)
        elif report_type == "تقرير المصروفات":
            self.generate_expenses_report(start_date, end_date)
        elif report_type == "إحصائية الطلبات حسب الحالة":
            self.generate_orders_by_status_report()
        elif report_type == "إحصائية المبيعات الشهرية":
            self.generate_monthly_sales_report()
        elif report_type == "إحصائية رواتب المندوبين":
            self.generate_staff_salaries_report()
    
    def generate_delivery_staff_report(self):
        self.cursor.execute("""
        SELECT id, name, phone, vehicle_type, vehicle_number, hire_date, salary, status
        FROM delivery_staff
        ORDER BY name
        """)
        staff = self.cursor.fetchall()
        
        self.report_table.setColumnCount(8)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "الاسم", "الهاتف", "نوع المركبة", "رقم المركبة", "تاريخ التعيين", "الراتب", "الحالة"
        ])
        
        self.report_table.setRowCount(len(staff))
        for row_idx, row_data in enumerate(staff):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        self.report_summary.setText(f"إجمالي المندوبين: {len(staff)}")
    
    def generate_customers_report(self):
        self.cursor.execute("""
        SELECT id, name, phone, email, address, registration_date
        FROM customers
        ORDER BY name
        """)
        customers = self.cursor.fetchall()
        
        self.report_table.setColumnCount(6)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "الاسم", "الهاتف", "البريد الإلكتروني", "العنوان", "تاريخ التسجيل"
        ])
        
        self.report_table.setRowCount(len(customers))
        for row_idx, row_data in enumerate(customers):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        self.report_summary.setText(f"إجمالي العملاء: {len(customers)}")
    
    def generate_orders_report(self, start_date, end_date):
        self.cursor.execute("""
        SELECT o.id, c.name, d.name, o.order_date, o.delivery_date, 
               o.price, o.delivery_fee, o.status, o.payment_status
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.id
        LEFT JOIN delivery_staff d ON o.delivery_staff_id = d.id
        WHERE o.order_date BETWEEN ? AND ?
        ORDER BY o.order_date DESC
        """, (start_date, end_date))
        
        orders = self.cursor.fetchall()
        
        self.report_table.setColumnCount(9)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "العميل", "مندوب التوصيل", "تاريخ الطلب", "تاريخ التوصيل", 
            "سعر الطلب", "رسوم التوصيل", "حالة الطلب", "حالة الدفع"
        ])
        
        self.report_table.setRowCount(len(orders))
        for row_idx, row_data in enumerate(orders):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        # حساب الإجماليات
        self.cursor.execute("""
        SELECT SUM(price), SUM(delivery_fee), COUNT(*)
        FROM orders
        WHERE order_date BETWEEN ? AND ?
        """, (start_date, end_date))
        
        total_price, total_delivery, total_orders = self.cursor.fetchone()
        
        summary = f"إجمالي الطلبات: {total_orders or 0} | "
        summary += f"إجمالي سعر الطلبات: {total_price or 0} ريال | "
        summary += f"إجمالي رسوم التوصيل: {total_delivery or 0} ريال"
        
        self.report_summary.setText(summary)
    
    def generate_salaries_report(self, start_date, end_date):
        self.cursor.execute("""
        SELECT s.id, d.name, s.month, s.year, s.base_salary, s.bonuses, 
               s.deductions, s.total, s.payment_date, s.status
        FROM salaries s
        JOIN delivery_staff d ON s.staff_id = d.id
        WHERE (s.payment_date BETWEEN ? AND ?) OR (s.payment_date IS NULL AND s.year || '-' || s.month BETWEEN ? AND ?)
        ORDER BY s.year DESC, s.month DESC
        """, (start_date, end_date, start_date[:4], end_date[:4]))
        
        salaries = self.cursor.fetchall()
        
        self.report_table.setColumnCount(10)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "المندوب", "الشهر", "السنة", "الراتب الأساسي", 
            "المكافآت", "الخصومات", "الإجمالي", "تاريخ الدفع", "الحالة"
        ])
        
        self.report_table.setRowCount(len(salaries))
        for row_idx, row_data in enumerate(salaries):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        # حساب الإجماليات
        self.cursor.execute("""
        SELECT SUM(base_salary), SUM(bonuses), SUM(deductions), SUM(total), COUNT(*)
        FROM salaries
        WHERE (payment_date BETWEEN ? AND ?) OR (payment_date IS NULL AND year || '-' || month BETWEEN ? AND ?)
        """, (start_date, end_date, start_date[:4], end_date[:4]))
        
        base, bonuses, deductions, total, count = self.cursor.fetchone()
        
        summary = f"إجمالي الرواتب: {count or 0} | "
        summary += f"إجمالي الرواتب الأساسية: {base or 0} ريال | "
        summary += f"إجمالي المكافآت: {bonuses or 0} ريال | "
        summary += f"إجمالي الخصومات: {deductions or 0} ريال | "
        summary += f"إجمالي صافي الرواتب: {total or 0} ريال"
        
        self.report_summary.setText(summary)
    
    def generate_expenses_report(self, start_date, end_date):
        self.cursor.execute("""
        SELECT e.id, e.type, e.amount, e.date, e.description, 
               CASE WHEN d.name IS NULL THEN '--' ELSE d.name END
        FROM expenses e
        LEFT JOIN delivery_staff d ON e.staff_id = d.id
        WHERE e.date BETWEEN ? AND ?
        ORDER BY e.date DESC
        """, (start_date, end_date))
        
        expenses = self.cursor.fetchall()
        
        self.report_table.setColumnCount(6)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "النوع", "المبلغ", "التاريخ", "الوصف", "المندوب"
        ])
        
        self.report_table.setRowCount(len(expenses))
        for row_idx, row_data in enumerate(expenses):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        # حساب الإجماليات
        self.cursor.execute("""
        SELECT SUM(amount), COUNT(*)
        FROM expenses
        WHERE date BETWEEN ? AND ?
        """, (start_date, end_date))
        
        total, count = self.cursor.fetchone()
        
        summary = f"إجمالي المصروفات: {count or 0} | "
        summary += f"إجمالي المبالغ: {total or 0} ريال"
        
        self.report_summary.setText(summary)
    
    def generate_orders_by_status_report(self):
        self.cursor.execute("""
        SELECT status, COUNT(*), SUM(price), SUM(delivery_fee)
        FROM orders
        GROUP BY status
        ORDER BY COUNT(*) DESC
        """)
        
        status_data = self.cursor.fetchall()
        
        self.report_table.setColumnCount(4)
        self.report_table.setHorizontalHeaderLabels([
            "حالة الطلب", "عدد الطلبات", "إجمالي سعر الطلبات", "إجمالي رسوم التوصيل"
        ])
        
        self.report_table.setRowCount(len(status_data))
        for row_idx, row_data in enumerate(status_data):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        # حساب الإجماليات
        self.cursor.execute("""
        SELECT COUNT(*), SUM(price), SUM(delivery_fee)
        FROM orders
        """)
        
        total_orders, total_price, total_delivery = self.cursor.fetchone()
        
        summary = f"إجمالي الطلبات: {total_orders or 0} | "
        summary += f"إجمالي سعر الطلبات: {total_price or 0} ريال | "
        summary += f"إجمالي رسوم التوصيل: {total_delivery or 0} ريال"
        
        self.report_summary.setText(summary)
    
    def generate_monthly_sales_report(self):
        self.cursor.execute("""
        SELECT strftime('%Y-%m', order_date) AS month, 
               COUNT(*), SUM(price), SUM(delivery_fee)
        FROM orders
        GROUP BY strftime('%Y-%m', order_date)
        ORDER BY month DESC
        """)
        
        monthly_data = self.cursor.fetchall()
        
        self.report_table.setColumnCount(4)
        self.report_table.setHorizontalHeaderLabels([
            "الشهر", "عدد الطلبات", "إجمالي سعر الطلبات", "إجمالي رسوم التوصيل"
        ])
        
        self.report_table.setRowCount(len(monthly_data))
        for row_idx, row_data in enumerate(monthly_data):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data))
                self.report_table.setItem(row_idx, col_idx, item)
        
        # حساب الإجماليات
        self.cursor.execute("""
        SELECT COUNT(*), SUM(price), SUM(delivery_fee)
        FROM orders
        """)
        
        total_orders, total_price, total_delivery = self.cursor.fetchone()
        
        summary = f"إجمالي الطلبات: {total_orders or 0} | "
        summary += f"إجمالي سعر الطلبات: {total_price or 0} ريال | "
        summary += f"إجمالي رسوم التوصيل: {total_delivery or 0} ريال"
        
        self.report_summary.setText(summary)
    
    def generate_staff_salaries_report(self):
        self.cursor.execute("""
        SELECT d.name, 
               COUNT(s.id) AS salary_count, 
               SUM(s.base_salary) AS total_base,
               SUM(s.bonuses) AS total_bonuses,
               SUM(s.deductions) AS total_deductions,
               SUM(s.total) AS total_net
        FROM delivery_staff d
        LEFT JOIN salaries s ON d.id = s.staff_id
        GROUP BY d.id
        ORDER BY d.name
        """)
        
        staff_data = self.cursor.fetchall()
        
        self.report_table.setColumnCount(6)
        self.report_table.setHorizontalHeaderLabels([
            "اسم المندوب", "عدد الرواتب", "إجمالي الرواتب الأساسية", 
            "إجمالي المكافآت", "إجمالي الخصومات", "إجمالي صافي الرواتب"
        ])
        
        self.report_table.setRowCount(len(staff_data))
        for row_idx, row_data in enumerate(staff_data):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data) if col_data is not None else "0")
                self.report_table.setItem(row_idx, col_idx, item)
        
        # حساب الإجماليات
        self.cursor.execute("""
        SELECT COUNT(*), SUM(base_salary), SUM(bonuses), SUM(deductions), SUM(total)
        FROM salaries
        """)
        
        count, base, bonuses, deductions, total = self.cursor.fetchone()
        
        summary = f"إجمالي الرواتب: {count or 0} | "
        summary += f"إجمالي الرواتب الأساسية: {base or 0} ريال | "
        summary += f"إجمالي المكافآت: {bonuses or 0} ريال | "
        summary += f"إجمالي الخصومات: {deductions or 0} ريال | "
        summary += f"إجمالي صافي الرواتب: {total or 0} ريال"
        
        self.report_summary.setText(summary)
    
    def export_report(self):
        if self.report_table.rowCount() == 0:
            QMessageBox.warning(self, "تحذير", "لا توجد بيانات لتصديرها!")
            return
        
        # تحديد مسار حفظ الملف
        file_path, _ = QFileDialog.getSaveFileName(
            self, "حفظ التقرير", "", "Excel Files (*.xlsx);;All Files (*)")
        
        if not file_path:
            return
        
        # جمع بيانات الجدول
        data = []
        headers = []
        
        # جمع العناوين
        for col in range(self.report_table.columnCount()):
            headers.append(self.report_table.horizontalHeaderItem(col).text())
        
        data.append(headers)
        
        # جمع البيانات
        for row in range(self.report_table.rowCount()):
            row_data = []
            for col in range(self.report_table.columnCount()):
                item = self.report_table.item(row, col)
                row_data.append(item.text() if item else "")
            data.append(row_data)
        
        # إنشاء DataFrame وتصديره
        df = pd.DataFrame(data[1:], columns=data[0])
        
        try:
            df.to_excel(file_path, index=False, engine='openpyxl')
            QMessageBox.information(self, "نجاح", "تم تصدير التقرير بنجاح!")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء تصدير التقرير: {str(e)}")
    
    def browse_logo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "اختيار شعار الشركة", "", "Image Files (*.png *.jpg *.jpeg);;All Files (*)")
        
        if file_path:
            self.company_logo.setText(file_path)
    
    def browse_backup_path(self):
        dir_path = QFileDialog.getExistingDirectory(self, "اختيار مسار النسخ الاحتياطي")
        
        if dir_path:
            self.backup_path.setText(dir_path)
    
    def save_settings(self):
        company_name = self.company_name.text().strip()
        company_address = self.company_address.text().strip()
        company_phone = self.company_phone.text().strip()
        company_email = self.company_email.text().strip()
        company_logo = self.company_logo.text().strip()
        
        default_delivery_fee = self.default_delivery_fee.text().strip()
        default_salary = self.default_salary.text().strip()
        backup_path = self.backup_path.text().strip()
        
        # يمكن هنا حفظ الإعدادات في قاعدة بيانات أو ملف
        # في هذا المثال سنكتفي بعرض رسالة نجاح
        
        QMessageBox.information(self, "نجاح", "تم حفظ الإعدادات بنجاح!")
    
    def create_backup(self):
        backup_path = self.backup_path.text().strip()
        
        if not backup_path:
            QMessageBox.warning(self, "تحذير", "الرجاء تحديد مسار النسخ الاحتياطي أولاً!")
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_path, f"delivery_backup_{timestamp}.db")
            
            # إنشاء نسخة من قاعدة البيانات
            new_conn = sqlite3.connect(backup_file)
            self.conn.backup(new_conn)
            new_conn.close()
            
            QMessageBox.information(self, "نجاح", f"تم إنشاء نسخة احتياطية في: {backup_file}")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء إنشاء النسخة الاحتياطية: {str(e)}")
    
    def restore_backup(self):
        backup_file, _ = QFileDialog.getOpenFileName(
            self, "اختيار ملف النسخة الاحتياطية", "", "Database Files (*.db);;All Files (*)")
        
        if not backup_file:
            return
        
        reply = QMessageBox.question(
            self, "تأكيد", 
            "هل أنت متأكد من استعادة النسخة الاحتياطية؟ سيتم استبدال جميع البيانات الحالية!", 
            QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                # إغلاق الاتصال الحالي
                self.conn.close()
                
                # استبدال ملف قاعدة البيانات بالنسخة الاحتياطية
                import shutil
                shutil.copyfile(backup_file, "delivery_company.db")
                
                # إعادة فتح الاتصال
                self.conn = sqlite3.connect("delivery_company.db")
                self.cursor = self.conn.cursor()
                
                # إعادة تحميل البيانات
                self.load_data()
                
                QMessageBox.information(self, "نجاح", "تم استعادة النسخة الاحتياطية بنجاح!")
            except Exception as e:
                QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء استعادة النسخة الاحتياطية: {str(e)}")
                # إعادة الاتصال في حالة الخطأ
                self.conn = sqlite3.connect("delivery_company.db")
                self.cursor = self.conn.cursor()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # تحميل ملف الترجمة للغة العربية إذا كان متاحاً
    # يمكن تخطي هذه الخطوة إذا كنت تريد الواجهة باللغة الإنجليزية
    
    window = DeliveryCompanyApp()
    #window.show()
    sys.exit(app.exec_())