import datetime
from typing import List, Dict

class WalletError(Exception):
    """Custom exception untuk error spesifik dompet."""
    pass

class Wallet:
    # --- Konfigurasi Aturan Bisnis (Constants) ---
    MIN_BALANCE = 10_000
    MAX_BALANCE = 10_000_000
    TRANSFER_LIMIT_REGULAR = 2_000_000
    TRANSFER_LIMIT_PREMIUM = 10_000_000
    
    TOPUP_BONUS_THRESHOLD = 1_000_000
    TOPUP_BONUS_AMOUNT = 10_000

    def __init__(self, name: str, saldo: float = 0, premium: bool = False, umur_akun: int = 0):
        self.name = name
        self._saldo = float(saldo)
        self.premium = premium
        self.umur_akun = umur_akun
        self.transaksi_harian = 0
        self.history: List[Dict] = []  # Menyimpan riwayat transaksi
        
        # Catat pembuatan akun di riwayat
        self._add_to_history("PEMBUATAN AKUN", saldo, "Saldo awal")

    @property
    def saldo(self) -> float:
        """Mendapatkan jumlah saldo saat ini (Read-only dari luar)."""
        return self._saldo

    def _add_to_history(self, tipe: str, jumlah: float, keterangan: str):
        """Internal helper untuk mencatat riwayat."""
        self.history.append({
            "waktu": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "tipe": tipe,
            "jumlah": jumlah,
            "keterangan": keterangan,
            "saldo_akhir": self._saldo
        })

    def _calculate_topup_fee(self, amount: float) -> float:
        """Hitung biaya admin berdasarkan jumlah topup."""
        if amount < 100_000:
            return amount * 0.02
        elif amount <= 500_000:
            return amount * 0.015
        return amount * 0.01

    def topup(self, amount: float):
        if amount <= 0:
            raise WalletError("Jumlah top-up tidak valid.")

        fee = self._calculate_topup_fee(amount)
        bonus = self.TOPUP_BONUS_AMOUNT if amount > self.TOPUP_BONUS_THRESHOLD else 0
        total_masuk = amount - fee + bonus

        if self._saldo + total_masuk > self.MAX_BALANCE:
            raise WalletError(f"Gagal. Saldo melebihi batas maksimal {self.MAX_BALANCE:,.0f}")

        self._saldo += total_masuk
        self._add_to_history("TOPUP", total_masuk, f"Topup: {amount:,.0f}, Fee: {fee:,.0f}, Bonus: {bonus:,.0f}")
        return True

    def transfer(self, target: 'Wallet', amount: float):
        if amount <= 0:
            raise WalletError("Jumlah transfer harus lebih dari 0.")

        # Cek Limit berdasarkan status akun
        limit = self.TRANSFER_LIMIT_PREMIUM if self.premium else self.TRANSFER_LIMIT_REGULAR
        if amount > limit:
            tipe = "Premium" if self.premium else "Regular"
            raise WalletError(f"Limit transfer {tipe} hanya {limit:,.0f}")

        # Cek Saldo Minimum (Sisa harus 10k)
        if self._saldo - amount < self.MIN_BALANCE:
            raise WalletError(f"Saldo tidak cukup. Harus menyisakan minimal {self.MIN_BALANCE:,.0f}")

        # Cek Fraud
        if self._is_fraudulent(amount):
            raise WalletError("Transaksi diblokir: Terdeteksi aktivitas mencurigai (Fraud).")

        # Eksekusi Transfer
        self._saldo -= amount
        target._saldo += amount
        self.transaksi_harian += 1
        
        # Catat Riwayat untuk kedua belah pihak
        self._add_to_history("TRANSFER KELUAR", -amount, f"Ke: {target.name}")
        target._add_to_history("TRANSFER MASUK", amount, f"Dari: {self.name}")
        return True

    def tarik_tunai(self, amount: float):
        if amount <= 0:
            raise WalletError("Jumlah penarikan tidak valid.")
        
        if amount > self._saldo:
            raise WalletError("Saldo tidak cukup untuk ditarik.")

        self._saldo -= amount
        self._add_to_history("TARIK TUNAI", -amount, "Penarikan mandiri")
        return True

    def _is_fraudulent(self, amount: float) -> bool:
        """Logika sederhana deteksi fraud."""
        return (amount > 5_000_000 and self.umur_akun < 7 and self.transaksi_harian > 3)

    def get_status(self) -> str:
        if self._saldo == 0: return "KOSONG"
        if self._saldo < 100_000: return "MINIMUM"
        if self._saldo < 1_000_000: return "NORMAL"
        return "SULTAN"

    def cetak_riwayat(self):
        """Menampilkan riwayat transaksi dalam format tabel sederhana."""
        print(f"\n=== RIWAYAT TRANSAKSI: {self.name} ===")
        print(f"{'Waktu':<20} | {'Tipe':<15} | {'Jumlah':<12} | {'Keterangan'}")
        print("-" * 75)
        for h in self.history:
            print(f"{h['waktu']:<20} | {h['tipe']:<15} | {h['jumlah']:>12,.0f} | {h['keterangan']}")
        print(f"Saldo Akhir: Rp{self._saldo:,.0f}")
        print("-" * 75)

# ==========================================
# SKENARIO PENGGUNAAN (MAIN PROGRAM)
# ==========================================
if __name__ == "__main__":
    try:
        # 1. Inisialisasi Akun
        budi = Wallet("Budi", saldo=500_000, premium=True)
        ani = Wallet("Ani", saldo=50_000)

        print(f"Status Awal {budi.name}: {budi.get_status()}")

        # 2. Budi Top-up 2 Juta (Dapat Bonus 10rb)
        print("\n> Budi melakukan Top-up 2.000.000...")
        budi.topup(2_000_000)

        # 3. Budi Transfer ke Ani
        print("> Budi transfer 1.500.000 ke Ani...")
        budi.transfer(ani, 1_500_000)

        # 4. Ani coba tarik tunai lebih dari saldo (Akan Error)
        # ani.tarik_tunai(10_000_000) 

        # 5. Tampilkan Riwayat Akhir
        budi.cetak_riwayat()
        ani.cetak_riwayat()

    except WalletError as e:
        print(f"\n[ERROR SISTEM]: {e}")
    except Exception as e:
        print(f"\n[FATAL ERROR]: {e}")