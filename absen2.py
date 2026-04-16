import cv2
import face_recognition
import requests
import numpy as np

#  PENGATURAN WA 
TOKEN_FONNTE = "XeioUKhDzBBmHWFGMVYH" # WAJIB GANTI: Token Fonnte

# Sekarang fungsi ini butuh 2 informasi: Nama anak dan Nomor WA Ortunya
def kirim_notif_wa(nama_siswa, nomor_tujuan):
    url = "https://api.fonnte.com/send"
    headers = {"Authorization": TOKEN_FONNTE}
    data = {
        "target": nomor_tujuan,
        "message": f"Sistem Absensi: {nama_siswa} telah hadir di kelas dengan selamat!"
    }
    try:
        print(f"Mengirim pesan WA ke ortu {nama_siswa} ({nomor_tujuan})...")
        requests.post(url, headers=headers, data=data) 
    except Exception as e:
        print("Error saat request WA:", e)

# DATA SISWA & NOMOR ORTU 
print("Memuat data wajah dan nomor HP ortu...")

# Formatnya sekarang jadi: "Nama": ["nama_file_foto.jpg", "Nomor_WA_Ortu"]
daftar_siswa = {
    "Najla" : ["najla1.jpg", "6285718585004"]
}

wajah_dikenali = []
nama_dikenali = []
nomor_dikenali = [] # Kita bikin list baru untuk menyimpan ingatan nomor HP

for nama, data in daftar_siswa.items():
    file_foto = data[0]
    nomor_wa = data[1]
    try:
        foto = face_recognition.load_image_file(file_foto)
        encoding = face_recognition.face_encodings(foto)[0]
        
        # Simpan ke ingatan AI
        wajah_dikenali.append(encoding)
        nama_dikenali.append(nama)
        nomor_dikenali.append(nomor_wa) 
        
        print(f"[SUCCESS] Data {nama} (Ortu: {nomor_wa}) berhasil dihafal!")
    except Exception as e:
        print(f"[ERROR] Gagal memuat {file_foto}. Pastikan filenya ada.")

# BUKA KAMERA 
kamera = cv2.VideoCapture(0)
siswa_sudah_absen = [] 

print("Kamera menyala. Tekan 'q' pada keyboard untuk keluar.")

while True:
    ret, frame = kamera.read()
    if not ret or frame is None: continue 
    
    frame_kecil = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_frame_kecil = cv2.cvtColor(frame_kecil, cv2.COLOR_BGR2RGB)

    lokasi_wajah_kamera = face_recognition.face_locations(rgb_frame_kecil)
    encodings_kamera = face_recognition.face_encodings(rgb_frame_kecil, lokasi_wajah_kamera)

    for (top, right, bottom, left), face_encoding in zip(lokasi_wajah_kamera, encodings_kamera):
        matches = face_recognition.compare_faces(wajah_dikenali, face_encoding, tolerance=0.5)
        nama_yang_tampil = "Tidak Dikenal"

        if True in matches:
            urutan_cocok = matches.index(True)
            nama_yang_tampil = nama_dikenali[urutan_cocok]
            
            if nama_yang_tampil not in siswa_sudah_absen:
                # Ambil nomor ortu yang sesuai dengan urutan nama anak
                nomor_ortu = nomor_dikenali[urutan_cocok] 
                
                # Kirim WA menggunakan nama anak dan nomor ortunya
                kirim_notif_wa(nama_yang_tampil, nomor_ortu)
                
                siswa_sudah_absen.append(nama_yang_tampil)

        top *= 4; right *= 4; bottom *= 4; left *= 4
        warna = (0, 255, 0) if nama_yang_tampil != "Tidak Dikenal" else (0, 0, 255)
        
        cv2.rectangle(frame, (left, top), (right, bottom), warna, 2)
        cv2.putText(frame, nama_yang_tampil, (left, bottom + 30), cv2.FONT_HERSHEY_DUPLEX, 0.8, warna, 1)

    cv2.imshow('Sistem Absensi Cerdas', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

kamera.release()
cv2.destroyAllWindows()