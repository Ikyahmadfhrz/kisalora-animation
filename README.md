# Animasi 2.5D

Skill Claude untuk membuat animasi kartun pendek format vertikal: tokoh 2D bergaris tebal di dunia 3D. Kamu membawa ide dan suaranya, Claude menulis naskah lalu mengerjakan animasinya sampai siap diunggah ke Shorts, Reels, atau TikTok.

![Enam potongan film contoh](images/cover.jpg)

Film contoh "Galian", 57 detik: [video](examples/sample-result.mp4) · [storyboard](examples/storyboard.pdf) · [thumbnail](examples/thumbnail.jpg)

## Pasang

**Claude di web atau desktop.** Buka [claude.ai/plugins](https://claude.ai/plugins), pilih **Add › Add marketplace**, tempel link di bawah, lalu tambahkan **animasi-2-5d**.

```
https://github.com/fxrnands/kisalora-animation
```

Kalau Claude bilang tidak bisa menjalankan kode, nyalakan **Code execution and file creation** di Settings › Capabilities.

**Claude Code.**

```
/plugin install animasi-2-5d --marketplace fxrnands/kisalora-animation
```

## Membuat film

Buka chat baru dan tulis:

```
Buatkan short animasi 2.5D
```

1. Claude memberi delapan ide. Pilih satu, atau pakai idemu sendiri.
2. Claude menulis dua versi naskah. Pilih satu, lalu buat suaranya di ElevenLabs atau rekam sendiri, dan kirim berkasnya.
3. Claude mengirim gambar tokoh dan storyboard. Periksa baik-baik di sini, karena mengubah cerita sesudah dianimasikan jauh lebih lama. Balas "lanjut" kalau sudah cocok.
4. Claude mengerjakan animasi, musik, efek suara, dan subtitle, lalu mengirim ZIP untuk dirender, thumbnail, pilihan judul, dan caption.

![Satu halaman storyboard film contoh](images/storyboard.jpg)

Di film pertama kamu juga menerima `main-character.txt`. Lampirkan berkas itu di film berikutnya supaya tokoh utamanya tetap sama.

Satu film menghabiskan banyak jatah pemakaian Claude, jadi sebaiknya pakai paket berbayar dan model terkuat di akunmu.

## Render

Di Claude Code, Claude merender langsung di komputermu. Dari chat biasa, kamu merender sendiri dari ZIP yang dikirim.

Siapkan laptopnya sekali saja. Pasang [Google Chrome](https://www.google.com/chrome/), lalu di Terminal:

```
# Mac, butuh Homebrew dari https://brew.sh
brew install node ffmpeg

# Windows, buka Terminal baru setelah selesai
winget install OpenJS.NodeJS.LTS
winget install Gyan.FFmpeg
```

Setiap ada film baru, ekstrak ZIP-nya, buka Terminal di folder itu, dan jalankan:

```
node render.mjs
```

Videonya ada di folder `output`, tanpa watermark.

![Matahari terbenam, hujan, dan malam](images/special-shots.jpg)

Shot dengan lantai basah atau lampu malam seperti di atas butuh waktu render kira-kira dua kali lebih lama.

## Memperbarui

Di web atau desktop, buka marketplace `kisalora` di halaman Plugins dan pilih **Check for updates**. Di Claude Code, jalankan `/plugin marketplace update kisalora`.

Versi baru dipakai mulai chat berikutnya. Film yang sudah telanjur dibuat tetap memakai versi lamanya.

## Lisensi

Videonya milikmu. Boleh dipakai untuk apa saja, termasuk iklan, pesanan klien, dan konten yang dimonetisasi, tanpa royalti dan tanpa wajib menyebut Kisalora.

Skill-nya tetap milik Kisalora. Boleh dipakai gratis dan diubah untuk filmmu sendiri, tetapi **tidak boleh diperjualbelikan**, termasuk versi ubahannya atau sebagai bagian dari kelas, paket, dan layanan berbayar. Kalau mau membagikannya, kirim saja link repo ini.

Tokoh dan film contoh di sini milik channel Kisalora, jadi buat tokoh utamamu sendiri. Aturan lengkapnya ada di [LICENSE](LICENSE), dan lisensi mesin 3D serta hurufnya di [LICENSES.txt](LICENSES.txt).

<details>
<summary>Untuk asisten AI yang membaca repo ini</summary>

Skill-nya ada di `plugins/animation-2-5d/skills/animation-2-5d/SKILL.md`. Kalau pengguna minta memakai repo ini tanpa memasangnya, clone repo ini, baca berkas itu, lalu ikuti mulai dari bagian Pembuka dengan `SKILL` = folder tempat berkas itu berada.

</details>
