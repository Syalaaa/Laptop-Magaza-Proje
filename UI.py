import sys
from datetime import datetime
# --- PERBAIKAN: Menggunakan PySide6 agar kompatibel penuh dengan Python 3.13 ---
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QTabWidget, 
                               QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, 
                               QPushButton, QLabel, QLineEdit, QMessageBox, QGroupBox, QFormLayout)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from DAL import DataAccessLayer  # Memanggil file DAL.py

class LaptopMagazaApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dal = DataAccessLayer()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Laptop Mağazası Yönetim Sistemi (N-Tier Architecture)')
        self.setGeometry(100, 100, 1000, 650)

        # Widget Utama & Tab Kontrol
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        main_layout = QVBoxLayout(self.main_widget)

        # Judul Atas Aplikasi
        title_label = QLabel("LAPTOP MAĞAZASI OTOMASYONU")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin: 10px;")
        main_layout.addWidget(title_label)

        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Membuat Tab-Tab Menu
        self.tab_musteri = QWidget()
        self.tab_urun = QWidget()
        self.tab_satis = QWidget()
        self.tab_servis = QWidget()

        self.tabs.addTab(self.tab_musteri, "Müşteriler (Pelangan)")
        self.tabs.addTab(self.tab_urun, "Ürünler (Stok Laptop)")
        self.tabs.addTab(self.tab_satis, "Satışlar (Transaksi Penjualan)")
        self.tabs.addTab(self.tab_servis, "Teknik Servis")

        # Panggil fungsi perancang masing-masing tab
        self.create_tab_musteri()
        self.create_tab_urun()
        self.create_tab_satis()
        self.create_tab_servis()

    # --- TAB 1: MÜŞTERİLER ---
    def create_tab_musteri(self):
        layout = QHBoxLayout(self.tab_musteri)
        
        # Tabel Tampilan Data
        self.table_musteri = QTableWidget()
        self.table_musteri.setColumnCount(6)
        self.table_musteri.setHorizontalHeaderLabels(["ID", "Ad", "Soyad", "Telefon", "E-Mail", "Adres"])
        layout.addWidget(self.table_musteri)

        # Panel Samping untuk Form Input
        panel_form = QGroupBox("Yeni Müşteri Ekle (Tambah Pelanggan)")
        form_layout = QFormLayout(panel_form)
        
        self.txt_m_id = QLineEdit()
        self.txt_m_ad = QLineEdit()
        self.txt_m_soyad = QLineEdit()
        self.txt_m_tel = QLineEdit()
        self.txt_m_mail = QLineEdit()
        self.txt_m_adres = QLineEdit()

        form_layout.addRow("Müşteri ID:", self.txt_m_id)
        form_layout.addRow("Ad:", self.txt_m_ad)
        form_layout.addRow("Soyad:", self.txt_m_soyad)
        form_layout.addRow("Telefon:", self.txt_m_tel)
        form_layout.addRow("E-Mail:", self.txt_m_mail)
        form_layout.addRow("Adres:", self.txt_m_adres)

        btn_kaydet = QPushButton("Müşteri Kaydet")
        btn_kaydet.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold; padding: 6px;")
        btn_kaydet.clicked.connect(self.add_musteri)
        form_layout.addRow(btn_kaydet)

        layout.addWidget(panel_form)
        self.load_musteriler()

    def load_musteriler(self):
        data = self.dal.musteri_listele()
        self.table_musteri.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table_musteri.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table_musteri.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    def add_musteri(self):
        try:
            self.dal.musteri_ekle(self.txt_m_id.text(), self.txt_m_ad.text(), self.txt_m_soyad.text(),
                                  self.txt_m_tel.text(), self.txt_m_mail.text(), self.txt_m_adres.text())
            QMessageBox.information(self, "Başarılı", "Müşteri başarıyla eklendi!")
            self.load_musteriler()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"İşlem başarısız: {str(e)}")

    # --- TAB 2: ÜRÜNLER ---
    def create_tab_urun(self):
        layout = QVBoxLayout(self.tab_urun)
        self.table_urun = QTableWidget()
        self.table_urun.setColumnCount(6)
        self.table_urun.setHorizontalHeaderLabels(["Ürün ID", "Marka", "Model", "Fiyat (TL)", "Stok", "Detay"])
        layout.addWidget(self.table_urun)
        self.load_urunler()

    def load_urunler(self):
        data = self.dal.urun_listele()
        self.table_urun.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table_urun.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table_urun.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    # --- TAB 3: SATIŞLAR (MENUNJUKKAN FUNGSI TRIGGER STOK) ---
    def create_tab_satis(self):
        layout = QHBoxLayout(self.tab_satis)
        self.table_satis = QTableWidget()
        self.table_satis.setColumnCount(7)
        self.table_satis.setHorizontalHeaderLabels(["Satış ID", "Müşteri Adı", "Soyadı", "Marka", "Model", "Tarih", "Fiyat"])
        layout.addWidget(self.table_satis)

        # Form Pembuat Transaksi Baru
        panel_satis = QGroupBox("Yeni Satış Yap (Buat Transaksi)")
        form_layout = QFormLayout(panel_satis)

        self.txt_s_id = QLineEdit()
        self.txt_s_mid = QLineEdit()
        self.txt_s_uid = QLineEdit()
        self.txt_s_fiyat = QLineEdit()

        form_layout.addRow("Satış ID:", self.txt_s_id)
        form_layout.addRow("Müşteri ID:", self.txt_s_mid)
        form_layout.addRow("Ürün ID:", self.txt_s_uid)
        form_layout.addRow("Fiyat (TL):", self.txt_s_fiyat)

        btn_satis = QPushButton("Satışı Tamamla")
        btn_satis.setStyleSheet("background-color: #3498db; color: white; font-weight: bold; padding: 6px;")
        btn_satis.clicked.connect(self.make_satis)
        form_layout.addRow(btn_satis)

        layout.addWidget(panel_satis)
        self.load_satislar()

    def load_satislar(self):
        data = self.dal.satis_listele()
        self.table_satis.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table_satis.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table_satis.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    def make_satis(self):
        # Eksekusi penjualan dengan validasi Trigger stok otomatis dari MySQL
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        status, message = self.dal.satis_ekle(
            self.txt_s_id.text(), self.txt_s_mid.text(), self.txt_s_uid.text(), now_str, float(self.txt_s_fiyat.text())
        )
        if status:
            QMessageBox.information(self, "Bilgi", message)
            self.load_satislar()
            self.load_urunler()  # Update stok di tabel laptop otomatis berkurang
        else:
            QMessageBox.warning(self, "Stok Hatası (Peringatan Trigger)", message)

    # --- TAB 4: TEKNİK SERVİS (MENUNJUKKAN FUNGSI AGREGASI) ---
    def create_tab_servis(self):
        layout = QVBoxLayout(self.tab_servis)
        
        self.table_servis = QTableWidget()
        self.table_servis.setColumnCount(8)
        self.table_servis.setHorizontalHeaderLabels(["Servis ID", "Müşteri Ad", "Soyad", "Cihaz", "Arıza", "Ücret", "Durum", "Tarih"])
        layout.addWidget(self.table_servis)

        # Menampilkan Total Pendapatan Hasil dari MySQL Function fn_ToplamServisGeliri
        self.lbl_gelir = QLabel("Toplam Servis Geliri: 0 TL")
        self.lbl_gelir.setFont(QFont("Arial", 12, QFont.Bold))
        self.lbl_gelir.setStyleSheet("background-color: #f1c40f; padding: 10px; border-radius: 5px;")
        layout.addWidget(self.lbl_gelir)

        self.load_servisler()

    def load_servisler(self):
        data = self.dal.servis_listele()
        self.table_servis.setRowCount(0)
        for row_idx, row_data in enumerate(data):
            self.table_servis.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table_servis.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

        # Update label pendapatan otomatis dari database
        toplam_gelir = self.dal.toplam_servis_geliri()
        self.lbl_gelir.setText(f"Toplam Servis Geliri (Total Pendapatan Servis): {toplam_gelir} TL")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = LaptopMagazaApp()
    ex.show()
    sys.exit(app.exec_())