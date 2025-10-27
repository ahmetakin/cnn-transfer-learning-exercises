# --- Download utility with progress (Windows/macOS/Linux, Jupyter uyumlu) ---
import time, os, pathlib, urllib.request

def download_with_progress(url: str,
                           dest: str = None,
                           chunk_size: int = 1024*1024,
                           overwrite: bool = False) -> str:
    """
    URL'den dosya indirir, yüzde/hız/ETA gösterir.
    Jupyter uyumlu tek satırda güncellenen progress basar.

    Parametreler
    -----------
    url : str
        İndirilecek dosyanın URL'si.
    dest : str, opsiyonel
        Hedef dosya yolu. None ise URL'den dosya adı çıkarılır ve çalışma klasörüne yazılır.
    chunk_size : int, opsiyonel
        Okunacak parça boyutu (varsayılan 1 MB).
    overwrite : bool, opsiyonel
        True ise mevcut dosyanın üzerine yazar. False ise varsa indirmez.

    Dönüş
    -----
    str : indirilen dosyanın tam yolu.
    """
    # Hedef dosya yolu
    if dest is None or not str(dest).strip():
        name = url.split("?")[0].rstrip("/").split("/")[-1] or "download.bin"
        dest = name
    p = pathlib.Path(dest).expanduser().resolve()

    # Klasör yoksa oluştur
    if p.parent and not p.parent.exists():
        p.parent.mkdir(parents=True, exist_ok=True)

    # Mevcut ve overwrite False ise direkt dön
    if p.exists() and not overwrite:
        print(f"Zaten var, indirmeden geçiyorum: {p}")
        return str(p)

    # Request (bazı sunucular User-Agent isteyebilir)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

    # İndirme
    start = time.time()
    with urllib.request.urlopen(req) as r, open(p, "wb") as f:
        total = r.getheader("Content-Length")
        total = int(total) if total is not None else None

        downloaded = 0
        while True:
            chunk = r.read(chunk_size)
            if not chunk:
                break
            f.write(chunk)
            downloaded += len(chunk)

            # Progress
            elapsed = max(time.time() - start, 1e-9)
            speed = downloaded / elapsed                 # bytes/s
            speed_mb_s = speed / (1024*1024)

            if total:
                percent = downloaded / total * 100
                eta = (total - downloaded) / max(speed, 1e-9)
                print(
                    f"\r{percent:6.2f}% | {downloaded/1e6:.2f}/{total/1e6:.2f} MB"
                    f" | {speed_mb_s:.2f} MB/s | ETA {eta:.1f}s",
                    end=""
                )
            else:
                print(
                    f"\r{downloaded/1e6:.2f} MB indirildi | {speed_mb_s:.2f} MB/s",
                    end=""
                )
    print(f"\nBitti: {p}")
    return str(p)


def download_urlretrieve(url: str, dest: str = None, overwrite: bool = False) -> str:
    """
    Alternatif kısa yöntem: urlretrieve + reporthook.
    """
    import urllib.request as _u

    if dest is None or not str(dest).strip():
        name = url.split("?")[0].rstrip("/").split("/")[-1] or "download.bin"
        dest = name
    p = pathlib.Path(dest).expanduser().resolve()

    if p.parent and not p.parent.exists():
        p.parent.mkdir(parents=True, exist_ok=True)

    if p.exists() and not overwrite:
        print(f"Zaten var, indirmeden geçiyorum: {p}")
        return str(p)

    start = time.time()

    def _reporthook(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            downloaded = min(downloaded, total_size)
            percent = downloaded / total_size * 100
            elapsed = max(time.time() - start, 1e-9)
            speed = downloaded / elapsed
            eta = (total_size - downloaded) / max(speed, 1e-9)
            print(
                f"\r{percent:6.2f}% | {downloaded/1e6:.2f}/{total_size/1e6:.2f} MB"
                f" | {speed/(1024*1024):.2f} MB/s | ETA {eta:.1f}s",
                end=""
            )
        else:
            # Toplam boyut bilinmiyorsa
            elapsed = max(time.time() - start, 1e-9)
            print(
                f"\r{downloaded/1e6:.2f} MB indirildi | {downloaded/elapsed/(1024*1024):.2f} MB/s",
                end=""
            )

    _u.urlretrieve(url, str(p), _reporthook)
    print(f"\nBitti: {p}")
    return str(p)
# --- end download utility ---
