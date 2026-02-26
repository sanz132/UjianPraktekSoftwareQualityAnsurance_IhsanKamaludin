import pytest
from app import Wallet


# =====================================================
# INIT WALLET
# =====================================================

def test_init_default():
    wallet = Wallet("Alice")
    assert wallet.name == "Alice"
    assert wallet.saldo == 0
    assert wallet.premium is False
    assert wallet.umur_akun == 0
    assert wallet.transaksi_harian == 0


def test_init_full_param():
    wallet = Wallet("Bob", saldo=1_000_000, premium=True, umur_akun=30)
    assert wallet.name == "Bob"
    assert wallet.saldo == 1_000_000
    assert wallet.premium is True
    assert wallet.umur_akun == 30
    assert wallet.transaksi_harian == 0

# =====================================================
# TOPUP
# =====================================================

def test_topup_negative():
    wallet = Wallet("Alice", saldo=100_000)
    assert wallet.topup(-50_000) is False
    assert wallet.saldo == 100_000


def test_topup_zero():
    wallet = Wallet("Alice", saldo=100_000)
    assert wallet.topup(0) is False
    assert wallet.saldo == 100_000


def test_topup_fee_2_percent():
    wallet = Wallet("Alice", saldo=0)
    assert wallet.topup(50_000) is True
    assert wallet.saldo == 49_000


def test_topup_fee_1_5_percent():
    wallet = Wallet("Alice", saldo=0)
    assert wallet.topup(200_000) is True
    assert wallet.saldo == 197_000


def test_topup_fee_1_percent():
    wallet = Wallet("Alice", saldo=0)
    assert wallet.topup(600_000) is True
    assert wallet.saldo == 594_000


def test_topup_bonus_above_1m():
    wallet = Wallet("Alice", saldo=0)
    assert wallet.topup(1_200_000) is True
    assert wallet.saldo == 1_198_000


def test_topup_exceed_cap():
    wallet = Wallet("Alice", saldo=9_500_000)
    assert wallet.topup(600_000) is False
    assert wallet.saldo == 9_500_000



# =====================================================
# STATUS
# =====================================================

def test_status_kosong():
    wallet = Wallet("Alice", saldo=0)
    assert wallet.status() == "KOSONG"


def test_status_minimum():
    wallet = Wallet("Alice", saldo=50_000)
    assert wallet.status() == "MINIMUM"


def test_status_normal():
    wallet = Wallet("Alice", saldo=500_000)
    assert wallet.status() == "NORMAL"


def test_status_sultan():
    wallet = Wallet("Alice", saldo=1_000_000)
    assert wallet.status() == "SULTAN"


def test_run_app_as_script(capsys):
    # run the module as a script to exercise the example usage block
    import runpy

    runpy.run_module("app", run_name="__main__")
    captured = capsys.readouterr()
    assert "Alice status" in captured.out
    assert "Bob status" in captured.out


def test_transfer_premium_blocked_by_fraud():
    alice = Wallet("Alice", saldo=10_000_000, premium=True, umur_akun=3, transaksi_harian=4)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 6_000_000) is False

# =====================================================
# TRANSFER
# =====================================================

def test_transfer_negative():
    alice = Wallet("Alice", saldo=1_000_000)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, -50_000) is False


def test_transfer_zero():
    alice = Wallet("Alice", saldo=1_000_000)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 0) is False


def test_transfer_normal_success():
    alice = Wallet("Alice", saldo=1_000_000)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 100_000) is True
    assert alice.saldo == 900_000
    assert bob.saldo == 100_000


def test_transfer_normal_exceed_limit():
    alice = Wallet("Alice", saldo=3_000_000)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 2_500_000) is False


def test_transfer_premium_success():
    alice = Wallet("Alice", saldo=5_000_000, premium=True)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 3_000_000) is True


def test_transfer_leave_less_than_10k():
    alice = Wallet("Alice", saldo=50_000)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 50_000) is False


def test_transfer_leave_exact_10k():
    alice = Wallet("Alice", saldo=100_000)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 90_000) is True
    assert alice.saldo == 10_000


def test_transfer_fraud_blocked():
    alice = Wallet("Alice", saldo=10_000_000, umur_akun=3, transaksi_harian=4)
    bob = Wallet("Bob", saldo=0)
    assert alice.transfer(bob, 6_000_000) is False

# =====================================================
# DETECT FRAUD
# =====================================================

def test_detect_fraud_true():
    wallet = Wallet("Alice", saldo=10_000_000, umur_akun=3, transaksi_harian=4)
    assert wallet.detect_fraud(6_000_000) is True


def test_detect_fraud_false_boundary():
    wallet = Wallet("Alice", saldo=10_000_000, umur_akun=7, transaksi_harian=3)
    assert wallet.detect_fraud(5_000_000) is False

