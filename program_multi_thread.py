
import threading
import time

hasil_lock  = threading.Lock()
semua_hasil = {}

def hitung_kata(daftar_baris):

    return sum(len(isi.split()) for _, isi in daftar_baris)


def baca_bagian_file(id_thread, awal, akhir, semua_baris):
    hasil_lokal = []
    for i in range(awal, min(akhir + 1, len(semua_baris))):
        hasil_lokal.append((i + 1, semua_baris[i].strip()))

    with hasil_lock:                  
        semua_hasil[id_thread] = hasil_lokal


def run_multithreaded(semua_baris, jumlah_thread):
    semua_hasil.clear()
    total        = len(semua_baris)
    per_thread   = (total + jumlah_thread - 1) // jumlah_thread
    threads      = []

    for i in range(jumlah_thread):
        awal  = i * per_thread
        akhir = min(awal + per_thread - 1, total - 1)
        if awal >= total:
            break
        t = threading.Thread(
            target=baca_bagian_file,
            args=(i + 1, awal, akhir, semua_baris),
            name=f"Thread-{i+1}"
        )
        threads.append(t)

    t_start = time.perf_counter()
    for t in threads: t.start()
    for t in threads: t.join()
    return time.perf_counter() - t_start


def run_single(semua_baris):
    t_start = time.perf_counter()
    hasil = [(i + 1, b.strip()) for i, b in enumerate(semua_baris)]
    return time.perf_counter() - t_start, hasil



if __name__ == "__main__":
    NAMA_FILE = "data_besar.txt"

    print("=" * 70)
    print("PROGRAM 2: Pembacaan File dengan Multi-Thread (Paralel)")
    print(f"  File uji : {NAMA_FILE}")
    print("=" * 70)

    print("\n[*] Memuat file ke memori...")
    with open(NAMA_FILE, 'r', encoding='utf-8') as f:
        semua_baris = f.readlines()

    total_baris = len(semua_baris)
    total_kata  = sum(len(b.split()) for b in semua_baris)
    ukuran_mb   = sum(len(b) for b in semua_baris) / 1024 / 1024

    print(f"    Jumlah baris  : {total_baris:,}")
    print(f"    Jumlah kata   : {total_kata:,}")
    print(f"    Ukuran data   : {ukuran_mb:.2f} MB")

    print("\n" + "-" * 70)
    print("BENCHMARK PERFORMA")
    print("-" * 70)

    t_single, hasil_single = run_single(semua_baris)
    print(f"  [1 Thread ] Waktu: {t_single:.6f} detik  |  {total_baris/t_single:,.0f} baris/detik  (baseline)")

    t2 = run_multithreaded(semua_baris, 2)
    print(f"  [2 Thread ] Waktu: {t2:.6f} detik  |  {total_baris/t2:,.0f} baris/detik  |  Speedup: {t_single/t2:.2f}x")

    t4 = run_multithreaded(semua_baris, 4)
    print(f"  [4 Thread ] Waktu: {t4:.6f} detik  |  {total_baris/t4:,.0f} baris/detik  |  Speedup: {t_single/t4:.2f}x")

    t8 = run_multithreaded(semua_baris, 8)
    print(f"  [8 Thread ] Waktu: {t8:.6f} detik  |  {total_baris/t8:,.0f} baris/detik  |  Speedup: {t_single/t8:.2f}x")

    t16 = run_multithreaded(semua_baris, 16)
    print(f"  [16 Thread] Waktu: {t16:.6f} detik  |  {total_baris/t16:,.0f} baris/detik  |  Speedup: {t_single/t16:.2f}x")

    print("\n" + "=" * 70)
    print("RINGKASAN PERBANDINGAN")
    print("=" * 70)
    print(f"  {'Konfigurasi':<14} {'Waktu (detik)':<16} {'Throughput (baris/s)':<22} {'Speedup'}")
    print(f"  {'-'*12:<14} {'-'*14:<16} {'-'*20:<22} {'-'*8}")
    for label, t in [("1 Thread", t_single), ("2 Thread", t2),
                     ("4 Thread", t4),       ("8 Thread", t8), ("16 Thread", t16)]:
        print(f"  {label:<14} {t:<16.6f} {total_baris/t:<22,.0f} {t_single/t:.2f}x")

    run_multithreaded(semua_baris, 4)
    gabungan = []
    for tid in sorted(semua_hasil.keys()):
        gabungan.extend(semua_hasil[tid])
    gabungan.sort(key=lambda x: x[0])

    print("\n" + "=" * 70)
    print("SAMPEL HASIL (4 Thread — 5 baris pertama & 5 baris terakhir)")
    print("=" * 70)
    for nomor, isi in gabungan[:5]:
        print(f"  [{nomor:06d}] {isi[:90]}{'...' if len(isi)>90 else ''}")
    print(f"  ... ({len(gabungan)-10:,} baris di tengah) ...")
    for nomor, isi in gabungan[-5:]:
        print(f"  [{nomor:06d}] {isi[:90]}{'...' if len(isi)>90 else ''}")

    print("=" * 70)
