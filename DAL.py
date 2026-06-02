import mysql.connector

class DataAccessLayer:
    def __init__(self):
        # Konfigurasi koneksi ke MySQL Workbench kamu
        self.config = {
            'host': '127.0.0.1',
            'port': 3306,
            'user': 'root',
            'password': '',  # <-- JIKA KAMU PAKAI PASSWORD MYSQL, KETIK DI SINI
            'database': 'laptop_magaza'
        }

    def get_connection(self):
        return mysql.connector.connect(**self.config)

    # 1. FUNGSI UNTUK MÜŞTERİLER (PELANGGAN)
    def musteri_listele(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc('sp_MusteriListele')
        results = []
        for result in cursor.stored_results():
            results = result.fetchall()
        cursor.close()
        conn.close()
        return results

    def musteri_ekle(self, m_id, ad, soyad, tel, mail, adres):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc('sp_MusteriEkle', (m_id, ad, soyad, tel, mail, adres))
        conn.commit()
        cursor.close()
        conn.close()

    # 2. FUNGSI UNTUK ÜRÜNLER (LAPTOP)
    def urun_listele(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc('sp_UrunListele')
        results = []
        for result in cursor.stored_results():
            results = result.fetchall()
        cursor.close()
        conn.close()
        return results

    # 3. FUNGSI UNTUK SATIŞLAR (TRANSAKSI)
    def satis_listele(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc('sp_SatisListele')
        results = []
        for result in cursor.stored_results():
            results = result.fetchall()
        cursor.close()
        conn.close()
        return results

    def satis_ekle(self, s_id, m_id, u_id, tarih, fiyat):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.callproc('sp_SatisEkle', (s_id, m_id, u_id, tarih, fiyat))
            conn.commit()
            status = True
            msg = "Satış başarıyla eklendi! (Penjualan berhasil ditambahkan)"
        except mysql.connector.Error as err:
            status = False
            msg = f"Hata: {err.msg}"  # Menangkap error dari TRIGGER jika stok habis
        finally:
            cursor.close()
            conn.close()
        return status, msg

    # 4. FUNGSI UNTUK TEKNİK SERVİS
    def servis_listele(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.callproc('sp_ServisListele')
        results = []
        for result in cursor.stored_results():
            results = result.fetchall()
        cursor.close()
        conn.close()
        return results

    # 5. FUNGSI AGREGASI DARI MYSQL FUNCTION
    def toplam_servis_geliri(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT fn_ToplamServisGeliri()")
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0] if result else 0