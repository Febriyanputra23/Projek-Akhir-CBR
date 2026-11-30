"""
Komponen UI bersama: CSS global, header, kartu, stepper, dan helper tampilan.

Modul ini hanya berisi presentasi (tidak ada perhitungan CBR/Cosine Similarity).
"""

import html

import streamlit as st

# Ambang visual untuk label kemiripan (hanya untuk warna/label badge, bukan logika CBR).
AMBANG_TINGGI = 80.0
AMBANG_SEDANG = 50.0

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root{
  --primary:#D6336C; --primary-dark:#A61E4D; --primary-soft:#FFF0F5;
  --ink:#1B2437; --muted:#6B7385; --line:#E6E9F2; --bg:#F6F7FB; --card:#FFFFFF;
  --ok:#0CA678; --ok-soft:#E6FCF5; --warn:#F08C00; --warn-soft:#FFF4E0;
  --bad:#E03131; --bad-soft:#FFE8E8; --info:#3B6FE0; --info-soft:#EAF0FF;
  --navy:#141B2D; --navy2:#1F2A44;
}

html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2,
.stApp h3, .stApp h4, .stApp input, .stApp textarea, .stApp button {
  font-family:'Plus Jakarta Sans','Segoe UI',system-ui,-apple-system,sans-serif;
}
.stApp { background: var(--bg); }
#MainMenu, footer { visibility:hidden; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { padding-top:1.6rem; padding-bottom:4rem; max-width:1180px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg,var(--navy) 0%,var(--navy2) 100%);
  border-right:none;
}
section[data-testid="stSidebar"] * { color:#DDE3F3; }
section[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.1); }
.brand { display:flex; align-items:center; gap:.75rem; padding:.4rem .2rem 1rem; }
.brand .logo {
  width:44px; height:44px; border-radius:14px; display:grid; place-items:center;
  font-size:1.5rem; background:linear-gradient(135deg,#FF6B9A,var(--primary-dark));
  box-shadow:0 6px 18px rgba(214,51,108,.45);
}
.brand .t1 { font-weight:800; font-size:1.05rem; color:#fff !important; line-height:1.15; }
.brand .t2 { font-size:.72rem; color:#97A3C3 !important; }
.nav-label { font-size:.68rem; letter-spacing:.12em; text-transform:uppercase;
  color:#7F8BAE !important; margin:.4rem 0 .4rem .3rem; font-weight:700; }
section[data-testid="stSidebar"] [role="radiogroup"] { gap:.25rem; }
section[data-testid="stSidebar"] [role="radiogroup"] label {
  padding:.62rem .85rem; border-radius:12px; width:100%; cursor:pointer;
  transition:background .15s; margin:0;
}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover { background:rgba(255,255,255,.07); }
section[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display:none; }
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background:linear-gradient(90deg,rgba(214,51,108,.95),rgba(166,30,77,.95));
  box-shadow:0 6px 16px rgba(214,51,108,.35);
}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * { color:#fff !important; font-weight:700; }
.side-note { background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.1);
  border-radius:14px; padding:.8rem .9rem; font-size:.76rem; line-height:1.5; color:#B6C0DC !important; }

/* ---------- Hero & section ---------- */
.hero {
  position:relative; overflow:hidden; border-radius:22px; padding:1.9rem 2.1rem; margin-bottom:1.4rem;
  background:linear-gradient(120deg,var(--navy) 0%,#3A1D4A 55%,var(--primary-dark) 100%);
  box-shadow:0 14px 34px rgba(27,36,55,.22);
}
.hero::after { content:"🫀"; position:absolute; right:1.6rem; bottom:-1.2rem; font-size:7.5rem; opacity:.14; }
.hero .eyebrow { font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:#FFB3CC; font-weight:700; }
.hero h1 { color:#fff !important; font-size:1.95rem; font-weight:800; margin:.2rem 0 .4rem; padding:0; line-height:1.2; }
.hero p { color:#D3D9EC !important; margin:0; max-width:760px; font-size:.95rem; line-height:1.6; }

.sec { display:flex; align-items:center; gap:.8rem; margin:1.8rem 0 .9rem; }
.sec .num { width:34px; height:34px; border-radius:11px; display:grid; place-items:center; flex:none;
  background:var(--primary); color:#fff; font-weight:800; font-size:.95rem; box-shadow:0 5px 12px rgba(214,51,108,.35); }
.sec .ttl { font-size:1.2rem; font-weight:800; color:var(--ink); line-height:1.2; }
.sec .dsc { font-size:.82rem; color:var(--muted); margin-top:.1rem; }

/* ---------- Cards ---------- */
.card { background:var(--card); border:1px solid var(--line); border-radius:18px; padding:1.15rem 1.3rem;
  box-shadow:0 2px 10px rgba(27,36,55,.04); }
.card h4 { margin:0 0 .5rem; font-size:1rem; font-weight:800; color:var(--ink); }
.grid { display:grid; gap:1rem; }
.g2 { grid-template-columns:repeat(2,1fr); } .g3 { grid-template-columns:repeat(3,1fr); }
.g4 { grid-template-columns:repeat(4,1fr); }
@media (max-width:900px){ .g3,.g4{grid-template-columns:repeat(2,1fr);} }
@media (max-width:600px){ .g2,.g3,.g4{grid-template-columns:1fr;} .hero{padding:1.4rem;} .hero h1{font-size:1.5rem;} }

.stat { display:flex; align-items:center; gap:1rem; }
.stat .ico { width:52px; height:52px; border-radius:16px; display:grid; place-items:center; font-size:1.55rem; flex:none; }
.stat .val { font-size:1.9rem; font-weight:800; line-height:1; color:var(--ink); }
.stat .lbl { font-size:.8rem; color:var(--muted); margin-top:.3rem; font-weight:500; }
.tone-rose{background:var(--primary-soft);} .tone-blue{background:var(--info-soft);}
.tone-green{background:var(--ok-soft);} .tone-amber{background:var(--warn-soft);}

.kv { display:flex; justify-content:space-between; gap:1rem; padding:.55rem 0; border-bottom:1px dashed var(--line); font-size:.88rem; }
.kv:last-child { border-bottom:none; }
.kv .k { color:var(--muted); } .kv .v { color:var(--ink); font-weight:600; text-align:right; }

.badge { display:inline-block; padding:.2rem .65rem; border-radius:999px; font-size:.74rem; font-weight:700; }
.b-ok{background:var(--ok-soft);color:var(--ok);} .b-warn{background:var(--warn-soft);color:var(--warn);}
.b-bad{background:var(--bad-soft);color:var(--bad);} .b-info{background:var(--info-soft);color:var(--info);}
.b-gray{background:#EEF0F6;color:#586079;}

.chips { display:flex; flex-wrap:wrap; gap:.4rem; margin:.3rem 0 .2rem; }
.chip { background:var(--primary-soft); color:var(--primary-dark); border:1px solid #FFD0E0;
  border-radius:999px; padding:.22rem .7rem; font-size:.78rem; font-weight:600; }
.chip b { background:var(--primary); color:#fff; border-radius:999px; padding:0 .45rem; margin-left:.35rem; font-size:.72rem; }
.chip.off { background:#F1F3F9; color:#8A92A8; border-color:var(--line); }

/* ---------- Stepper CBR ---------- */
.stepper { display:grid; grid-template-columns:repeat(4,1fr); gap:.7rem; margin:0 0 1.2rem; }
.step { background:var(--card); border:1px solid var(--line); border-radius:16px; padding:.85rem 1rem; display:flex; gap:.7rem; align-items:center; }
.step .c { width:30px; height:30px; border-radius:50%; display:grid; place-items:center; font-weight:800; font-size:.85rem;
  background:#EEF0F6; color:#8A92A8; flex:none; }
.step .n { font-weight:800; font-size:.9rem; color:var(--ink); line-height:1.1; }
.step .d { font-size:.72rem; color:var(--muted); }
.step.done .c { background:var(--ok); color:#fff; }
.step.active { border-color:var(--primary); box-shadow:0 0 0 3px rgba(214,51,108,.12); }
.step.active .c { background:var(--primary); color:#fff; }
@media (max-width:800px){ .stepper{grid-template-columns:repeat(2,1fr);} }

/* ---------- Kartu rekomendasi ---------- */
.reco { display:grid; grid-template-columns:auto 1fr; gap:1.5rem; align-items:center;
  background:linear-gradient(135deg,#fff 0%,var(--primary-soft) 100%); border:1px solid #FFD0E0;
  border-radius:20px; padding:1.4rem 1.6rem; box-shadow:0 8px 24px rgba(214,51,108,.1); }
.ring { --p:0; width:128px; height:128px; border-radius:50%; display:grid; place-items:center;
  background:conic-gradient(var(--rc,var(--primary)) calc(var(--p)*1%), #F0DDE5 0); }
.ring > div { width:98px; height:98px; border-radius:50%; background:#fff; display:grid; place-items:center; text-align:center; }
.ring .pv { font-size:1.45rem; font-weight:800; color:var(--ink); line-height:1; }
.ring .pl { font-size:.62rem; color:var(--muted); letter-spacing:.08em; text-transform:uppercase; margin-top:.15rem; }
.reco .lab { font-size:.72rem; letter-spacing:.12em; text-transform:uppercase; color:var(--primary-dark); font-weight:800; }
.reco .dx { font-size:1.55rem; font-weight:800; color:var(--ink); margin:.15rem 0 .5rem; line-height:1.25; }
.reco .sol { background:#fff; border:1px solid var(--line); border-radius:12px; padding:.7rem .9rem; font-size:.9rem; color:#2B3550; margin-top:.7rem; line-height:1.55; }
@media (max-width:600px){ .reco{grid-template-columns:1fr; justify-items:center; text-align:center;} }

/* ---------- Langkah perhitungan ---------- */
.calc-head { display:flex; align-items:center; justify-content:space-between; gap:1rem; flex-wrap:wrap; }
.rank { width:34px; height:34px; border-radius:11px; background:var(--navy2); color:#fff; display:inline-grid; place-items:center; font-weight:800; margin-right:.6rem; }
.rank.r1 { background:linear-gradient(135deg,#F59F00,#E67700); }
.mono { font-family:'JetBrains Mono',ui-monospace,Consolas,monospace; background:#F3F5FB; border:1px solid var(--line);
  border-radius:10px; padding:.55rem .75rem; font-size:.82rem; color:#2B3550; overflow-x:auto; white-space:nowrap; display:block; }
.mini { font-size:.74rem; color:var(--muted); font-weight:700; text-transform:uppercase; letter-spacing:.08em; margin:.8rem 0 .3rem; }

/* ---------- Widget polish ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:18px; }
div[data-testid="stExpander"] { background:#fff; border:1px solid var(--line) !important; border-radius:16px; overflow:hidden; }
.stTabs [data-baseweb="tab-list"] { gap:.3rem; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] { height:2.7rem; padding:0 1rem; border-radius:10px 10px 0 0; font-weight:600; }
.stTabs [aria-selected="true"] { color:var(--primary-dark); }
.stTabs [data-baseweb="tab-highlight"] { background:var(--primary); height:3px; }
.stTextInput input, .stTextArea textarea, .stNumberInput input { border-radius:10px; }
.stButton > button, .stFormSubmitButton > button { border-radius:12px; font-weight:700; padding:.55rem 1.2rem; transition:all .15s; }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
  background:linear-gradient(135deg,#E64980,var(--primary-dark)); border:none; color:#fff;
  box-shadow:0 6px 16px rgba(214,51,108,.35);
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
  transform:translateY(-1px); box-shadow:0 9px 20px rgba(214,51,108,.45); color:#fff;
}
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
div[data-testid="stSlider"] label p { font-size:.86rem; font-weight:600; }
.empty { text-align:center; padding:2.2rem 1rem; color:var(--muted); background:#fff; border:1.5px dashed #D5DAE8; border-radius:18px; }
.empty .e { font-size:2.2rem; } .empty b { color:var(--ink); display:block; margin:.3rem 0; }
</style>
"""


def esc(teks):
    """Escape teks agar aman disisipkan ke HTML."""
    return html.escape(str(teks if teks is not None else ""))


def inject_css():
    """Pasang CSS global."""
    st.markdown(CSS, unsafe_allow_html=True)


def tampil_tabel(data, column_config=None, tinggi=None):
    """st.dataframe lintas versi Streamlit (width='stretch' atau use_container_width)."""
    kw = {"hide_index": True}
    if column_config:
        kw["column_config"] = column_config
    if tinggi:
        kw["height"] = tinggi
    try:
        st.dataframe(data, width="stretch", **kw)
    except TypeError:
        st.dataframe(data, use_container_width=True, **kw)


def sidebar_brand():
    st.sidebar.markdown(
        '<div class="brand"><div class="logo">🫀</div><div>'
        '<div class="t1">SPK CBR Jantung</div>'
        '<div class="t2">Case-Based Reasoning</div></div></div>'
        '<div class="nav-label">Menu</div>',
        unsafe_allow_html=True,
    )


def sidebar_note(teks):
    st.sidebar.markdown(f'<div class="side-note">{esc(teks)}</div>', unsafe_allow_html=True)


def hero(judul, deskripsi, eyebrow=""):
    eb = f'<div class="eyebrow">{esc(eyebrow)}</div>' if eyebrow else ""
    st.markdown(
        f'<div class="hero">{eb}<h1>{esc(judul)}</h1><p>{esc(deskripsi)}</p></div>',
        unsafe_allow_html=True,
    )


def section(judul, deskripsi="", nomor=None):
    num = f'<div class="num">{esc(nomor)}</div>' if nomor is not None else ""
    dsc = f'<div class="dsc">{esc(deskripsi)}</div>' if deskripsi else ""
    st.markdown(
        f'<div class="sec">{num}<div><div class="ttl">{esc(judul)}</div>{dsc}</div></div>',
        unsafe_allow_html=True,
    )


def stat_cards(items):
    """items: list of (ikon, nilai, label, tone[rose|blue|green|amber])."""
    kartu = ""
    for ikon, nilai, label, tone in items:
        kartu += (
            f'<div class="card stat"><div class="ico tone-{tone}">{ikon}</div>'
            f'<div><div class="val">{esc(nilai)}</div><div class="lbl">{esc(label)}</div></div></div>'
        )
    st.markdown(f'<div class="grid g{len(items)}">{kartu}</div>', unsafe_allow_html=True)


def kv_card(judul, pasangan):
    """pasangan: list of (label, nilai_html_aman). Nilai di-escape kecuali berupa tuple ('html', str)."""
    baris = ""
    for k, v in pasangan:
        val = v[1] if isinstance(v, tuple) else esc(v)
        baris += f'<div class="kv"><span class="k">{esc(k)}</span><span class="v">{val}</span></div>'
    return f'<div class="card"><h4>{esc(judul)}</h4>{baris}</div>'


def badge(teks, tone="gray"):
    return f'<span class="badge b-{tone}">{esc(teks)}</span>'


def tone_similarity(persen):
    """Mengembalikan (label, tone, warna_ring) berdasarkan persentase (0-100)."""
    if persen >= AMBANG_TINGGI:
        return "Kemiripan tinggi", "ok", "#0CA678"
    if persen >= AMBANG_SEDANG:
        return "Kemiripan sedang", "warn", "#F08C00"
    return "Kemiripan rendah", "bad", "#E03131"


def stepper(aktif=None):
    """
    Menampilkan alur tahapan CBR secara tetap (tidak berubah-ubah).

    aktif: None untuk menampilkan alur tetap. Jika angka diberikan,
    langkah < aktif = selesai, == aktif = sedang (untuk kompatibilitas).
    """
    langkah = [
        ("Retrieve", "Hitung kemiripan"),
        ("Reuse", "Ambil solusi"),
        ("Revise", "Validasi pakar"),
        ("Retain", "Simpan kasus"),
    ]
    out = ""
    for i, (n, d) in enumerate(langkah, start=1):
        if aktif is None:
            # Alur tetap: semua tahap ditampilkan konsisten.
            kls = "active"
            isi = str(i)
        else:
            kls = "done" if i < aktif else ("active" if i == aktif else "")
            isi = "✓" if i < aktif else str(i)
        out += f'<div class="step {kls}"><div class="c">{isi}</div><div><div class="n">{n}</div><div class="d">{d}</div></div></div>'
    st.markdown(f'<div class="stepper">{out}</div>', unsafe_allow_html=True)


def chips_gejala(daftar):
    """daftar: list of (kode, nama, bobot). Bobot 0 ditampilkan redup."""
    out = ""
    for kode, nama, bobot in daftar:
        if bobot > 0:
            out += f'<span class="chip">{esc(kode)} · {esc(nama)}<b>{bobot}</b></span>'
    if out == "":
        out = '<span class="chip off">Tidak ada gejala aktif</span>'
    st.markdown(f'<div class="chips">{out}</div>', unsafe_allow_html=True)


def kartu_rekomendasi(kode, diagnosis, persen, similarity_txt, solusi):
    label, tone, warna = tone_similarity(persen)
    p = max(0.0, min(100.0, float(persen)))
    st.markdown(
        f'<div class="reco"><div class="ring" style="--p:{p:.2f};--rc:{warna}"><div><div>'
        f'<div class="pv">{p:.1f}%</div><div class="pl">Similarity</div></div></div></div>'
        f'<div><div class="lab">Diagnosis rekomendasi · {esc(kode)}</div>'
        f'<div class="dx">{esc(diagnosis)}</div>'
        f'{badge(label, tone)} {badge("Cosine = " + similarity_txt, "info")}'
        f'<div class="sol"><b>Solusi:</b> {esc(solusi)}</div></div></div>',
        unsafe_allow_html=True,
    )


def kosong(ikon, judul, teks):
    st.markdown(
        f'<div class="empty"><div class="e">{ikon}</div><b>{esc(judul)}</b>{esc(teks)}</div>',
        unsafe_allow_html=True,
    )


def mono(teks):
    return f'<code class="mono">{esc(teks)}</code>'
