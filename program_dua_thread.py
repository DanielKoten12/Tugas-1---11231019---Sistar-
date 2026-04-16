
import threading
import time
import queue

data_queue  = queue.Queue(maxsize=500)
baca_selesai = threading.Event()

def thread_baca_file(nama_file):
    print(f"[Thread Pembaca] Mulai membaca file: {nama_file}")
    jumlah = 0
    try:
        with open(nama_file, 'r', encoding='utf-8') as f:
            for baris in f:
                baris = baris.strip()
                if baris:
                    data_queue.put(baris)   
                    jumlah += 1
        print(f"[Thread Pembaca] Selesai. Total dibaca: {jumlah:,} baris.")
    except FileNotFoundError:
        print(f"[Thread Pembaca] ERROR: File '{nama_file}' tidak ditemukan!")
    finally:
        baca_selesai.set()


def thread_tampilkan_data(batas_tampil=10):
    print("[Thread Penampil] Siap menerima data...\n")
    buffer_awal  = []
    buffer_akhir = []
    nomor = 0

    while not baca_selesai.is_set() or not data_queue.empty():
        try:
            data  = data_queue.get(timeout=0.5)
            nomor += 1
            baris_fmt = f"  [{nomor:06d}] {data[:90]}{'...' if len(data) > 90 else ''}"
            if nomor <= batas_tampil:
                buffer_awal.append(baris_fmt)
            buffer_akhir.append(baris_fmt)
            if len(buffer_akhir) > batas_tampil:
                buffer_akhir.pop(0)
        except queue.Empty:
            continue

    print("--- SAMPEL BARIS PERTAMA ---")
    for b in buffer_awal:
        print(b)
    tengah = nomor - 2 * batas_tampil
    if tengah > 0:
        print(f"\n  ... ({tengah:,} baris di tengah diproses tapi tidak ditampilkan) ...\n")
    print("--- SAMPEL BARIS TERAKHIR ---")
    for b in buffer_akhir:
        print(b)
    print(f"\n[Thread Penampil] Selesai. Total diproses: {nomor:,} baris.")


if __name__ == "__main__":
    NAMA_FILE = "data_besar.txt"

    print("=" * 65)
    print("PROGRAM 1: Dua Thread — Baca File & Tampilkan Data")
    print(f"  File uji : {NAMA_FILE}")
    print("=" * 65)

    t_start = time.perf_counter()

    t_baca   = threading.Thread(target=thread_baca_file,
                                args=(NAMA_FILE,), name="Thread-Pembaca")
    t_tampil = threading.Thread(target=thread_tampilkan_data,
                                kwargs={"batas_tampil": 10}, name="Thread-Penampil")

    t_tampil.start()
    t_baca.start()
    t_baca.join()
    t_tampil.join()

    print(f"\n  Total waktu eksekusi : {time.perf_counter() - t_start:.4f} detik")
    print("=" * 65)
