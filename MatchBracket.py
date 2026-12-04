""" 
MATCHBRACKET - Tournament Management System

Aplikasi desktop pengelola turnamen sistem eliminasi tunggal menggunakan Tkinter.
Tidak membutuhkan library pihak ketiga (hanya Python standard library).

Materi praktikum yang diterapkan:
1. Variabel, tipe data, array/list 1D dan 2D
2. Pengkondisian (if/elif/else)
3. Perulangan (for/while)
4. Function dan method, parameter, return, *args, lambda
5. OOP I: class, object, instance, constructor, inheritance
6. OOP II: abstraction, encapsulation, polymorphism, UDT, getter/setter
7. Struktur data Stack dan Queue
8. GUI Programming dengan Tkinter

Menjalankan:
    python MatchBracket.py

Data aplikasi disimpan otomatis pada file matchbracket_data.json di folder yang sama.
"""

from __future__ import annotations

import copy
import csv
import json
import math
import tkinter as tk
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any, Optional


# ================================================================
# MODUL 1 - VARIABEL, TIPE DATA, ARRAY 1D DAN ARRAY 2D
# ================================================================
# Contoh tipe data yang dipakai di aplikasi:
# str   : nama peserta, asal, kategori, status
# int   : skor, nomor pertandingan
# bool  : status unggulan dan kesiapan slot pertandingan
# list  : daftar peserta (array/list 1D)
# list[list]: susunan pertandingan per babak (array/list 2D)

APP_TITLE = "MATCHBRACKET - Tournament Management System"  # str
DATA_FILE = Path(__file__).with_name("matchbracket_data.json")
KATEGORI_TURNAMEN = ("Olahraga", "E-sports", "Akademik", "Lainnya")


def waktu_sekarang() -> str:
    """Mengembalikan waktu saat ini dalam format yang mudah dibaca."""
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")


def validasi_nama(teks: str) -> str:
    """Membersihkan dan memvalidasi nama."""
    nama = teks.strip()
    if not nama:
        raise ValueError("Nama peserta tidak boleh kosong.")
    return nama


def validasi_skor(teks: str) -> int:
    """Mengubah masukan teks menjadi skor bilangan bulat non-negatif."""
    teks = teks.strip()
    if not teks:
        raise ValueError("Skor harus diisi.")
    try:
        nilai = int(teks)
    except ValueError as exc:
        raise ValueError("Skor harus berupa bilangan bulat.") from exc
    if nilai < 0:
        raise ValueError("Skor tidak boleh negatif.")
    return nilai


def format_daftar_nama(*nama: str) -> str:
    """Contoh function dengan *args (materi Function & Method)."""
    return ", ".join(nama) if nama else "Belum ada peserta"


# ================================================================
# MODUL 5 DAN 6 - OOP: ABSTRACTION, INHERITANCE, ENCAPSULATION,
# POLYMORPHISM, UDT, GETTER DAN SETTER
# ================================================================

class EntitasTurnamen(ABC):
    """Superclass abstrak untuk objek-objek di dalam aplikasi.

    Abstraction: kelas ini menetapkan method ringkasan() yang wajib
    diimplementasikan oleh class turunannya.
    Encapsulation: atribut identitas disimpan sebagai private (__id).
    """

    def __init__(self, identitas: str) -> None:
        self.__id = identitas

    def get_id(self) -> str:
        """Getter untuk ID entitas."""
        return self.__id

    @abstractmethod
    def ringkasan(self) -> str:
        """Method abstrak yang diimplementasikan setiap subclass."""
        raise NotImplementedError


class Peserta(EntitasTurnamen):
    """Class peserta turnamen (contoh UDT: data peserta dikelompokkan)."""

    def __init__(self, identitas: str, nama: str, asal: str = "-", unggulan: bool = False) -> None:
        super().__init__(identitas)
        self.__nama = validasi_nama(nama)  # private attribute
        self.__asal = asal.strip() or "-"
        self.__unggulan = bool(unggulan)

    # Getter dan setter eksplisit sesuai materi Modul 6.
    def get_nama(self) -> str:
        return self.__nama

    def set_nama(self, nama: str) -> None:
        self.__nama = validasi_nama(nama)

    def get_asal(self) -> str:
        return self.__asal

    def set_asal(self, asal: str) -> None:
        self.__asal = asal.strip() or "-"

    def get_unggulan(self) -> bool:
        return self.__unggulan

    def set_unggulan(self, unggulan: bool) -> None:
        self.__unggulan = bool(unggulan)

    def ringkasan(self) -> str:
        # Polymorphism: implementasi ringkasan milik Peserta.
        label = " (Unggulan)" if self.__unggulan else ""
        return f"{self.__nama} - {self.__asal}{label}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.get_id(),
            "nama": self.__nama,
            "asal": self.__asal,
            "unggulan": self.__unggulan,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Peserta":
        return cls(
            str(data["id"]),
            str(data["nama"]),
            str(data.get("asal", "-")),
            bool(data.get("unggulan", False)),
        )


class Pertandingan(EntitasTurnamen):
    """Class pertandingan. Satu object mewakili satu pertandingan."""

    def __init__(
        self,
        identitas: str,
        nomor: int,
        babak: int,
        peserta_a: Optional[str] = None,
        peserta_b: Optional[str] = None,
        siap_a: bool = False,
        siap_b: bool = False,
        parent_id: Optional[str] = None,
        parent_side: Optional[str] = None,
    ) -> None:
        super().__init__(identitas)
        self.__nomor = int(nomor)
        self.__babak = int(babak)
        self.__peserta_a = peserta_a
        self.__peserta_b = peserta_b
        self.__siap_a = bool(siap_a)
        self.__siap_b = bool(siap_b)
        self.__skor_a: Optional[int] = None
        self.__skor_b: Optional[int] = None
        self.__pemenang: Optional[str] = None
        self.__status = "Menunggu"
        self.__parent_id = parent_id
        self.__parent_side = parent_side

    def get_nomor(self) -> int:
        return self.__nomor

    def get_babak(self) -> int:
        return self.__babak

    def get_peserta_a(self) -> Optional[str]:
        return self.__peserta_a

    def get_peserta_b(self) -> Optional[str]:
        return self.__peserta_b

    def set_peserta(self, sisi: str, peserta_id: Optional[str], siap: bool = True) -> None:
        """Setter slot peserta pada sisi A atau B."""
        sisi = sisi.upper()
        if sisi == "A":
            self.__peserta_a = peserta_id
            self.__siap_a = siap
        elif sisi == "B":
            self.__peserta_b = peserta_id
            self.__siap_b = siap
        else:
            raise ValueError("Sisi pertandingan harus A atau B.")

    def slot_siap(self, sisi: str) -> bool:
        return self.__siap_a if sisi.upper() == "A" else self.__siap_b

    def kedua_slot_siap(self) -> bool:
        return self.__siap_a and self.__siap_b

    def get_skor_a(self) -> Optional[int]:
        return self.__skor_a

    def get_skor_b(self) -> Optional[int]:
        return self.__skor_b

    def get_pemenang(self) -> Optional[str]:
        return self.__pemenang

    def get_status(self) -> str:
        return self.__status

    def set_status(self, status: str) -> None:
        self.__status = status

    def set_hasil(self, skor_a: int, skor_b: int, pemenang_id: str) -> None:
        self.__skor_a = skor_a
        self.__skor_b = skor_b
        self.__pemenang = pemenang_id
        self.__status = "Selesai"

    def set_bye(self, pemenang_id: str) -> None:
        self.__pemenang = pemenang_id
        self.__status = "BYE"

    def set_parent(self, parent_id: Optional[str], parent_side: Optional[str]) -> None:
        """Mengatur hubungan pertandingan saat ini dengan babak berikutnya."""
        self.__parent_id = parent_id
        self.__parent_side = parent_side

    def get_parent_id(self) -> Optional[str]:
        return self.__parent_id

    def get_parent_side(self) -> Optional[str]:
        return self.__parent_side

    def nama_babak(self) -> str:
        return f"Babak {self.__babak}"

    def ringkasan(self) -> str:
        # Polymorphism: implementasi ringkasan milik Pertandingan.
        return f"{self.nama_babak()} - Pertandingan {self.__nomor} ({self.__status})"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.get_id(),
            "nomor": self.__nomor,
            "babak": self.__babak,
            "peserta_a": self.__peserta_a,
            "peserta_b": self.__peserta_b,
            "siap_a": self.__siap_a,
            "siap_b": self.__siap_b,
            "skor_a": self.__skor_a,
            "skor_b": self.__skor_b,
            "pemenang": self.__pemenang,
            "status": self.__status,
            "parent_id": self.__parent_id,
            "parent_side": self.__parent_side,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Pertandingan":
        obj = cls(
            str(data["id"]),
            int(data["nomor"]),
            int(data["babak"]),
            data.get("peserta_a"),
            data.get("peserta_b"),
            bool(data.get("siap_a", False)),
            bool(data.get("siap_b", False)),
            data.get("parent_id"),
            data.get("parent_side"),
        )
        obj.__skor_a = data.get("skor_a")
        obj.__skor_b = data.get("skor_b")
        obj.__pemenang = data.get("pemenang")
        obj.__status = str(data.get("status", "Menunggu"))
        return obj


# ================================================================
# MODUL 7 - STRUKTUR DATA STACK DAN QUEUE
# ================================================================

class Stack:
    """Stack dengan prinsip LIFO (Last In, First Out).

    Digunakan untuk menyimpan snapshot agar hasil pertandingan terakhir
    dapat dibatalkan (Undo).
    """

    def __init__(self) -> None:
        self._data: list[Any] = []

    def push(self, item: Any) -> None:
        self._data.append(item)

    def pop(self) -> Any:
        if self.is_empty():
            raise IndexError("Stack kosong.")
        return self._data.pop()

    def peek(self) -> Any:
        if self.is_empty():
            return None
        return self._data[-1]

    def is_empty(self) -> bool:
        return len(self._data) == 0

    def clear(self) -> None:
        self._data.clear()


class Queue:
    """Queue dengan prinsip FIFO (First In, First Out).

    Digunakan untuk mengatur pertandingan yang siap dimainkan.
    """

    def __init__(self) -> None:
        self._data: list[Any] = []

    def enqueue(self, item: Any) -> None:
        self._data.append(item)

    def dequeue(self) -> Any:
        if self.is_empty():
            raise IndexError("Queue kosong.")
        return self._data.pop(0)

    def peek(self) -> Any:
        return self._data[0] if not self.is_empty() else None

    def is_empty(self) -> bool:
        return len(self._data) == 0

    def clear(self) -> None:
        self._data.clear()

    def to_list(self) -> list[Any]:
        return self._data.copy()


# ================================================================
# MODUL 4, 5, 6 DAN 7 - LOGIKA APLIKASI / CLASS TURNAMEN
# ================================================================

class Turnamen(EntitasTurnamen):
    """Mengelola peserta, bagan eliminasi, skor, antrean, dan riwayat."""

    def __init__(self, identitas: str, nama: str, kategori: str = "Olahraga") -> None:
        super().__init__(identitas)
        self.__nama = nama.strip() or "Turnamen Baru"
        self.__kategori = kategori
        self.__peserta: list[Peserta] = []  # Array/list 1D
        self.__babak: list[list[Pertandingan]] = []  # Array/list 2D
        self.__riwayat: list[dict[str, str]] = []
        self.__undo_stack = Stack()
        self.__match_queue = Queue()

    def get_nama(self) -> str:
        return self.__nama

    def set_nama(self, nama: str) -> None:
        self.__nama = nama.strip() or "Turnamen Baru"

    def get_kategori(self) -> str:
        return self.__kategori

    def set_kategori(self, kategori: str) -> None:
        self.__kategori = kategori if kategori in KATEGORI_TURNAMEN else "Lainnya"

    def get_peserta(self) -> list[Peserta]:
        return self.__peserta.copy()

    def get_babak(self) -> list[list[Pertandingan]]:
        return [babak.copy() for babak in self.__babak]

    def get_semua_pertandingan(self) -> list[Pertandingan]:
        hasil: list[Pertandingan] = []
        for babak in self.__babak:  # for loop - Modul 3
            hasil.extend(babak)
        return hasil

    def get_riwayat(self) -> list[dict[str, str]]:
        return self.__riwayat.copy()

    def ringkasan(self) -> str:
        # Polymorphism: objek Peserta dan Pertandingan dipanggil melalui
        # antarmuka umum EntitasTurnamen, tetapi masing-masing punya ringkasan().
        semua_entitas: list[EntitasTurnamen] = [*self.__peserta, *self.get_semua_pertandingan()]
        ringkasan_objek = [entitas.ringkasan() for entitas in semua_entitas]
        jumlah_match = len(self.get_semua_pertandingan())
        daftar_nama = format_daftar_nama(*(p.get_nama() for p in self.__peserta))
        return (
            f"{self.__nama} | {self.__kategori} | {len(self.__peserta)} peserta | "
            f"{jumlah_match} pertandingan | Peserta: {daftar_nama} | "
            f"Objek terkelola: {len(ringkasan_objek)}"
        )

    def cari_peserta(self, peserta_id: Optional[str]) -> Optional[Peserta]:
        if peserta_id is None:
            return None
        for peserta in self.__peserta:
            if peserta.get_id() == peserta_id:
                return peserta
        return None

    def cari_pertandingan(self, pertandingan_id: str) -> Optional[Pertandingan]:
        for pertandingan in self.get_semua_pertandingan():
            if pertandingan.get_id() == pertandingan_id:
                return pertandingan
        return None

    def tambah_peserta(self, nama: str, asal: str = "-", unggulan: bool = False) -> Peserta:
        if self.__babak:
            raise ValueError("Peserta tidak dapat diubah setelah bagan dibuat. Reset bagan terlebih dahulu.")
        nama_bersih = validasi_nama(nama)
        for peserta in self.__peserta:
            if peserta.get_nama().casefold() == nama_bersih.casefold():
                raise ValueError("Nama peserta tersebut sudah terdaftar.")
        nomor = 1
        id_terpakai = {p.get_id() for p in self.__peserta}
        identitas = f"P{nomor:03d}"
        while identitas in id_terpakai:
            nomor += 1
            identitas = f"P{nomor:03d}"
        peserta_baru = Peserta(identitas, nama_bersih, asal, unggulan)
        self.__peserta.append(peserta_baru)
        # Contoh polymorphism: objek Peserta dan Pertandingan sama-sama EntitasTurnamen.
        return peserta_baru

    def hapus_peserta(self, peserta_id: str) -> None:
        if self.__babak:
            raise ValueError("Reset bagan sebelum menghapus peserta.")
        jumlah_awal = len(self.__peserta)
        self.__peserta = [p for p in self.__peserta if p.get_id() != peserta_id]
        if len(self.__peserta) == jumlah_awal:
            raise ValueError("Peserta tidak ditemukan.")
        # Susun ulang ID agar tetap berurutan setelah penghapusan.
        for index, peserta in enumerate(self.__peserta, start=1):
            # ID objek tidak perlu diubah; ID lama tetap valid dan unik.
            _ = index

    def buat_bagan(self) -> None:
        """Membuat bagan eliminasi tunggal dan otomatis memproses BYE."""
        if len(self.__peserta) < 2:
            raise ValueError("Minimal harus ada 2 peserta untuk membuat turnamen.")
        if self.__babak:
            raise ValueError("Bagan sudah dibuat. Gunakan Reset Bagan untuk membuat ulang.")

        # Modul 1: mengurutkan list menggunakan lambda.
        # Peserta unggulan ditempatkan lebih awal, kemudian nama secara alfabetis.
        peserta_urut = sorted(
            self.__peserta,
            key=lambda p: (not p.get_unggulan(), p.get_nama().casefold()),
        )

        jumlah_peserta = len(peserta_urut)
        ukuran_bagan = 1 << (jumlah_peserta - 1).bit_length()
        jumlah_bye = ukuran_bagan - jumlah_peserta

        # Slot pertandingan babak pertama. BYE ditempatkan di awal,
        # sedangkan peserta tersisa dipasangkan satu sama lain.
        pasangan: list[tuple[Optional[Peserta], Optional[Peserta]]] = []
        for peserta in peserta_urut[:jumlah_bye]:
            pasangan.append((peserta, None))
        sisa = peserta_urut[jumlah_bye:]
        for index in range(0, len(sisa), 2):
            peserta_a = sisa[index]
            peserta_b = sisa[index + 1] if index + 1 < len(sisa) else None
            pasangan.append((peserta_a, peserta_b))

        nomor_global = 1
        babak_pertama: list[Pertandingan] = []
        for index, (peserta_a, peserta_b) in enumerate(pasangan, start=1):
            match = Pertandingan(
                f"M{nomor_global:03d}",
                index,
                1,
                peserta_a.get_id() if peserta_a else None,
                peserta_b.get_id() if peserta_b else None,
                True,
                True,
            )
            babak_pertama.append(match)
            nomor_global += 1

        self.__babak = [babak_pertama]
        jumlah_match_babak = len(babak_pertama)
        nomor_babak = 2

        # Membuat babak lanjutan sebagai slot yang menunggu pemenang babak sebelumnya.
        while jumlah_match_babak > 1:
            jumlah_match_babak //= 2
            babak_baru: list[Pertandingan] = []
            for index in range(jumlah_match_babak):
                babak_baru.append(
                    Pertandingan(
                        f"M{nomor_global:03d}",
                        index + 1,
                        nomor_babak,
                    )
                )
                nomor_global += 1
            self.__babak.append(babak_baru)

            # Menghubungkan pertandingan anak ke pertandingan induk berikutnya.
            babak_sebelumnya = self.__babak[-2]
            for index, match_anak in enumerate(babak_sebelumnya):
                match_induk = babak_baru[index // 2]
                sisi = "A" if index % 2 == 0 else "B"
                match_anak.set_parent(match_induk.get_id(), sisi)
            nomor_babak += 1

        self.__riwayat = []
        self.__undo_stack.clear()
        self.__match_queue.clear()
        self._proses_bye_otomatis()
        self._refresh_queue()
        self._catat_riwayat("Bagan turnamen berhasil dibuat.")

    def _teruskan_pemenang(self, pertandingan: Pertandingan) -> None:
        parent_id = pertandingan.get_parent_id()
        parent_side = pertandingan.get_parent_side()
        if not parent_id or not parent_side:
            return
        parent = self.cari_pertandingan(parent_id)
        if parent:
            parent.set_peserta(parent_side, pertandingan.get_pemenang(), True)

    def _proses_bye_otomatis(self) -> None:
        """Memajukan peserta otomatis jika lawannya mendapat BYE/kosong."""
        ada_perubahan = True
        while ada_perubahan:  # while loop - Modul 3
            ada_perubahan = False
            for babak in self.__babak:
                for pertandingan in babak:
                    if pertandingan.get_status() != "Menunggu" or not pertandingan.kedua_slot_siap():
                        continue
                    peserta_a = pertandingan.get_peserta_a()
                    peserta_b = pertandingan.get_peserta_b()
                    if bool(peserta_a) == bool(peserta_b):
                        continue
                    pemenang = peserta_a if peserta_a else peserta_b
                    pertandingan.set_bye(str(pemenang))
                    self._teruskan_pemenang(pertandingan)
                    self._catat_riwayat(
                        f"{pertandingan.get_id()} ({pertandingan.nama_babak()}): peserta mendapat BYE dan otomatis maju."
                    )
                    ada_perubahan = True

    def pertandingan_tersedia(self) -> list[Pertandingan]:
        """Mengembalikan pertandingan yang siap menerima skor."""
        tersedia = []
        for pertandingan in self.get_semua_pertandingan():
            if (
                pertandingan.get_status() == "Menunggu"
                and pertandingan.kedua_slot_siap()
                and pertandingan.get_peserta_a()
                and pertandingan.get_peserta_b()
            ):
                tersedia.append(pertandingan)
        return tersedia

    def _refresh_queue(self) -> None:
        """Membangun ulang Queue dari pertandingan yang siap dimainkan."""
        self.__match_queue.clear()
        for pertandingan in self.pertandingan_tersedia():
            self.__match_queue.enqueue(pertandingan.get_id())

    def ambil_pertandingan_berikutnya(self) -> Optional[Pertandingan]:
        """Mengambil pertandingan terdepan dari Queue (FIFO)."""
        while not self.__match_queue.is_empty():
            pertandingan_id = self.__match_queue.dequeue()
            pertandingan = self.cari_pertandingan(pertandingan_id)
            if pertandingan and pertandingan.get_status() == "Menunggu":
                return pertandingan
        return None

    def simpan_hasil(self, pertandingan_id: str, skor_a: int, skor_b: int) -> Pertandingan:
        pertandingan = self.cari_pertandingan(pertandingan_id)
        if not pertandingan:
            raise ValueError("Pertandingan tidak ditemukan.")
        if pertandingan.get_status() != "Menunggu":
            raise ValueError("Hasil pertandingan ini sudah tersimpan atau pertandingan belum tersedia.")
        if not pertandingan.kedua_slot_siap() or not pertandingan.get_peserta_a() or not pertandingan.get_peserta_b():
            raise ValueError("Kedua peserta pertandingan belum tersedia.")
        if skor_a < 0 or skor_b < 0:
            raise ValueError("Skor tidak boleh negatif.")
        if skor_a == skor_b:
            raise ValueError("Skor seri tidak dapat menentukan pemenang. Masukkan skor akhir yang berbeda.")

        # Stack: simpan kondisi sebelum perubahan untuk fitur Undo.
        self.__undo_stack.push(self._buat_snapshot())

        pemenang_id = pertandingan.get_peserta_a() if skor_a > skor_b else pertandingan.get_peserta_b()
        pertandingan.set_hasil(skor_a, skor_b, str(pemenang_id))
        nama_a = self.nama_peserta(pertandingan.get_peserta_a())
        nama_b = self.nama_peserta(pertandingan.get_peserta_b())
        nama_pemenang = self.nama_peserta(pemenang_id)
        self._catat_riwayat(
            f"{pertandingan.get_id()} | {nama_a} {skor_a} - {skor_b} {nama_b} | Pemenang: {nama_pemenang}"
        )
        self._teruskan_pemenang(pertandingan)
        self._proses_bye_otomatis()
        self._refresh_queue()
        return pertandingan

    def _buat_snapshot(self) -> dict[str, Any]:
        return {
            "babak": [[m.to_dict() for m in babak] for babak in self.__babak],
            "riwayat": copy.deepcopy(self.__riwayat),
        }

    def undo_hasil(self) -> bool:
        """Membatalkan satu penyimpanan hasil terakhir menggunakan Stack."""
        if self.__undo_stack.is_empty():
            return False
        snapshot = self.__undo_stack.pop()
        self.__babak = [
            [Pertandingan.from_dict(item) for item in babak]
            for babak in snapshot["babak"]
        ]
        self.__riwayat = snapshot["riwayat"]
        self._refresh_queue()
        return True

    def nama_peserta(self, peserta_id: Optional[str]) -> str:
        peserta = self.cari_peserta(peserta_id)
        return peserta.get_nama() if peserta else "Belum ditentukan"

    def teks_pertandingan(self, pertandingan: Pertandingan) -> str:
        return (
            f"{pertandingan.get_id()} | {pertandingan.nama_babak()} | "
            f"{self.nama_peserta(pertandingan.get_peserta_a())} vs "
            f"{self.nama_peserta(pertandingan.get_peserta_b())}"
        )

    def juara(self) -> Optional[Peserta]:
        if not self.__babak:
            return None
        final = self.__babak[-1][0]
        if final.get_status() not in ("Selesai", "BYE"):
            return None
        return self.cari_peserta(final.get_pemenang())

    def reset_bagan(self) -> None:
        self.__babak = []
        self.__riwayat = []
        self.__undo_stack.clear()
        self.__match_queue.clear()

    def _catat_riwayat(self, pesan: str) -> None:
        self.__riwayat.append({"waktu": waktu_sekarang(), "pesan": pesan})

    def to_dict(self) -> dict[str, Any]:
        """Mengubah data turnamen menjadi dictionary yang aman untuk JSON."""
        return dict(
            id=self.get_id(),
            nama=self.__nama,
            kategori=self.__kategori,
            peserta=[p.to_dict() for p in self.__peserta],
            babak=[[m.to_dict() for m in babak] for babak in self.__babak],
            riwayat=self.__riwayat,
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Turnamen":
        obj = cls(
            str(data.get("id", "T001")),
            str(data.get("nama", "MatchBracket")),
            str(data.get("kategori", "Olahraga")),
        )
        obj.__peserta = [Peserta.from_dict(p) for p in data.get("peserta", [])]
        obj.__babak = [
            [Pertandingan.from_dict(m) for m in babak]
            for babak in data.get("babak", [])
        ]
        obj.__riwayat = list(data.get("riwayat", []))
        obj._refresh_queue()
        return obj


# ================================================================
# MODUL 8 - GUI INTERAKTIF DENGAN TKINTER
# ================================================================

class MatchBracketApp:
    """GUI MatchBracket dengan dashboard, navigasi, bagan visual, dan event handling."""

    COLORS = {
        "nav": "#14243A",
        "nav_hover": "#213852",
        "nav_active": "#2D5B86",
        "bg": "#F3F6FA",
        "surface": "#FFFFFF",
        "text": "#172B4D",
        "muted": "#64748B",
        "border": "#E2E8F0",
        "blue": "#2563EB",
        "blue_light": "#DBEAFE",
        "green": "#15803D",
        "green_light": "#DCFCE7",
        "orange": "#C2410C",
        "orange_light": "#FFEDD5",
        "red": "#B91C1C",
        "red_light": "#FEE2E2",
        "purple": "#6D28D9",
        "purple_light": "#EDE9FE",
    }

    NAV_ITEMS = [
        ("dashboard", "⌂", "Dashboard"),
        ("peserta", "♙", "Peserta"),
        ("pertandingan", "⚑", "Pertandingan"),
        ("bagan", "⌘", "Bagan Turnamen"),
        ("riwayat", "◷", "Riwayat"),
    ]

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1280x820")
        self.root.minsize(1060, 700)
        self.root.configure(bg=self.COLORS["bg"])

        self.turnamen = self._muat_data()
        self.current_page = "dashboard"
        self.selected_match_id: Optional[str] = None
        self.nav_buttons: dict[str, tk.Button] = {}

        self._atur_style()
        self._buat_shell()
        self.show_page("dashboard")
        self.root.protocol("WM_DELETE_WINDOW", self._saat_tutup)
        self.root.bind("<Control-s>", lambda _event: self._simpan_data())
        self.root.bind("<F5>", lambda _event: self.show_page(self.current_page))

    # ------------------------------------------------------------
    # Penyimpanan data
    # ------------------------------------------------------------
    def _muat_data(self) -> Turnamen:
        if DATA_FILE.exists():
            try:
                with DATA_FILE.open("r", encoding="utf-8") as file:
                    return Turnamen.from_dict(json.load(file))
            except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                messagebox.showwarning(
                    "Data tidak dapat dibaca",
                    f"Data lama tidak dapat dimuat. Aplikasi akan membuat turnamen baru.\n\n{exc}",
                )
        return Turnamen("T001", "Turnamen Baru", "Olahraga")

    def _simpan_data(self) -> bool:
        """Simpan data secara aman; file lama tidak ditimpa jika serialisasi gagal."""
        try:
            # Serialisasi lebih dahulu agar kesalahan struktur data terdeteksi
            # sebelum file penyimpanan utama disentuh.
            isi_json = json.dumps(
                self.turnamen.to_dict(), ensure_ascii=False, indent=4
            )
            file_sementara = DATA_FILE.with_suffix(DATA_FILE.suffix + ".tmp")
            file_sementara.write_text(isi_json, encoding="utf-8")
            file_sementara.replace(DATA_FILE)
            self._set_status("Semua perubahan berhasil disimpan.")
            return True
        except (OSError, TypeError, ValueError) as exc:
            messagebox.showerror(
                "Gagal menyimpan",
                f"Data tidak dapat disimpan.\n\n{exc}\n\n"
                "Data yang sudah ada tidak akan ditimpa jika proses serialisasi gagal.",
            )
            return False

    def _saat_tutup(self) -> None:
        # Jendela hanya ditutup setelah penyimpanan berhasil.
        if self._simpan_data():
            self.root.destroy()

    def _set_status(self, pesan: str) -> None:
        if hasattr(self, "status_var"):
            self.status_var.set(pesan)

    # ------------------------------------------------------------
    # Style dan layout utama
    # ------------------------------------------------------------
    def _atur_style(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=31, font=("Segoe UI", 9), background="#FFFFFF", fieldbackground="#FFFFFF")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#EAF0F6", foreground="#243B53")
        style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#172B4D")])
        style.configure("TCombobox", padding=6)
        style.configure("Horizontal.TProgressbar", troughcolor="#E2E8F0", background="#2563EB", thickness=11)

    def _buat_shell(self) -> None:
        shell = tk.Frame(self.root, bg=self.COLORS["bg"])
        shell.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(shell, bg=self.COLORS["nav"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=self.COLORS["nav"])
        brand.pack(fill="x", padx=18, pady=(25, 30))
        tk.Label(brand, text="🏆  MATCHBRACKET", bg=self.COLORS["nav"], fg="white", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(brand, text="TOURNAMENT MANAGER", bg=self.COLORS["nav"], fg="#AFC3D8", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(5, 0))

        tk.Label(self.sidebar, text="MENU UTAMA", bg=self.COLORS["nav"], fg="#8298B0", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=20, pady=(0, 8))
        for key, icon, label in self.NAV_ITEMS:
            button = tk.Button(
                self.sidebar,
                text=f"{icon}   {label}",
                command=lambda page=key: self.show_page(page),
                anchor="w", padx=18, pady=11, bd=0, relief="flat",
                bg=self.COLORS["nav"], fg="#DCE7F2", activebackground=self.COLORS["nav_hover"],
                activeforeground="white", font=("Segoe UI", 10), cursor="hand2",
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = button

        spacer = tk.Frame(self.sidebar, bg=self.COLORS["nav"])
        spacer.pack(fill="both", expand=True)
        tk.Button(
            self.sidebar, text="＋  Turnamen Baru", command=self.turnamen_baru,
            anchor="w", padx=18, pady=11, bd=0, bg="#244766", fg="white",
            activebackground="#315B7E", activeforeground="white", font=("Segoe UI", 9, "bold"), cursor="hand2",
        ).pack(fill="x", padx=10, pady=(8, 4))
        tk.Label(self.sidebar, text="MatchBracket  •  v2.0", bg=self.COLORS["nav"], fg="#8298B0", font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=16)

        self.main_area = tk.Frame(shell, bg=self.COLORS["bg"])
        self.main_area.pack(side="left", fill="both", expand=True)

        topbar = tk.Frame(self.main_area, bg="white", height=68, highlightthickness=1, highlightbackground=self.COLORS["border"])
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        self.page_title_var = tk.StringVar(value="Dashboard")
        self.page_subtitle_var = tk.StringVar(value="Ringkasan aktivitas turnamen")
        title_box = tk.Frame(topbar, bg="white")
        title_box.pack(side="left", padx=25, pady=10)
        tk.Label(title_box, textvariable=self.page_title_var, bg="white", fg=self.COLORS["text"], font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(title_box, textvariable=self.page_subtitle_var, bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(anchor="w")

        tools = tk.Frame(topbar, bg="white")
        tools.pack(side="right", padx=18)
        self._make_button(tools, "📂 Buka Backup", self.buka_backup, kind="secondary").pack(side="left", padx=4)
        self._make_button(tools, "⬇ Export", self.export_data, kind="secondary").pack(side="left", padx=4)
        self._make_button(tools, "💾 Simpan", self._simpan_data, kind="primary").pack(side="left", padx=4)

        self.content = tk.Frame(self.main_area, bg=self.COLORS["bg"])
        self.content.pack(fill="both", expand=True, padx=24, pady=(18, 8))

        footer = tk.Frame(self.main_area, bg=self.COLORS["bg"])
        footer.pack(fill="x", padx=24, pady=(0, 8))
        self.status_var = tk.StringVar(value="Siap digunakan.")
        tk.Label(footer, textvariable=self.status_var, bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 8), anchor="w").pack(side="left")
        tk.Label(footer, text="Ctrl + S  Simpan     •     F5  Refresh", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(side="right")

    def _make_button(self, parent: tk.Widget, text: str, command, kind: str = "primary") -> tk.Button:
        if kind == "primary":
            bg, fg, active = self.COLORS["blue"], "white", "#1D4ED8"
        elif kind == "danger":
            bg, fg, active = self.COLORS["red_light"], self.COLORS["red"], "#FECACA"
        else:
            bg, fg, active = "#EAF0F6", self.COLORS["text"], "#DCE6F0"
        return tk.Button(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=active, activeforeground=fg, bd=0,
            padx=12, pady=8, font=("Segoe UI", 9, "bold"), cursor="hand2",
            relief="flat",
        )

    def _card(self, parent: tk.Widget, title: str, value: str, note: str, accent: str) -> tk.Frame:
        card = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=self.COLORS["border"])
        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        inner = tk.Frame(card, bg="white")
        inner.pack(fill="both", expand=True, padx=16, pady=13)
        tk.Label(inner, text=title.upper(), bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(inner, text=value, bg="white", fg=self.COLORS["text"], font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(5, 0))
        tk.Label(inner, text=note, bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))
        return card

    def _panel(self, parent: tk.Widget, title: str) -> tk.Frame:
        panel = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=self.COLORS["border"])
        tk.Label(panel, text=title, bg="white", fg=self.COLORS["text"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(13, 8))
        return panel

    def show_page(self, page: str) -> None:
        self.current_page = page
        labels = {
            "dashboard": ("Dashboard", "Ringkasan aktivitas turnamen"),
            "peserta": ("Manajemen Peserta", "Tambah, cari, dan kelola peserta turnamen"),
            "pertandingan": ("Pertandingan", "Kelola jadwal dan masukkan hasil pertandingan"),
            "bagan": ("Bagan Turnamen", "Lihat alur eliminasi dan klik pertandingan untuk input skor"),
            "riwayat": ("Riwayat Aktivitas", "Semua perubahan dan hasil pertandingan"),
        }
        self.page_title_var.set(labels[page][0])
        self.page_subtitle_var.set(labels[page][1])
        for key, button in self.nav_buttons.items():
            button.configure(bg=self.COLORS["nav_active"] if key == page else self.COLORS["nav"], fg="white" if key == page else "#DCE7F2")
        for widget in self.content.winfo_children():
            widget.destroy()
        if page == "dashboard":
            self._build_dashboard()
        elif page == "peserta":
            self._build_participants()
        elif page == "pertandingan":
            self._build_matches()
        elif page == "bagan":
            self._build_bracket()
        elif page == "riwayat":
            self._build_history()

    # ------------------------------------------------------------
    # DASHBOARD
    # ------------------------------------------------------------
    def _build_dashboard(self) -> None:
        title_row = tk.Frame(self.content, bg=self.COLORS["bg"])
        title_row.pack(fill="x", pady=(0, 14))
        tk.Label(title_row, text=self.turnamen.get_nama(), bg=self.COLORS["bg"], fg=self.COLORS["text"], font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(title_row, text=f"Kategori: {self.turnamen.get_kategori()}     •     Dibuat dan dikelola melalui MatchBracket", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        self._make_button(title_row, "✎ Edit Turnamen", self.edit_info_turnamen, kind="secondary").pack(side="right", anchor="e")

        peserta = self.turnamen.get_peserta()
        semua_match = self.turnamen.get_semua_pertandingan()
        selesai = sum(1 for m in semua_match if m.get_status() in ("Selesai", "BYE"))
        tersedia = self.turnamen.pertandingan_tersedia()
        juara = self.turnamen.juara()

        stats = tk.Frame(self.content, bg=self.COLORS["bg"])
        stats.pack(fill="x")
        cards = [
            ("Total Peserta", str(len(peserta)), "Peserta terdaftar", self.COLORS["blue"]),
            ("Total Match", str(len(semua_match)), "Seluruh babak", self.COLORS["purple"]),
            ("Match Selesai", str(selesai), "Termasuk BYE", self.COLORS["green"]),
            ("Status Juara", juara.get_nama() if juara else "Belum ada", "Pemenang turnamen", self.COLORS["orange"]),
        ]
        for index, data in enumerate(cards):
            card = self._card(stats, *data)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 7, 0 if index == 3 else 7))
            stats.columnconfigure(index, weight=1)

        lower = tk.Frame(self.content, bg=self.COLORS["bg"])
        lower.pack(fill="both", expand=True, pady=15)
        left = self._panel(lower, "Aksi Cepat")
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        quick = tk.Frame(left, bg="white")
        quick.pack(fill="x", padx=14, pady=6)
        self._make_button(quick, "＋ Tambah Peserta", lambda: self.show_page("peserta"), "primary").pack(fill="x", pady=5)
        self._make_button(quick, "⚑ Buat Bagan Turnamen", self.buat_bagan, "secondary").pack(fill="x", pady=5)
        self._make_button(quick, "▶ Input Hasil Pertandingan", lambda: self.show_page("pertandingan"), "secondary").pack(fill="x", pady=5)
        self._make_button(quick, "⌘ Lihat Bagan Visual", lambda: self.show_page("bagan"), "secondary").pack(fill="x", pady=5)
        progress_box = tk.Frame(left, bg="white")
        progress_box.pack(fill="x", padx=15, pady=(14, 10))
        tk.Label(progress_box, text="PROGRES TURNAMEN", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        progress = (selesai / len(semua_match) * 100) if semua_match else 0
        tk.Label(progress_box, text=f"{progress:.0f}% selesai", bg="white", fg=self.COLORS["text"], font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(4, 5))
        bar = ttk.Progressbar(progress_box, maximum=100, value=progress)
        bar.pack(fill="x")
        tk.Label(progress_box, text=f"{selesai} dari {len(semua_match)} pertandingan telah diproses", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(anchor="w", pady=(5, 0))

        right = self._panel(lower, "Pertandingan Berikutnya")
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        if tersedia:
            match = tersedia[0]
            box = tk.Frame(right, bg="#EFF6FF", highlightthickness=1, highlightbackground="#BFDBFE")
            box.pack(fill="x", padx=15, pady=10)
            tk.Label(box, text=f"{match.nama_babak().upper()}  •  {match.get_id()}", bg="#EFF6FF", fg=self.COLORS["blue"], font=("Segoe UI", 8, "bold")).pack(pady=(14, 7))
            tk.Label(box, text=self.turnamen.nama_peserta(match.get_peserta_a()), bg="#EFF6FF", fg=self.COLORS["text"], font=("Segoe UI", 12, "bold")).pack()
            tk.Label(box, text="VS", bg="#EFF6FF", fg=self.COLORS["muted"], font=("Segoe UI", 9, "bold")).pack(pady=3)
            tk.Label(box, text=self.turnamen.nama_peserta(match.get_peserta_b()), bg="#EFF6FF", fg=self.COLORS["text"], font=("Segoe UI", 12, "bold")).pack()
            self._make_button(right, "Input Skor Sekarang", lambda mid=match.get_id(): self.buka_dialog_skor(mid), "primary").pack(anchor="e", padx=15, pady=(4, 14))
        elif not self.turnamen.get_babak():
            tk.Label(right, text="Bagan belum dibuat.\nTambahkan minimal dua peserta, lalu buat bagan turnamen.", bg="white", fg=self.COLORS["muted"], justify="center", font=("Segoe UI", 10)).pack(expand=True, pady=30)
            self._make_button(right, "Buat Bagan", self.buat_bagan, "primary").pack(pady=(0, 18))
        else:
            tk.Label(right, text="Tidak ada pertandingan yang menunggu.\nTurnamen telah selesai atau menunggu hasil babak sebelumnya.", bg="white", fg=self.COLORS["muted"], justify="center", font=("Segoe UI", 10)).pack(expand=True, pady=30)

        recent = self._panel(self.content, "Aktivitas Terbaru")
        recent.pack(fill="both", expand=True)
        entries = self.turnamen.get_riwayat()[-5:][::-1]
        if not entries:
            tk.Label(recent, text="Belum ada aktivitas. Tambahkan peserta untuk memulai.", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=15, pady=14)
        else:
            for item in entries:
                line = tk.Frame(recent, bg="white")
                line.pack(fill="x", padx=15, pady=4)
                tk.Label(line, text=item.get("waktu", ""), bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8), width=19, anchor="w").pack(side="left")
                tk.Label(line, text=item.get("pesan", ""), bg="white", fg=self.COLORS["text"], font=("Segoe UI", 9), anchor="w", wraplength=690).pack(side="left", fill="x", expand=True)

    # ------------------------------------------------------------
    # PESERTA
    # ------------------------------------------------------------
    def _build_participants(self) -> None:
        locked = bool(self.turnamen.get_babak())
        intro = tk.Frame(self.content, bg=self.COLORS["bg"])
        intro.pack(fill="x", pady=(0, 12))
        tk.Label(intro, text=f"{len(self.turnamen.get_peserta())} peserta terdaftar", bg=self.COLORS["bg"], fg=self.COLORS["text"], font=("Segoe UI", 12, "bold")).pack(side="left")
        if locked:
            tk.Label(intro, text="Daftar terkunci karena bagan sudah dibuat. Reset bagan untuk mengubah peserta.", bg=self.COLORS["orange_light"], fg=self.COLORS["orange"], font=("Segoe UI", 8, "bold"), padx=10, pady=6).pack(side="right")

        form = self._panel(self.content, "Tambah Peserta Baru")
        form.pack(fill="x", pady=(0, 12))
        row = tk.Frame(form, bg="white")
        row.pack(fill="x", padx=14, pady=(0, 14))
        self.var_nama_peserta = tk.StringVar()
        self.var_asal_peserta = tk.StringVar()
        self.var_unggulan = tk.BooleanVar(value=False)
        tk.Label(row, text="Nama peserta", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w")
        tk.Label(row, text="Asal tim / instansi", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.entry_nama_peserta = ttk.Entry(row, textvariable=self.var_nama_peserta, width=34)
        self.entry_nama_peserta.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        ttk.Entry(row, textvariable=self.var_asal_peserta, width=30).grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=(5, 0))
        ttk.Checkbutton(row, text="Peserta unggulan", variable=self.var_unggulan).grid(row=1, column=2, padx=14)
        self._make_button(row, "＋ Tambahkan", self.tambah_peserta, "primary").grid(row=1, column=3, padx=(5, 0))
        row.columnconfigure(0, weight=2)
        row.columnconfigure(1, weight=2)
        self.entry_nama_peserta.bind("<Return>", lambda _event: self.tambah_peserta())
        if locked:
            self.entry_nama_peserta.configure(state="disabled")
            for child in row.winfo_children():
                if isinstance(child, ttk.Entry) or isinstance(child, ttk.Checkbutton):
                    child.configure(state="disabled")

        list_panel = self._panel(self.content, "Daftar Peserta")
        list_panel.pack(fill="both", expand=True)
        toolbar = tk.Frame(list_panel, bg="white")
        toolbar.pack(fill="x", padx=14, pady=(0, 8))
        self.var_cari_peserta = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.var_cari_peserta, width=32)
        search.pack(side="left")
        tk.Label(toolbar, text="Cari nama atau asal peserta", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(side="left", padx=8)
        self._make_button(toolbar, "Hapus Terpilih", self.hapus_peserta, "danger").pack(side="right", padx=4)
        self._make_button(toolbar, "Reset Bagan", self.reset_bagan, "secondary").pack(side="right", padx=4)
        self._make_button(toolbar, "Buat Bagan Turnamen", self.buat_bagan, "primary").pack(side="right", padx=4)

        columns = ("id", "nama", "asal", "status")
        self.tree_peserta = ttk.Treeview(list_panel, columns=columns, show="headings", selectmode="browse")
        for col, heading, width in (("id", "ID", 100), ("nama", "Nama Peserta", 300), ("asal", "Asal Tim / Instansi", 280), ("status", "Status", 140)):
            self.tree_peserta.heading(col, text=heading)
            self.tree_peserta.column(col, width=width, anchor="w")
        self.tree_peserta.tag_configure("seed", foreground=self.COLORS["purple"])
        scroll = ttk.Scrollbar(list_panel, orient="vertical", command=self.tree_peserta.yview)
        self.tree_peserta.configure(yscrollcommand=scroll.set)
        self.tree_peserta.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=(0, 14))
        scroll.pack(side="right", fill="y", padx=(0, 14), pady=(0, 14))
        self.var_cari_peserta.trace_add("write", lambda *_args: self._refresh_tree_peserta())
        self._refresh_tree_peserta()

    def _refresh_tree_peserta(self) -> None:
        if not hasattr(self, "tree_peserta") or not self.tree_peserta.winfo_exists():
            return
        query = self.var_cari_peserta.get().strip().casefold() if hasattr(self, "var_cari_peserta") else ""
        for item in self.tree_peserta.get_children():
            self.tree_peserta.delete(item)
        daftar = sorted(self.turnamen.get_peserta(), key=lambda p: p.get_nama().casefold())
        for peserta in daftar:
            if query and query not in peserta.get_nama().casefold() and query not in peserta.get_asal().casefold():
                continue
            self.tree_peserta.insert("", "end", iid=peserta.get_id(), values=(
                peserta.get_id(), peserta.get_nama(), peserta.get_asal(),
                "★ Unggulan" if peserta.get_unggulan() else "Reguler",
            ), tags=("seed",) if peserta.get_unggulan() else ())

    def tambah_peserta(self) -> None:
        try:
            peserta = self.turnamen.tambah_peserta(
                self.var_nama_peserta.get(), self.var_asal_peserta.get(), self.var_unggulan.get()
            )
        except ValueError as exc:
            messagebox.showwarning("Input belum valid", str(exc))
            return
        self.var_nama_peserta.set("")
        self.var_asal_peserta.set("")
        self.var_unggulan.set(False)
        self._simpan_data()
        self._set_status(f"Peserta {peserta.get_nama()} berhasil ditambahkan.")
        self.show_page("peserta")
        self.entry_nama_peserta.focus_set()

    def hapus_peserta(self) -> None:
        selected = self.tree_peserta.selection() if hasattr(self, "tree_peserta") else ()
        if not selected:
            messagebox.showinfo("Pilih peserta", "Pilih satu peserta yang ingin dihapus.")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus peserta yang dipilih?"):
            return
        try:
            self.turnamen.hapus_peserta(selected[0])
        except ValueError as exc:
            messagebox.showwarning("Tidak dapat menghapus", str(exc))
            return
        self._simpan_data()
        self.show_page("peserta")

    # ------------------------------------------------------------
    # PERTANDINGAN DAN INPUT SKOR
    # ------------------------------------------------------------
    def _build_matches(self) -> None:
        top = tk.Frame(self.content, bg=self.COLORS["bg"])
        top.pack(fill="x", pady=(0, 12))
        tersedia = self.turnamen.pertandingan_tersedia()
        tk.Label(top, text=f"{len(tersedia)} pertandingan siap dimainkan", bg=self.COLORS["bg"], fg=self.COLORS["text"], font=("Segoe UI", 12, "bold")).pack(side="left")
        self._make_button(top, "↶ Undo Hasil", self.undo_hasil, "secondary").pack(side="right", padx=4)
        self._make_button(top, "▶ Ambil Berikutnya (Queue)", self.ambil_match_queue, "primary").pack(side="right", padx=4)

        panel = self._panel(self.content, "Daftar Pertandingan")
        panel.pack(fill="both", expand=True)
        filters = tk.Frame(panel, bg="white")
        filters.pack(fill="x", padx=14, pady=(0, 8))
        self.var_filter_match = tk.StringVar(value="Semua Status")
        self.var_cari_match = tk.StringVar()
        ttk.Entry(filters, textvariable=self.var_cari_match, width=32).pack(side="left")
        ttk.Combobox(filters, textvariable=self.var_filter_match, state="readonly", width=19, values=("Semua Status", "Menunggu", "Selesai", "BYE")).pack(side="left", padx=8)
        tk.Label(filters, text="Pilih pertandingan lalu klik Input Skor atau klik dua kali pada baris.", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(side="left", padx=8)
        self._make_button(filters, "Input Skor", self.skor_match_terpilih, "primary").pack(side="right")

        cols = ("id", "babak", "peserta_a", "skor", "peserta_b", "status")
        self.tree_match = ttk.Treeview(panel, columns=cols, show="headings", selectmode="browse")
        headers = (("id", "ID", 85), ("babak", "Babak", 100), ("peserta_a", "Peserta A", 210), ("skor", "Skor", 100), ("peserta_b", "Peserta B", 210), ("status", "Status", 110))
        for col, label, width in headers:
            self.tree_match.heading(col, text=label)
            self.tree_match.column(col, width=width, anchor="w")
        self.tree_match.tag_configure("done", foreground=self.COLORS["green"])
        self.tree_match.tag_configure("pending", foreground=self.COLORS["blue"])
        self.tree_match.tag_configure("bye", foreground=self.COLORS["purple"])
        scroll = ttk.Scrollbar(panel, orient="vertical", command=self.tree_match.yview)
        self.tree_match.configure(yscrollcommand=scroll.set)
        self.tree_match.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=(0, 14))
        scroll.pack(side="right", fill="y", padx=(0, 14), pady=(0, 14))
        self.tree_match.bind("<Double-1>", lambda _event: self.skor_match_terpilih())
        self.var_cari_match.trace_add("write", lambda *_args: self._refresh_tree_match())
        self.var_filter_match.trace_add("write", lambda *_args: self._refresh_tree_match())
        self._refresh_tree_match()

    def _refresh_tree_match(self) -> None:
        if not hasattr(self, "tree_match") or not self.tree_match.winfo_exists():
            return
        for item in self.tree_match.get_children():
            self.tree_match.delete(item)
        query = self.var_cari_match.get().strip().casefold()
        filter_status = self.var_filter_match.get()
        for match in self.turnamen.get_semua_pertandingan():
            nama_a = self.turnamen.nama_peserta(match.get_peserta_a())
            nama_b = self.turnamen.nama_peserta(match.get_peserta_b())
            searchable = f"{match.get_id()} {match.nama_babak()} {nama_a} {nama_b}".casefold()
            if query and query not in searchable:
                continue
            if filter_status != "Semua Status" and match.get_status() != filter_status:
                continue
            score = "-"
            if match.get_skor_a() is not None and match.get_skor_b() is not None:
                score = f"{match.get_skor_a()} - {match.get_skor_b()}"
            tag = "done" if match.get_status() == "Selesai" else "bye" if match.get_status() == "BYE" else "pending"
            self.tree_match.insert("", "end", iid=match.get_id(), values=(match.get_id(), match.nama_babak(), nama_a, score, nama_b, match.get_status()), tags=(tag,))

    def _selected_match_id(self) -> Optional[str]:
        if hasattr(self, "tree_match") and self.tree_match.winfo_exists():
            selected = self.tree_match.selection()
            if selected:
                return selected[0]
        return self.selected_match_id

    def skor_match_terpilih(self) -> None:
        match_id = self._selected_match_id()
        if not match_id:
            messagebox.showinfo("Pilih pertandingan", "Pilih pertandingan yang ingin diberi skor.")
            return
        self.buka_dialog_skor(match_id)

    def buka_dialog_skor(self, pertandingan_id: str) -> None:
        match = self.turnamen.cari_pertandingan(pertandingan_id)
        if not match:
            messagebox.showerror("Pertandingan tidak ditemukan", "Data pertandingan tidak tersedia.")
            return
        if match.get_status() != "Menunggu":
            messagebox.showinfo("Pertandingan tidak tersedia", f"Status pertandingan: {match.get_status()}.")
            return
        if not match.kedua_slot_siap() or not match.get_peserta_a() or not match.get_peserta_b():
            messagebox.showinfo("Peserta belum lengkap", "Pertandingan belum memiliki dua peserta.")
            return

        nama_a = self.turnamen.nama_peserta(match.get_peserta_a())
        nama_b = self.turnamen.nama_peserta(match.get_peserta_b())
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Input Skor - {pertandingan_id}")
        dialog.geometry("520x430")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.COLORS["bg"])

        header = tk.Frame(dialog, bg=self.COLORS["nav"], padx=20, pady=18)
        header.pack(fill="x")
        tk.Label(header, text=f"{match.nama_babak().upper()}  •  {pertandingan_id}", bg=self.COLORS["nav"], fg="#BBD1E5", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(header, text="Input Hasil Pertandingan", bg=self.COLORS["nav"], fg="white", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(4, 0))

        body = tk.Frame(dialog, bg=self.COLORS["bg"], padx=22, pady=18)
        body.pack(fill="both", expand=True)
        tk.Label(body, text=nama_a, bg=self.COLORS["bg"], fg=self.COLORS["text"], font=("Segoe UI", 11, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 7))
        tk.Label(body, text="VS", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 8, "bold")).grid(row=1, column=0, columnspan=2, pady=3)
        tk.Label(body, text=nama_b, bg=self.COLORS["bg"], fg=self.COLORS["text"], font=("Segoe UI", 11, "bold")).grid(row=2, column=0, columnspan=2, pady=(7, 15))

        tk.Label(body, text=f"Skor {nama_a}", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 9, "bold")).grid(row=3, column=0, padx=8)
        tk.Label(body, text=f"Skor {nama_b}", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 9, "bold")).grid(row=3, column=1, padx=8)
        score_a = tk.StringVar()
        score_b = tk.StringVar()
        entry_a = ttk.Entry(body, textvariable=score_a, width=14, justify="center", font=("Segoe UI", 16, "bold"))
        entry_b = ttk.Entry(body, textvariable=score_b, width=14, justify="center", font=("Segoe UI", 16, "bold"))
        entry_a.grid(row=4, column=0, padx=8, pady=7, ipady=6)
        entry_b.grid(row=4, column=1, padx=8, pady=7, ipady=6)
        winner_text = tk.StringVar(value="Masukkan kedua skor untuk melihat prediksi pemenang.")
        winner_label = tk.Label(body, textvariable=winner_text, bg="#EAF0F6", fg=self.COLORS["text"], padx=10, pady=10, font=("Segoe UI", 9, "bold"), wraplength=440)
        winner_label.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 5))

        def preview(*_args) -> None:
            try:
                a = int(score_a.get())
                b = int(score_b.get())
                if a < 0 or b < 0:
                    winner_text.set("Skor tidak boleh negatif.")
                elif a == b:
                    winner_text.set("Skor seri. Masukkan skor akhir yang berbeda untuk menentukan pemenang.")
                else:
                    winner_text.set(f"🏆 Prediksi pemenang: {nama_a if a > b else nama_b}")
            except ValueError:
                winner_text.set("Masukkan skor berupa bilangan bulat pada kedua kolom.")

        score_a.trace_add("write", preview)
        score_b.trace_add("write", preview)

        actions = tk.Frame(body, bg=self.COLORS["bg"])
        actions.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        self._make_button(actions, "Batal", dialog.destroy, "secondary").pack(side="right", padx=(6, 0))

        def save_score() -> None:
            try:
                a = validasi_skor(score_a.get())
                b = validasi_skor(score_b.get())
                result = self.turnamen.simpan_hasil(pertandingan_id, a, b)
            except ValueError as exc:
                messagebox.showwarning("Skor belum valid", str(exc), parent=dialog)
                return
            winner = self.turnamen.nama_peserta(result.get_pemenang())
            self._simpan_data()
            dialog.destroy()
            self.show_page(self.current_page)
            messagebox.showinfo("Hasil tersimpan", f"Pemenang pertandingan: {winner}")

        self._make_button(actions, "Simpan Hasil", save_score, "primary").pack(side="right")
        entry_a.focus_set()
        entry_b.bind("<Return>", lambda _event: save_score())

    def ambil_match_queue(self) -> None:
        match = self.turnamen.ambil_pertandingan_berikutnya()
        if not match:
            messagebox.showinfo("Queue kosong", "Belum ada pertandingan yang siap dimainkan.")
            return
        self.selected_match_id = match.get_id()
        self._set_status(f"Queue FIFO memilih {match.get_id()} sebagai pertandingan berikutnya.")
        self.buka_dialog_skor(match.get_id())

    def undo_hasil(self) -> None:
        if not messagebox.askyesno("Undo Hasil", "Batalkan hasil pertandingan terakhir? Perubahan babak terkait juga akan dikembalikan."):
            return
        if not self.turnamen.undo_hasil():
            messagebox.showinfo("Undo", "Belum ada hasil pertandingan yang dapat dibatalkan.")
            return
        self._simpan_data()
        self._set_status("Hasil terakhir berhasil dibatalkan menggunakan Stack (LIFO).")
        self.show_page(self.current_page)

    # ------------------------------------------------------------
    # BAGAN VISUAL INTERAKTIF
    # ------------------------------------------------------------
    def _build_bracket(self) -> None:
        toolbar = tk.Frame(self.content, bg=self.COLORS["bg"])
        toolbar.pack(fill="x", pady=(0, 10))
        tk.Label(toolbar, text="Klik kartu pertandingan yang masih menunggu untuk memasukkan skor.", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 9)).pack(side="left")
        self._make_button(toolbar, "↶ Undo", self.undo_hasil, "secondary").pack(side="right", padx=4)
        self._make_button(toolbar, "⟳ Refresh Bagan", lambda: self.show_page("bagan"), "secondary").pack(side="right", padx=4)

        panel = tk.Frame(self.content, bg="white", highlightthickness=1, highlightbackground=self.COLORS["border"])
        panel.pack(fill="both", expand=True)
        legend = tk.Frame(panel, bg="white")
        legend.pack(fill="x", padx=14, pady=10)
        for color, label in (("#DBEAFE", "Menunggu"), ("#DCFCE7", "Selesai"), ("#EDE9FE", "BYE")):
            chip = tk.Frame(legend, bg=color, width=13, height=13)
            chip.pack(side="left", padx=(0, 5))
            chip.pack_propagate(False)
            tk.Label(legend, text=label, bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(side="left", padx=(0, 15))
        canvas_frame = tk.Frame(panel, bg="white")
        canvas_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.bracket_canvas = tk.Canvas(canvas_frame, bg="#FAFCFF", highlightthickness=0)
        xscroll = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.bracket_canvas.xview)
        yscroll = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.bracket_canvas.yview)
        self.bracket_canvas.configure(xscrollcommand=xscroll.set, yscrollcommand=yscroll.set)
        self.bracket_canvas.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        canvas_frame.rowconfigure(0, weight=1)
        canvas_frame.columnconfigure(0, weight=1)
        self._draw_bracket()
        self.bracket_canvas.bind("<MouseWheel>", lambda event: self.bracket_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units"))

    def _draw_bracket(self) -> None:
        canvas = self.bracket_canvas
        canvas.delete("all")
        rounds = self.turnamen.get_babak()
        if not rounds:
            canvas.create_text(380, 210, text="Bagan turnamen belum dibuat", fill=self.COLORS["muted"], font=("Segoe UI", 16, "bold"))
            canvas.create_text(380, 245, text="Tambahkan minimal dua peserta, lalu pilih 'Buat Bagan Turnamen'.", fill=self.COLORS["muted"], font=("Segoe UI", 10))
            canvas.configure(scrollregion=(0, 0, 780, 470))
            return

        card_w, card_h, round_gap, vertical_gap = 260, 98, 105, 168
        left, center_top = 35, 100
        total_h = max(520, center_top + max(1, len(rounds[0])) * vertical_gap + 100)
        total_w = left * 2 + len(rounds) * card_w + max(0, len(rounds) - 1) * round_gap
        x_positions: list[float] = []
        centers: dict[str, tuple[float, float]] = {}
        for round_index, matches in enumerate(rounds):
            x = left + round_index * (card_w + round_gap)
            x_positions.append(x)
            canvas.create_text(x, 28, text=self._nama_babak_ui(round_index, len(rounds)), anchor="w", fill=self.COLORS["text"], font=("Segoe UI", 10, "bold"))
            for index, match in enumerate(matches):
                center_y = center_top + (((index + 0.5) * (2 ** round_index)) - 0.5) * vertical_gap
                centers[match.get_id()] = (x, center_y)

        # Gambar garis penghubung terlebih dahulu agar berada di belakang kartu.
        for matches in rounds:
            for match in matches:
                parent_id = match.get_parent_id()
                if parent_id and parent_id in centers:
                    child_x, child_y = centers[match.get_id()]
                    parent_x, parent_y = centers[parent_id]
                    start_x = child_x + card_w
                    end_x = parent_x
                    middle_x = (start_x + end_x) / 2
                    canvas.create_line(start_x, child_y, middle_x, child_y, middle_x, parent_y, end_x, parent_y, fill="#9FB2C7", width=2, smooth=True)

        for round_index, matches in enumerate(rounds):
            x = x_positions[round_index]
            for match in matches:
                _x, center_y = centers[match.get_id()]
                y1, y2 = center_y - card_h / 2, center_y + card_h / 2
                status = match.get_status()
                if status == "Selesai":
                    fill, outline, status_text = "#F0FDF4", "#86EFAC", "SELESAI"
                elif status == "BYE":
                    fill, outline, status_text = "#F5F3FF", "#C4B5FD", "BYE"
                elif match in self.turnamen.pertandingan_tersedia():
                    fill, outline, status_text = "#EFF6FF", "#93C5FD", "SIAP DIMAINKAN"
                else:
                    fill, outline, status_text = "#F8FAFC", "#CBD5E1", "MENUNGGU"
                tag = f"card_{match.get_id()}"
                canvas.create_rectangle(x, y1, x + card_w, y2, fill=fill, outline=outline, width=2, tags=(tag, "match_card", f"outline_{match.get_id()}"))
                canvas.create_text(x + 12, y1 + 13, text=f"{match.get_id()}  •  {status_text}", anchor="w", fill=self.COLORS["muted"], font=("Segoe UI", 8, "bold"), tags=(tag,))
                name_a = self.turnamen.nama_peserta(match.get_peserta_a()) if match.get_peserta_a() else "Menunggu peserta"
                name_b = self.turnamen.nama_peserta(match.get_peserta_b()) if match.get_peserta_b() else "Menunggu peserta"
                score = ""
                if match.get_skor_a() is not None and match.get_skor_b() is not None:
                    score = f"{match.get_skor_a()} : {match.get_skor_b()}"
                elif status == "BYE":
                    score = "Lolos otomatis"
                canvas.create_text(x + 12, y1 + 39, text=self._potong(name_a, 27), anchor="w", fill=self.COLORS["text"], font=("Segoe UI", 9, "bold"), tags=(tag,))
                canvas.create_text(x + card_w - 12, y1 + 39, text=score, anchor="e", fill=self.COLORS["green"] if status == "Selesai" else self.COLORS["muted"], font=("Segoe UI", 9, "bold"), tags=(tag,))
                canvas.create_line(x + 10, y1 + 51, x + card_w - 10, y1 + 51, fill=outline, tags=(tag,))
                canvas.create_text(x + 12, y1 + 70, text=self._potong(name_b, 27), anchor="w", fill=self.COLORS["text"], font=("Segoe UI", 9, "bold"), tags=(tag,))
                if status == "Selesai":
                    winner = self.turnamen.nama_peserta(match.get_pemenang())
                    canvas.create_text(x + card_w - 12, y1 + 86, text=f"Pemenang: {self._potong(winner, 19)}", anchor="e", fill=self.COLORS["green"], font=("Segoe UI", 7, "bold"), tags=(tag,))
                canvas.tag_bind(tag, "<Button-1>", lambda event, mid=match.get_id(): self._klik_kartu_bagan(mid))
                canvas.tag_bind(tag, "<Enter>", lambda _event, mid=match.get_id(): canvas.itemconfigure(f"outline_{mid}", width=3))
                canvas.tag_bind(tag, "<Leave>", lambda _event, mid=match.get_id(): canvas.itemconfigure(f"outline_{mid}", width=2))

        canvas.configure(scrollregion=(0, 0, total_w, total_h))

    @staticmethod
    def _nama_babak_ui(index: int, jumlah: int) -> str:
        sisa = jumlah - index
        if sisa == 1:
            return "FINAL"
        if sisa == 2:
            return "SEMIFINAL"
        if sisa == 3:
            return "PEREMPAT FINAL"
        return f"BABAK {index + 1}"

    @staticmethod
    def _potong(teks: str, maksimum: int) -> str:
        return teks if len(teks) <= maksimum else teks[: maksimum - 1] + "…"

    def _klik_kartu_bagan(self, pertandingan_id: str) -> None:
        match = self.turnamen.cari_pertandingan(pertandingan_id)
        if not match:
            return
        if match.get_status() == "Menunggu" and match in self.turnamen.pertandingan_tersedia():
            self.buka_dialog_skor(pertandingan_id)
        else:
            messagebox.showinfo("Detail Pertandingan", self.turnamen.teks_pertandingan(match) + f"\nStatus: {match.get_status()}")

    # ------------------------------------------------------------
    # RIWAYAT
    # ------------------------------------------------------------
    def _build_history(self) -> None:
        panel = self._panel(self.content, "Log Aktivitas Turnamen")
        panel.pack(fill="both", expand=True)
        tools = tk.Frame(panel, bg="white")
        tools.pack(fill="x", padx=14, pady=(0, 8))
        tk.Label(tools, text=f"{len(self.turnamen.get_riwayat())} aktivitas tercatat", bg="white", fg=self.COLORS["muted"], font=("Segoe UI", 9)).pack(side="left")
        self._make_button(tools, "Export CSV", self.export_riwayat_csv, "secondary").pack(side="right")
        cols = ("waktu", "aktivitas")
        tree = ttk.Treeview(panel, columns=cols, show="headings")
        tree.heading("waktu", text="Waktu")
        tree.heading("aktivitas", text="Aktivitas")
        tree.column("waktu", width=190, anchor="w")
        tree.column("aktivitas", width=760, anchor="w")
        scroll = ttk.Scrollbar(panel, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=(0, 14))
        scroll.pack(side="right", fill="y", padx=(0, 14), pady=(0, 14))
        for item in reversed(self.turnamen.get_riwayat()):
            tree.insert("", "end", values=(item.get("waktu", ""), item.get("pesan", "")))

    # ------------------------------------------------------------
    # Aksi umum: turnamen, bagan, reset, import/export
    # ------------------------------------------------------------
    def buat_bagan(self) -> None:
        if self.turnamen.get_babak():
            messagebox.showinfo("Bagan sudah ada", "Bagan turnamen sudah dibuat. Reset bagan terlebih dahulu untuk membuat ulang.")
            return
        if len(self.turnamen.get_peserta()) < 2:
            messagebox.showwarning("Peserta belum cukup", "Tambahkan minimal dua peserta sebelum membuat bagan.")
            self.show_page("peserta")
            return
        if not messagebox.askyesno("Buat Bagan", f"Buat bagan eliminasi untuk {len(self.turnamen.get_peserta())} peserta?\nPeserta unggulan akan ditempatkan lebih awal."):
            return
        try:
            self.turnamen.buat_bagan()
        except ValueError as exc:
            messagebox.showwarning("Tidak dapat membuat bagan", str(exc))
            return
        self._simpan_data()
        self._set_status("Bagan berhasil dibuat. Peserta yang mendapat BYE akan maju otomatis.")
        self.show_page("bagan")

    def reset_bagan(self) -> None:
        if not self.turnamen.get_babak():
            messagebox.showinfo("Reset Bagan", "Bagan belum dibuat.")
            return
        if not messagebox.askyesno("Reset Bagan", "Hapus seluruh babak, hasil, dan riwayat pertandingan?\nDaftar peserta tetap disimpan."):
            return
        self.turnamen.reset_bagan()
        self._simpan_data()
        self._set_status("Bagan direset. Daftar peserta tetap tersedia.")
        self.show_page("peserta")

    def edit_info_turnamen(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Informasi Turnamen")
        dialog.geometry("430x260")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.COLORS["bg"])
        body = tk.Frame(dialog, bg=self.COLORS["bg"], padx=22, pady=20)
        body.pack(fill="both", expand=True)
        tk.Label(body, text="Nama turnamen", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        name_var = tk.StringVar(value=self.turnamen.get_nama())
        ttk.Entry(body, textvariable=name_var).pack(fill="x", pady=(5, 13))
        tk.Label(body, text="Kategori", bg=self.COLORS["bg"], fg=self.COLORS["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        category_var = tk.StringVar(value=self.turnamen.get_kategori())
        ttk.Combobox(body, textvariable=category_var, state="readonly", values=KATEGORI_TURNAMEN).pack(fill="x", pady=(5, 15))
        buttons = tk.Frame(body, bg=self.COLORS["bg"])
        buttons.pack(fill="x")
        self._make_button(buttons, "Batal", dialog.destroy, "secondary").pack(side="right", padx=(5, 0))
        def save() -> None:
            self.turnamen.set_nama(name_var.get())
            self.turnamen.set_kategori(category_var.get())
            self._simpan_data()
            dialog.destroy()
            self.show_page(self.current_page)
        self._make_button(buttons, "Simpan Perubahan", save, "primary").pack(side="right")

    def turnamen_baru(self) -> None:
        if not messagebox.askyesno("Turnamen Baru", "Buat turnamen baru? Data turnamen yang sedang dibuka akan digantikan.\nPastikan sudah membuat backup bila diperlukan."):
            return
        self.turnamen = Turnamen(f"T{datetime.now().strftime('%H%M%S')}", "Turnamen Baru", "Olahraga")
        self._simpan_data()
        self.show_page("dashboard")

    def export_data(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Simpan Backup MatchBracket", defaultextension=".json",
            filetypes=(("JSON Backup", "*.json"), ("Semua File", "*.*")),
            initialfile="matchbracket_backup.json",
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(self.turnamen.to_dict(), file, ensure_ascii=False, indent=4)
            messagebox.showinfo("Backup berhasil", f"Data berhasil diekspor ke:\n{path}")
        except OSError as exc:
            messagebox.showerror("Export gagal", str(exc))

    def buka_backup(self) -> None:
        path = filedialog.askopenfilename(
            title="Pilih Backup MatchBracket", filetypes=(("JSON Backup", "*.json"), ("Semua File", "*.*"))
        )
        if not path:
            return
        if not messagebox.askyesno("Buka Backup", "Muat backup akan menggantikan data turnamen yang sedang terbuka. Lanjutkan?"):
            return
        try:
            with open(path, "r", encoding="utf-8") as file:
                loaded = Turnamen.from_dict(json.load(file))
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            messagebox.showerror("Backup tidak valid", f"File tidak dapat dimuat.\n\n{exc}")
            return
        self.turnamen = loaded
        self._simpan_data()
        self.show_page("dashboard")
        messagebox.showinfo("Backup dimuat", "Data turnamen berhasil dimuat.")

    def export_riwayat_csv(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Export Riwayat", defaultextension=".csv",
            filetypes=(("CSV", "*.csv"), ("Semua File", "*.*")), initialfile="riwayat_matchbracket.csv",
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(("Waktu", "Aktivitas"))
                for item in self.turnamen.get_riwayat():
                    writer.writerow((item.get("waktu", ""), item.get("pesan", "")))
            messagebox.showinfo("Export berhasil", f"Riwayat berhasil disimpan ke:\n{path}")
        except OSError as exc:
            messagebox.showerror("Export gagal", str(exc))


# ================================================================
# MAIN PROGRAM
# ================================================================

def main() -> None:
    """Function utama untuk menjalankan aplikasi desktop MatchBracket."""
    root = tk.Tk()
    MatchBracketApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
