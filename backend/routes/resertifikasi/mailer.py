import os
import logging
import base64
import mimetypes
from html import escape
from datetime import datetime

import config
from email_service import send_email
from .constants import (
    LOGO_DANANTARA_PATH,
    LOGO_IDSURVEY_PATH,
    LOGO_SUCOFINDO_PATH,
    BULAN_ID,
)
from storage_r2 import upload_local_file


def build_email_rekap_content(nama_perusahaan, bulan_label=None, tahun_label=None):
    """Buat subjek dan isi yang dipakai bersama oleh email dan halaman pratinjau."""
    if bulan_label is None:
        bulan_label = BULAN_ID[datetime.now().month]
    if tahun_label is None:
        tahun_label = datetime.now().year

    nama_aman = escape(str(nama_perusahaan or ""))
    subject = (
        f"Rekapitulasi Resertifikasi Peralatan - "
        f"{nama_perusahaan} ({bulan_label} {tahun_label})"
    )

    html_body = f"""
    <html>
    <body style="font-family: Arial, Helvetica, sans-serif; color:#1F2937; font-size:14px; line-height:1.6;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
               style="width:100%; table-layout:fixed; margin:0 0 22px;">
            <tr>
                <td width="33.33%" align="left" valign="middle"
                    style="width:33.33%; height:58px; text-align:left; vertical-align:middle;">
                    <img src="cid:logo_danantara" alt="Danantara Indonesia" height="42"
                         style="display:inline-block; height:42px; width:auto; max-width:100%; border:0;">
                </td>
                <td width="33.33%" align="center" valign="middle"
                    style="width:33.33%; height:58px; text-align:center; vertical-align:middle;">
                    <img src="cid:logo_idsurvey" alt="IDSurvey" height="42"
                         style="display:inline-block; height:42px; width:auto; max-width:100%; border:0;">
                </td>
                <td width="33.33%" align="right" valign="middle"
                    style="width:33.33%; height:58px; text-align:right; vertical-align:middle;">
                    <img src="cid:logo_sucofindo" alt="Sucofindo" height="42"
                         style="display:inline-block; height:42px; width:auto; max-width:100%; border:0;">
                </td>
            </tr>
        </table>
        <p>Yth. Pimpinan <b>{nama_aman}</b>,</p>
        <p>Dengan hormat,</p>
        <p>Bersama dengan email ini, kami sampaikan rekapitulasi peralatan milik perusahaan Bapak/Ibu
        yang akan memasuki masa resertifikasi pada bulan
        <b>{escape(str(bulan_label))} {tahun_label}</b>.</p>
        <p>Mohon agar dapat dilakukan penjadwalan ulang untuk proses resertifikasi sesuai ketentuan yang berlaku.</p>
        <p>Rincian peralatan terlampir dalam dokumen PDF pada email ini.</p>
        <p>Demikian kami sampaikan. Atas perhatian dan kerja sama yang baik, kami ucapkan terima kasih.</p>
        <p>Hormat kami,<br><b>PT SUCOFINDO (Persero)</b></p>
    </body>
    </html>
    """

    text_body = (
        f"Yth. Pimpinan {nama_perusahaan},\n\n"
        "Dengan hormat,\n"
        "Bersama dengan email ini, kami sampaikan rekapitulasi peralatan milik "
        "perusahaan Bapak/Ibu yang akan memasuki masa resertifikasi pada bulan "
        f"{bulan_label} {tahun_label}.\n\n"
        "Mohon agar dapat dilakukan penjadwalan ulang untuk proses resertifikasi "
        "sesuai ketentuan yang berlaku.\n\n"
        "Rincian peralatan terlampir dalam dokumen PDF pada email ini.\n\n"
        "Demikian kami sampaikan. Atas perhatian dan kerja sama yang baik, "
        "kami ucapkan terima kasih.\n\n"
        "Hormat kami,\nPT SUCOFINDO (Persero)"
    )

    return subject, html_body, text_body


def get_email_rekap_recipients(email_perusahaan, emails_inspektur, target="both"):
    """Kembalikan daftar penerima sesuai pilihan target."""
    if target not in ("both", "perusahaan", "inspektur"):
        target = "both"

    penerima = []

    if target in ("both", "perusahaan") and email_perusahaan:
        email = email_perusahaan.strip()
        if email not in ("", "-"):
            penerima.append(email)

    if target in ("both", "inspektur"):
        for item in emails_inspektur or []:
            email = (item or "").strip()
            if email and email not in penerima:
                penerima.append(email)

    return penerima


def send_email_rekap(
    nama_perusahaan,
    email_perusahaan,
    emails_inspektur,
    pdf_path,
    pdf_filename,
    bulan_label=None,
    tahun_label=None,
    target="both",
):
    """
    Kirim rekap ke perusahaan, inspektur, atau keduanya.
    Scheduler otomatis menggunakan target 'both'.
    """
    if target not in ("both", "perusahaan", "inspektur"):
        target = "both"

    if bulan_label is None:
        bulan_label = BULAN_ID[datetime.now().month]
    if tahun_label is None:
        tahun_label = datetime.now().year

    penerima = get_email_rekap_recipients(
        email_perusahaan, emails_inspektur, target
    )

    if not penerima:
        if target == "perusahaan":
            return False, "Tidak ada alamat email perusahaan yang valid untuk perusahaan ini."
        if target == "inspektur":
            return False, "Tidak ada alamat email inspektur yang valid untuk perusahaan ini."
        return False, "Tidak ada alamat email perusahaan/inspektur yang valid."

    subject, html_body, text_body = build_email_rekap_content(
        nama_perusahaan, bulan_label, tahun_label
    )

    attachments = []

    # Logo ditampilkan di dalam isi email melalui CID.
    for cid, path, filename in [
        ("logo_danantara", LOGO_DANANTARA_PATH, "logo_danantara.png"),
        ("logo_idsurvey", LOGO_IDSURVEY_PATH, "logo_idsurvey.png"),
        ("logo_sucofindo", LOGO_SUCOFINDO_PATH, "logo_sucofindo.jpeg"),
    ]:
        if os.path.exists(path):
            with open(path, "rb") as file:
                attachments.append({
                    "filename": filename,
                    "content": base64.b64encode(file.read()).decode("ascii"),
                    "content_type": (
                        mimetypes.guess_type(filename)[0]
                        or "application/octet-stream"
                    ),
                    "content_id": cid,
                })

    # PDF menjadi lampiran email.
    with open(pdf_path, "rb") as file:
        attachments.append({
            "filename": pdf_filename,
            "content": base64.b64encode(file.read()).decode("ascii"),
            "content_type": "application/pdf",
        })

    try:
        send_email(
            to=penerima,
            bcc=config.EMAIL_BCC_DEFAULT,
            subject=subject,
            html=html_body,
            text=text_body,
            attachments=attachments,
        )

        # Arsipkan PDF ke R2. Kegagalan arsip tidak membatalkan email yang terkirim.
        ok_arsip, pesan_arsip = upload_local_file(
            pdf_path,
            f"rekap/{pdf_filename}",
            content_type="application/pdf",
        )
        if not ok_arsip:
            logging.getLogger(__name__).warning(
                "Arsip PDF ke R2 gagal (email tetap terkirim): %s",
                pesan_arsip,
            )

        return True, f"Email terkirim ke: {', '.join(penerima)}"

    except Exception:
        logging.getLogger(__name__).exception("Gagal kirim email rekap via Resend")
        return False, "Gagal kirim email. Periksa log server."