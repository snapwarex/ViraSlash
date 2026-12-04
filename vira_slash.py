import pygame
import random
import math
import time
import os
import sys

pygame.init()

# Pengaturan Layar Otomatis (Menyesuaikan Laptop Ubuntu, Windows, atau HP Android)
info_layar = pygame.display.Info()
LEBAR = info_layar.current_w if info_layar.current_w > 0 else 900
TINGGI = info_layar.current_h if info_layar.current_h > 0 else 650

if LEBAR > 1000:
    LEBAR, TINGGI = 900, 650
    layar = pygame.display.set_mode((LEBAR, TINGGI))
else:
    layar = pygame.display.set_mode((LEBAR, TINGGI), pygame.FULLSCREEN)

pygame.display.set_caption("Vira-Slash: Binary Eraser v1.0")
clock = pygame.time.Clock()

# Sembunyikan kursor panah standar agar digantikan oleh Vira-Blade
pygame.mouse.set_visible(False)

# Memuat Gambar Vira-Blade (Aman untuk VS Code, Linux, Windows .exe, & Android .apk)
if getattr(sys, 'frozen', False):
    folder_script = sys._MEIPASS
else:
    folder_script = os.path.dirname(os.path.abspath(__file__))

path_gambar = os.path.join(folder_script, "virablade.png")
gambar_pedang = None

if os.path.exists(path_gambar):
    try:
        gambar_pedang = pygame.image.load(path_gambar).convert()
        gambar_pedang.set_colorkey((0, 0, 0))  # Ubah background hitam jadi transparan
        gambar_pedang = pygame.transform.scale(gambar_pedang, (65, 100))
        gambar_pedang = pygame.transform.flip(gambar_pedang, False, True)
    except Exception:
        gambar_pedang = None

# Palet Warna (Tema Gelap & Merah Vira-Blade)
HITAM = (10, 10, 15)
MERAH_TERANG = (255, 30, 30)
MERAH_GELAP = (150, 0, 0)
PUTIH_REDUP = (220, 220, 220)
WARNA_OBJEK = [
    (0, 220, 255),
    (255, 200, 0),
    (0, 255, 130),
    (200, 100, 255)
]

# Pengaturan Font Bawaan
font_skor = pygame.font.Font(None, max(32, int(LEBAR * 0.055)))
font_info = pygame.font.Font(None, max(24, int(LEBAR * 0.038)))
font_partikel = pygame.font.Font(None, max(22, int(LEBAR * 0.035)))
font_akhir = pygame.font.Font(None, max(40, int(LEBAR * 0.07)))

# Konstanta Aturan Game
DURASI_GAME = 300  # Tepat 5 menit (300 detik)
GRAVITASI = TINGGI * 0.00045


class ObjekGeometri:
    def __init__(self, level_gelombang):
        self.bentuk = random.choice(["kubus", "balok", "lingkaran", "segitiga"])
        self.ukuran = random.randint(int(min(LEBAR, TINGGI) * 0.07), int(min(LEBAR, TINGGI) * 0.11))
        self.x = random.randint(self.ukuran + 20, LEBAR - self.ukuran - 20)
        self.y = TINGGI + self.ukuran

        faktor_cepat = 1 + (level_gelombang - 1) * 0.08
        self.vx = random.uniform(-LEBAR * 0.004, LEBAR * 0.004) * faktor_cepat
        self.vy = -random.uniform(TINGGI * 0.021, TINGGI * 0.028) * min(faktor_cepat, 1.25)

        self.warna = random.choice(WARNA_OBJEK)
        self.tertebas = False

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += GRAVITASI

        if self.x < self.ukuran // 2 or self.x > LEBAR - self.ukuran // 2:
            self.vx *= -1

    def gambar(self, permukaan):
        cx, cy, s = int(self.x), int(self.y), self.ukuran
        if self.bentuk == "lingkaran":
            pygame.draw.circle(permukaan, self.warna, (cx, cy), s // 2, 3)
            pygame.draw.circle(permukaan, (255, 255, 255), (cx, cy), s // 4, 1)
        elif self.bentuk == "kubus":
            rect = pygame.Rect(cx - s // 2, cy - s // 2, s, s)
            pygame.draw.rect(permukaan, self.warna, rect, 3)
            offset = s // 5
            rect2 = pygame.Rect(cx - s // 2 + offset, cy - s // 2 - offset, s, s)
            pygame.draw.rect(permukaan, self.warna, rect2, 1)
        elif self.bentuk == "balok":
            rect = pygame.Rect(cx - int(s * 0.7), cy - s // 3, int(s * 1.4), int(s * 0.66))
            pygame.draw.rect(permukaan, self.warna, rect, 3)
        elif self.bentuk == "segitiga":
            titik = [
                (cx, cy - s // 2),
                (cx - s // 2, cy + s // 2),
                (cx + s // 2, cy + s // 2)
            ]
            pygame.draw.polygon(permukaan, self.warna, titik, 3)

    def cek_tebasan(self, x1, y1, x2, y2):
        jarak = math.hypot(self.x - x2, self.y - y2)
        if jarak <= self.ukuran * 0.75:
            return True
        tengah_x, tengah_y = (x1 + x2) / 2, (y1 + y2) / 2
        if math.hypot(self.x - tengah_x, self.y - tengah_y) <= self.ukuran * 0.75:
            return True
        return False


class PartikelBiner:
    def __init__(self, x, y):
        self.x = x + random.uniform(-15, 15)
        self.y = y + random.uniform(-15, 15)
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-6, 4)
        self.teks = "01"
        self.umur = random.randint(25, 45)
        self.surface_teks = font_partikel.render(self.teks, True, MERAH_TERANG)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.umur -= 1

    def gambar(self, permukaan):
        if self.umur > 0:
            permukaan.blit(self.surface_teks, (int(self.x), int(self.y)))


def main():
    skor = 0
    waktu_mulai = time.time()
    daftar_objek = []
    daftar_partikel = []
    jejak_pedang = []

    sedang_menebas = False
    pos_sebelumnya = None
    timer_spawn = 0
    game_selesai = False
    berjalan = True

    while berjalan:
        clock.tick(60)
        layar.fill(HITAM)
        waktu_sekarang = time.time()
        waktu_berlalu = waktu_sekarang - waktu_mulai
        sisa_waktu = max(0, DURASI_GAME - waktu_berlalu)

        gelombang = min(5, int(waktu_berlalu // 60) + 1)

        if sisa_waktu <= 0:
            game_selesai = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                berjalan = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    berjalan = False
                elif event.key == pygame.K_r and game_selesai:
                    main()
                    return

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game_selesai:
                    main()
                    return
                sedang_menebas = True
                pos_sebelumnya = event.pos
                jejak_pedang.append((event.pos, 12))

            elif event.type == pygame.MOUSEBUTTONUP:
                sedang_menebas = False
                pos_sebelumnya = None

            elif event.type == pygame.MOUSEMOTION and sedang_menebas and not game_selesai:
                pos_baru = event.pos
                jejak_pedang.append((pos_baru, 12))
                if pos_sebelumnya:
                    for obj in daftar_objek:
                        if not obj.tertebas and obj.cek_tebasan(pos_sebelumnya[0], pos_sebelumnya[1], pos_baru[0], pos_baru[1]):
                            obj.tertebas = True
                            skor += 1
                            for _ in range(14):
                                daftar_partikel.append(PartikelBiner(obj.x, obj.y))
                pos_sebelumnya = pos_baru

        if not game_selesai:
            timer_spawn += 1
            interval_spawn = max(35, 95 - (gelombang * 12))

            if timer_spawn >= interval_spawn:
                timer_spawn = 0
                min_obj = gelombang
                max_obj = gelombang + 1
                jumlah_muncul = random.randint(min_obj, max_obj)
                for _ in range(jumlah_muncul):
                    daftar_objek.append(ObjekGeometri(gelombang))

            for obj in daftar_objek[:]:
                obj.update()
                if obj.tertebas or obj.y > TINGGI + obj.ukuran + 50:
                    daftar_objek.remove(obj)
                else:
                    obj.gambar(layar)

            for p in daftar_partikel[:]:
                p.update()
                if p.umur <= 0:
                    daftar_partikel.remove(p)
                else:
                    p.gambar(layar)

            # Gambar Efek Jejak Tebasan Merah
            for i in range(len(jejak_pedang) - 1):
                titik1, umur1 = jejak_pedang[i]
                titik2, _ = jejak_pedang[i + 1]
                if umur1 > 0:
                    pygame.draw.line(layar, MERAH_GELAP, titik1, titik2, max(2, umur1 + 4))
                    pygame.draw.line(layar, MERAH_TERANG, titik1, titik2, max(1, umur1))

            jejak_pedang = [(pos, umur - 1) for pos, umur in jejak_pedang if umur > 1]

            # Tampilkan Gambar Vira-Blade PNG di Posisi Kursor/Sentuhan
            pos_mouse = pygame.mouse.get_pos()
            if gambar_pedang:
                layar.blit(gambar_pedang, (pos_mouse[0] - 32, pos_mouse[1] - 5))
            else:
                pygame.draw.circle(layar, MERAH_TERANG, pos_mouse, 6)

            # Tampilan UI Atas
            menit = int(sisa_waktu // 60)
            detik = int(sisa_waktu % 60)
            teks_skor = font_skor.render(f"SKOR: {skor}", True, MERAH_TERANG)
            teks_waktu = font_skor.render(f"WAKTU: {menit:02d}:{detik:02d}", True, PUTIH_REDUP)
            teks_wave = font_info.render(f"GELOMBANG {gelombang}/5", True, MERAH_TERANG)

            layar.blit(teks_skor, (20, 20))
            layar.blit(teks_waktu, (LEBAR - teks_waktu.get_width() - 20, 20))
            layar.blit(teks_wave, (20, 25 + teks_skor.get_height()))

        else:
            pygame.mouse.set_visible(True)
            teks_habis = font_akhir.render("WAKTU 5 MENIT HABIS!", True, MERAH_TERANG)
            teks_skor_akhir = font_akhir.render(f"SKOR MURNI ANDA: {skor}", True, PUTIH_REDUP)
            teks_ulang = font_info.render("Klik layar atau tekan [R] untuk main lagi", True, MERAH_TERANG)

            layar.blit(teks_habis, (LEBAR // 2 - teks_habis.get_width() // 2, TINGGI // 2 - 80))
            layar.blit(teks_skor_akhir, (LEBAR // 2 - teks_skor_akhir.get_width() // 2, TINGGI // 2 - 10))
            layar.blit(teks_ulang, (LEBAR // 2 - teks_ulang.get_width() // 2, TINGGI // 2 + 70))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()


