"""
Dashboard interaktif — Kalibrasi Conformal Kondisional Berbobot Survei
pada Ensemble TabPFNv2–TabICLv2 · Global Findex 2025

Jalankan:  streamlit run app.py
Data    :  hasil final versi A tersimpan di data/hasil_versi_a/ (dimuat otomatis)
           di samping app.py, atau unggah ZIP lewat sidebar.
"""
import io, os, json, glob, zipfile, tempfile
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ============================================================== TEMA
# Palet merah - oranye - hijau
NAVY, NAVY2, GOLD, TEAL, RED, CREAM, GREY = "#16352B", "#1F5C45", "#F77F00", "#22A06B", "#E63946", "#FFF4E6", "#8A9A95"
ORANGE_SOFT, GREEN_SOFT, RED_SOFT = "#FFE8D1", "#DDF5E8", "#FDE2E4"
WARNA_KAT = {"Prioritas": RED, "Verifikasi": GOLD, "Terlayani": TEAL}
WARNA_METODE = {"Split (marginal)": GREY, "Kondisional berbobot": TEAL}
WARNA_KELAS = {"Tanpa": RED, "Pasif": GOLD, "Digital": TEAL, "Punya": TEAL}
NAMA_NEGARA = {"IDN": "Indonesia", "MYS": "Malaysia", "PHL": "Filipina", "THA": "Thailand", "VNM": "Vietnam",
               "KHM": "Kamboja", "IND": "India", "BGD": "Bangladesh", "NGA": "Nigeria", "KEN": "Kenya",
               "BRA": "Brasil", "DEU": "Jerman"}

st.set_page_config(page_title="Tak Satu Pun Tertinggal · EquiSet-TFM", page_icon="🎯", layout="wide",
                   initial_sidebar_state="expanded")

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp button, .stApp input, .stApp textarea, .stApp th, .stApp td, .stApp div[data-testid="stMarkdownContainer"],
.stApp span:not([data-testid="stIconMaterial"]):not([class*="material"]):not([class*="Icon"]) {{
    font-family: 'Plus Jakarta Sans', sans-serif !important; }}
.block-container {{ padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1400px; }}
.hero {{ background: linear-gradient(115deg, {RED} 0%, {GOLD} 50%, {TEAL} 100%); color: white;
        box-shadow: 0 10px 30px rgba(230,57,70,.25);
        padding: 28px 32px; border-radius: 22px; margin-bottom: 18px; position: relative; overflow: hidden; }}
.hero:after {{ content: ""; position: absolute; right: -60px; top: -60px; width: 260px; height: 260px;
              border-radius: 50%; background: white; opacity: .15; }}
.hero h1 {{ font-size: 2.4rem; font-weight: 800; margin: 2px 0 4px 0; color: white; letter-spacing: -.01em; }}
.hero h2 {{ font-size: 1.15rem; font-weight: 700; margin: 0 0 10px 0; color: white; opacity: .95; }}
.hero .kicker {{ font-size: .78rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; opacity: .9; }}
.hero p {{ margin: 0; opacity: .85; font-size: 1rem; }}
.pill {{ display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: .78rem; font-weight: 700;
        margin: 10px 6px 0 0; background: rgba(255,255,255,.14); color: white; }}
.pill.gold {{ background: white; color: {RED}; }}
.kpi {{ background: linear-gradient(180deg, {ORANGE_SOFT} 0%, white 70%); border-radius: 18px; padding: 18px 20px;
       box-shadow: 0 6px 20px rgba(22,53,43,.10); border-top: 6px solid {GOLD}; min-height: 172px; height: 172px;
       display: flex; flex-direction: column; justify-content: space-between; }}
.kpi .lbl {{ color: #5b6b7a; font-size: .8rem; font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }}
.kpi .val {{ color: {NAVY}; font-size: 1.9rem; font-weight: 800; line-height: 1.15; margin-top: 4px; }}
.kpi .sub {{ color: #5b6b7a; font-size: .82rem; margin-top: 4px; }}
.kpi .val.long {{ font-size: 1.25rem; line-height: 1.25; }}
.goal {{ background: white; border-radius: 18px; padding: 20px 22px; box-shadow: 0 6px 20px rgba(22,53,43,.10);
        border-left: 8px solid {TEAL}; min-height: 300px; height: 100%; margin-bottom: 16px; }}
.goal.part {{ border-left-color: {GOLD}; }} .goal.no {{ border-left-color: {RED}; }}
.goal .no-t {{ color: {GOLD}; font-weight: 800; font-size: .8rem; letter-spacing: .06em; text-transform: uppercase; }}
.goal h3 {{ color: {NAVY}; font-size: 1.12rem; font-weight: 800; margin: 4px 0 10px 0; line-height: 1.35; }}
.goal p {{ color: #34433D; font-size: .93rem; line-height: 1.55; margin: 0 0 8px 0; }}
.goal .impl {{ background: {CREAM}; border-radius: 10px; padding: 8px 12px; font-size: .88rem; color: {NAVY}; }}
.verdict {{ display: inline-block; padding: 3px 12px; border-radius: 999px; font-size: .78rem; font-weight: 800;
           color: white; margin-left: 8px; vertical-align: middle; }}
.kpi.teal {{ border-top-color: {TEAL}; background: linear-gradient(180deg, {GREEN_SOFT} 0%, white 70%); }}
.kpi.red {{ border-top-color: {RED}; background: linear-gradient(180deg, {RED_SOFT} 0%, white 70%); }}
.kpi.navy {{ border-top-color: {GOLD}; }}
/* kolom sama lebar & sama tinggi */
div[data-testid="stHorizontalBlock"] {{ align-items: stretch; gap: 1rem; }}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"], div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{ flex: 1 1 0 !important; width: auto !important; min-width: 0; }}
div[data-testid="stColumn"] > div, div[data-testid="column"] > div {{ height: 100%; }}
.insight {{ background: {CREAM}; border-left: 6px solid {GOLD}; min-height: 64px; border-radius: 14px; padding: 14px 18px;
           margin: 8px 0; color: {NAVY}; font-size: .95rem; }}
.insight b {{ color: {NAVY}; }}
.setchip {{ display: inline-block; padding: 10px 18px; border-radius: 14px; font-weight: 800; font-size: 1.05rem;
           margin: 4px 6px 4px 0; color: white; }}
.badge {{ display: inline-block; padding: 8px 18px; border-radius: 999px; font-weight: 800; color: white; font-size: 1rem; }}
.section {{ color: {NAVY}; font-weight: 800; font-size: 1.25rem; margin: 6px 0 2px 0; }}
.caption {{ color: #5b6b7a; font-size: .88rem; margin-bottom: 10px; }}
div[data-testid="stTabs"] button p {{ font-weight: 700; font-size: .95rem; }}
div[data-testid="stTabs"] button[aria-selected="true"] {{ border-bottom: 3px solid {RED} !important; }}
div[data-testid="stTabs"] button[aria-selected="true"] p {{ color: {RED}; }}
.section {{ border-left: 6px solid {RED}; padding-left: 10px; }}
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NAVY} 0%, {NAVY2} 100%); }}
section[data-testid="stSidebar"] * {{ color: #EAF0F6 !important; }}
section[data-testid="stSidebar"] .stSelectbox div, section[data-testid="stSidebar"] input {{ color: {NAVY} !important; }}
</style>
""", unsafe_allow_html=True)


# ============================================================== DATA
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_BAWAAN = os.path.join(APP_DIR, "data", "hasil_versi_a")  # hasil final, ikut tersimpan di repositori


def cari_folder_data():
    kandidat = glob.glob(os.path.join(APP_DIR, "data", "**", "dashboard"), recursive=True)
    folders = sorted({os.path.dirname(os.path.abspath(p)) for p in kandidat})
    if DATA_BAWAAN in folders:  # hasil final selalu jadi pilihan pertama
        folders.remove(DATA_BAWAAN); folders.insert(0, DATA_BAWAAN)
    return folders


@st.cache_data(show_spinner=False)
def ekstrak_zip(isi: bytes) -> str:
    tujuan = tempfile.mkdtemp(prefix="findex_")
    with zipfile.ZipFile(io.BytesIO(isi)) as z:
        z.extractall(tujuan)
    hasil = [os.path.dirname(p) for p in glob.glob(os.path.join(tujuan, "**", "dashboard"), recursive=True)]
    return hasil[0] if hasil else tujuan


def baca(folder, nama, **kw):
    p = os.path.join(folder, nama)
    return pd.read_csv(p, **kw) if os.path.exists(p) else None


@st.cache_data(show_spinner="Memuat hasil analisis…")
def muat(folder):
    D = {"folder": folder}
    dash = os.path.join(folder, "dashboard")
    with open(os.path.join(dash, "metadata_dashboard.json")) as f:
        D["meta"] = json.load(f)
    ring = os.path.join(folder, "ringkasan_hasil.json")
    D["ringkasan"] = json.load(open(ring)) if os.path.exists(ring) else {}
    D["indiv"] = baca(dash, "hasil_per_responden.csv")
    D["kalk"] = baca(dash, "kalkulator_prediksi.csv")
    D["shap"] = baca(dash, "shapley_per_responden.csv")
    D["akurasi"] = baca(folder, "tabel_akurasi_model.csv", header=[0, 1], index_col=0)
    D["peringkat"] = baca(folder, "tabel_peringkat_friedman.csv", index_col=0)
    D["wilcoxon"] = baca(folder, "tabel_wilcoxon.csv")
    D["nemenyi"] = baca(folder, "tabel_nemenyi.csv", index_col=0)
    D["binom"] = baca(folder, "tabel_uji_binomial.csv")
    D["pilih_ring"] = baca(folder, "pemilihan_skema_ringkasan.csv")
    D["pilih_friedman"] = baca(folder, "pemilihan_skema_friedman.csv")
    D["pilih_kel"] = baca(folder, "pemilihan_skema_cakupan_per_kelompok.csv")
    D["pilih_ks"] = baca(folder, "pemilihan_skema_kondisional_vs_split.csv")
    D["shap_imp"] = baca(folder, "tabel_shapley_pentingnya.csv", index_col=0)
    D["shap_int"] = baca(folder, "tabel_shapley_interaksi.csv")
    if D["akurasi"] is not None:
        D["akurasi"] = D["akurasi"][[c for c in D["akurasi"].columns if not str(c[0]).startswith("Unnamed")]]
        D["akurasi"] = D["akurasi"].dropna(how="all")
    return D


def wavg(x, w):
    x, w = np.asarray(x, float), np.asarray(w, float)
    m = ~(np.isnan(x) | np.isnan(w))
    return float(np.sum(x[m] * w[m]) / np.sum(w[m])) if m.any() else np.nan


KELOMPOK = {  # nama: fungsi mask pada DataFrame responden
    "Semua": lambda d: np.ones(len(d), bool),
    "Perempuan": lambda d: d.g_perempuan == 1, "Laki-laki": lambda d: d.g_perempuan == 0,
    "40% termiskin": lambda d: d.g_miskin == 1, "60% terkaya": lambda d: d.g_miskin == 0,
    "Muda 15-24": lambda d: d.g_muda == 1, "Usia 25+": lambda d: d.g_muda == 0,
    "Desa": lambda d: d.g_desa == 1, "Kota": lambda d: d.g_desa == 0,
    "Perempuan miskin": lambda d: (d.g_perempuan == 1) & (d.g_miskin == 1),
    "Perempuan muda": lambda d: (d.g_perempuan == 1) & (d.g_muda == 1),
    "Miskin muda": lambda d: (d.g_miskin == 1) & (d.g_muda == 1),
    "Perempuan miskin di desa": lambda d: (d.g_perempuan == 1) & (d.g_miskin == 1) & (d.g_desa == 1),
}
BERIRISAN = ["Perempuan miskin", "Perempuan muda", "Miskin muda", "Perempuan miskin di desa"]


@st.cache_data(show_spinner=False)
def cakupan_kelompok(indiv, negara=None):
    d0 = indiv if not negara else indiv[indiv.negara.isin(negara)]
    baris = []
    for (metode, seed), d in d0.groupby(["metode", "seed"]):
        for nama, f in KELOMPOK.items():
            m = np.asarray(f(d))
            if m.sum() >= 30:
                baris.append({"metode": metode, "seed": seed, "kelompok": nama, "n": int(m.sum()),
                              "cakupan": wavg(d.tercakup.values[m], d.w.values[m]),
                              "ukuran": wavg(d.ukuran.values[m], d.w.values[m])})
    t = pd.DataFrame(baris)
    if t.empty:
        return t
    return t.groupby(["metode", "kelompok"]).agg(cakupan=("cakupan", "mean"), sd=("cakupan", "std"),
                                                 ukuran=("ukuran", "mean"), n=("n", "sum")).reset_index()


@st.cache_data(show_spinner=False)
def per_negara(indiv):
    baris = []
    for (metode, neg), d in indiv.groupby(["metode", "negara"]):
        r = {"metode": metode, "negara": neg, "cakupan": wavg(d.tercakup, d.w), "ukuran": wavg(d.ukuran, d.w),
             "tanpa_rekening": wavg((d.y == 0).astype(float), d.w)}
        for k in WARNA_KAT:
            r[k] = wavg((d.kategori == k).astype(float), d.w)
        baris.append(r)
    return pd.DataFrame(baris)


def kpi(kolom, label, nilai, sub="", gaya=""):
    panjang = " long" if len(str(nilai)) > 9 else ""
    kolom.markdown(f'<div class="kpi {gaya}"><div class="lbl">{label}</div><div class="val{panjang}">{nilai}</div>'
                   f'<div class="sub">{sub}</div></div>', unsafe_allow_html=True)


def insight(teks):
    st.markdown(f'<div class="insight">💡 {teks}</div>', unsafe_allow_html=True)


def pct(x, d=1):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x*100:.{d}f}%"


FONT = "Plus Jakarta Sans, sans-serif"


def gaya_fig(fig, tinggi=420):
    ada_judul = bool(fig.layout.title.text)
    ada_legenda = fig.layout.showlegend is not False and len(fig.data) > 1 or any(
        getattr(t, "showlegend", None) for t in fig.data)
    atas = 20 + (34 if ada_judul else 0) + (30 if ada_legenda else 0)
    fig.update_layout(height=tinggi, margin=dict(l=10, r=10, t=atas, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family=FONT, size=13, color=NAVY),
                      legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title=None, font=dict(size=12)),
                      title=dict(x=0, xanchor="left", y=1 - 12 / tinggi, yanchor="top",
                                 font=dict(family=FONT, size=16, color=NAVY)),
                      hoverlabel=dict(font_family=FONT))
    fig.update_xaxes(gridcolor="#E6EBF0", zeroline=False)
    fig.update_yaxes(gridcolor="#E6EBF0", zeroline=False)
    return fig


# ============================================================== SIDEBAR
with st.sidebar:
    st.markdown("## 🎯 EquiSet-TFM")
    st.caption("Kalibrasi conformal kondisional berbobot survei · Global Findex 2025")
    folder = None
    pilihan = cari_folder_data()
    if len(pilihan) == 1:
        folder = pilihan[0]
        st.success("Data hasil final dimuat otomatis.")
    elif pilihan:
        folder = st.selectbox("Folder hasil", pilihan, format_func=lambda p: os.path.basename(p))
    with st.expander("Ganti data (opsional)"):
        unggah = st.file_uploader("Unggah ZIP hasil Kaggle", type="zip",
                                  help="Hanya jika ingin melihat hasil lain. Tanpa unggahan, dashboard memakai data bawaan.")
    if unggah is not None:
        folder = ekstrak_zip(unggah.getvalue())
    if folder is None:
        st.error("Folder `data/hasil_versi_a/` tidak ditemukan di repositori. Pastikan folder `data` ikut terunggah ke GitHub.")
        st.stop()

D = muat(folder)
META, IND, KAL = D["meta"], D["indiv"], D["kalk"]
METODE = META["metode"]
FOKUS = "Kondisional berbobot" if "Kondisional berbobot" in METODE else METODE[-1]
TARGET = META.get("target_cakupan", 0.9)
KODE = META["kode_kelas"]

with st.sidebar:
    st.markdown("---")
    metode_aktif = st.radio("Metode kalibrasi ditampilkan", METODE, index=METODE.index(FOKUS)) \
        if len(METODE) > 1 else METODE[0]
    negara_filter = st.multiselect("Filter negara", META["negara"], default=META["negara"],
                                   format_func=lambda c: f"{c} · {NAMA_NEGARA.get(c, c)}")
    st.markdown("---")
    st.markdown(f"**Skema kalibrasi:** {META.get('skema_terpilih', '–')}")
    st.markdown(f"**Target cakupan:** {TARGET:.0%}")
    st.markdown(f"**Seed final:** {', '.join(map(str, META.get('seeds_final', [])))}")
    st.markdown(f"**Ensemble:** {' + '.join(META['ensemble']['komponen'])}")

negara_filter = negara_filter or META["negara"]
IND_F = IND[IND.negara.isin(negara_filter)]
IND_M = IND_F[IND_F.metode == metode_aktif]

# ============================================================== HERO
versi = "Kondisional berbobot vs split" if len(METODE) > 1 else "Kondisional berbobot"
st.markdown(f"""
<div class="hero">
  <div class="kicker">EquiSet-TFM · Global Findex 2025</div>
  <h1>Tak Satu Pun Tertinggal</h1>
  <h2>Memetakan siapa yang belum terjangkau layanan keuangan, dengan kepastian yang adil bagi setiap kelompok</h2>
  <p>Ensemble TabPFNv2–TabICLv2 memprediksi status rekening (tanpa rekening, pasif, digital aktif), lalu kalibrasi
  conformal kondisional berbobot survei mengubahnya menjadi himpunan prediksi dengan target cakupan {TARGET:.0%}
  untuk setiap kelompok, termasuk perempuan miskin di desa.</p>
  <span class="pill gold">Global Findex 2025</span><span class="pill">{len(META['negara'])} negara</span>
  <span class="pill">{' + '.join(META['ensemble']['komponen'])}</span><span class="pill">{versi}</span>
  <span class="pill">Skema: {META.get('skema_terpilih', '–')}</span>
</div>""", unsafe_allow_html=True)

tab = st.tabs(["📊 Ringkasan", "🎯 Jawaban tujuan", "🧮 Kalkulator", "⚖️ Cakupan per kelompok", "🌏 Negara & triase",
               "📈 Kinerja model", "🔬 Pemilihan skema", "🔍 Faktor penentu (Indonesia)", "🗂️ Data"])

ck_all = cakupan_kelompok(IND_F, tuple(negara_filter))
ck = ck_all[ck_all.metode == metode_aktif] if not ck_all.empty else ck_all
pn = per_negara(IND_F)
pn_m = pn[pn.metode == metode_aktif]

# ============================================================== 1. RINGKASAN
with tab[0]:
    semua = ck[ck.kelompok == "Semua"].iloc[0] if len(ck) else None
    kel = ck[ck.kelompok != "Semua"].sort_values("cakupan") if len(ck) else ck
    terburuk = kel.iloc[0] if len(kel) else None
    neg_buruk = pn_m.sort_values("cakupan").iloc[0] if len(pn_m) else None
    lulus = int((kel.cakupan >= TARGET - 0.005).sum()) if len(kel) else 0

    c = st.columns(5)
    kpi(c[0], "Cakupan keseluruhan", pct(semua.cakupan) if semua is not None else "–", f"target {TARGET:.0%}", "teal")
    kpi(c[1], "Kelompok terburuk", pct(terburuk.cakupan) if terburuk is not None else "–",
        terburuk.kelompok if terburuk is not None else "", "red" if terburuk is not None and terburuk.cakupan < TARGET else "teal")
    kpi(c[2], "Kelompok ≥ target", f"{lulus}/{len(kel)}", "toleransi 0,5 poin", "navy")
    kpi(c[3], "Ukuran himpunan", f"{semua.ukuran:.2f}" if semua is not None else "–", f"rata-rata kelas dari {len(KODE)}")
    kpi(c[4], "Negara terburuk", pct(neg_buruk.cakupan) if neg_buruk is not None else "–",
        NAMA_NEGARA.get(neg_buruk.negara, neg_buruk.negara) if neg_buruk is not None else "", "navy")

    st.markdown('<div class="section">Temuan utama</div>', unsafe_allow_html=True)
    kiri, kanan = st.columns(2)
    with kiri:
        if semua is not None:
            insight(f"Dengan metode <b>{metode_aktif}</b>, himpunan prediksi memuat kelas yang benar pada "
                    f"<b>{pct(semua.cakupan)}</b> responden uji (target {TARGET:.0%}).")
        if terburuk is not None:
            status = "masih di bawah" if terburuk.cakupan < TARGET else "sudah memenuhi"
            insight(f"Kelompok dengan cakupan terendah adalah <b>{terburuk.kelompok}</b> ({pct(terburuk.cakupan)}), "
                    f"{status} target.")
        if len(METODE) > 1 and len(ck_all):
            piv = ck_all[ck_all.kelompok.isin(BERIRISAN)].pivot(index="kelompok", columns="metode", values="cakupan")
            if {"Split (marginal)", "Kondisional berbobot"} <= set(piv.columns):
                naik = (piv["Kondisional berbobot"] - piv["Split (marginal)"])
                insight(f"Pada kelompok beririsan, kalibrasi kondisional mengubah cakupan rata-rata "
                        f"<b>{naik.mean()*100:+.1f} poin</b> dibanding split "
                        f"(terbesar: {naik.idxmax()}, {naik.max()*100:+.1f} poin).")
        if len(pn_m):
            top = pn_m.sort_values("Prioritas", ascending=False).iloc[0]
            ver = pn_m.sort_values("Verifikasi", ascending=False).iloc[0]
            insight(f"Porsi <b>Prioritas</b> tertinggi di <b>{NAMA_NEGARA.get(top.negara, top.negara)}</b> "
                    f"({pct(top.Prioritas)}); porsi <b>Verifikasi</b> tertinggi di "
                    f"{NAMA_NEGARA.get(ver.negara, ver.negara)} ({pct(ver.Verifikasi)}), tanda model paling ragu di sana.")
        if D["shap_imp"] is not None and len(D["shap_imp"]):
            imp = D["shap_imp"].iloc[:, 0].sort_values(ascending=False)
            insight(f"Di Indonesia, faktor terkuat peluang tidak punya rekening adalah <b>{imp.index[0]}</b>, "
                    f"disusul {', '.join(imp.index[1:3])}.")
    with kanan:
        if len(kel):
            dd = kel.sort_values("cakupan")
            fig = go.Figure()
            fig.add_vrect(x0=0, x1=TARGET, fillcolor=RED, opacity=0.05, line_width=0)
            fig.add_trace(go.Scatter(x=dd.cakupan, y=dd.kelompok, mode="markers",
                                     marker=dict(size=13, color=[RED if v < TARGET else TEAL for v in dd.cakupan],
                                                 line=dict(color="white", width=1.5)),
                                     error_x=dict(type="data", array=dd.sd.fillna(0), color="#9AA9B6", thickness=1.2),
                                     hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
            fig.add_vline(x=TARGET, line_dash="dash", line_color=RED, annotation_text=f"target {TARGET:.0%}")
            fig.update_xaxes(tickformat=".0%", range=[min(0.8, dd.cakupan.min() - 0.02), 1.0])
            st.plotly_chart(gaya_fig(fig.update_layout(title="Cakupan per kelompok (± SD antar-seed)"), 460),
                            use_container_width=True)

    st.markdown('<div class="section">Komposisi status inklusi keuangan per negara</div>', unsafe_allow_html=True)
    nama_kelas = META["kelas"]
    komp = IND_F[IND_F.metode == METODE[0]].groupby("negara").apply(
        lambda d: pd.Series({nama_kelas[k]: wavg((d.y == k).astype(float), d.w) for k in range(len(nama_kelas))}))
    komp = komp.sort_values(nama_kelas[0]).reset_index().melt(id_vars="negara", var_name="Status", value_name="Proporsi")
    komp["Negara"] = komp.negara.map(lambda c: NAMA_NEGARA.get(c, c))
    fig = px.bar(komp, y="Negara", x="Proporsi", color="Status", orientation="h",
                 color_discrete_sequence=[RED, GOLD, TEAL])
    fig.update_xaxes(tickformat=".0%")
    st.plotly_chart(gaya_fig(fig, 420), use_container_width=True)

# ============================================================== 1b. JAWABAN TUJUAN
def kartu_tujuan(kolom, no, judul, status, isi, implikasi):
    warna = {"Terjawab": TEAL, "Terjawab sebagian": GOLD, "Belum terjawab": RED}[status]
    kelas = {"Terjawab": "", "Terjawab sebagian": "part", "Belum terjawab": "no"}[status]
    paragraf = "".join(f"<p>{t}</p>" for t in isi)
    kolom.markdown(f'<div class="goal {kelas}"><div class="no-t">{no}</div>'
                   f'<h3>{judul}<span class="verdict" style="background:{warna}">{status}</span></h3>'
                   f'{paragraf}<div class="impl"><b>Artinya:</b> {implikasi}</div></div>', unsafe_allow_html=True)


def daftar(x):
    x = list(x)
    return "–" if not x else x[0] if len(x) == 1 else ", ".join(x[:-1]) + " dan " + x[-1]


with tab[1]:
    st.markdown('<div class="section">Apa jawaban penelitian ini atas tujuannya?</div>', unsafe_allow_html=True)
    st.markdown('<div class="caption">Interpretasi otomatis dari hasil di folder yang dimuat (metode fokus: '
                f'{FOKUS}, semua negara, seed final). Status: hijau = terjawab, oranye = terjawab sebagian.</div>',
                unsafe_allow_html=True)
    ck_fokus = cakupan_kelompok(IND, None)
    ck_fokus = ck_fokus[ck_fokus.metode == FOKUS] if len(ck_fokus) else ck_fokus
    pn_fokus = per_negara(IND)
    pn_fokus = pn_fokus[pn_fokus.metode == FOKUS]
    bb = D["binom"]
    kol_p = [c for c in bb.columns if str(c).startswith("p_value")][0] if bb is not None else None
    a, b = st.columns(2)

    # ---- Tujuan 1: kinerja prediksi
    try:
        pr = D["peringkat"].iloc[:, 0].sort_values()
        w = D["wilcoxon"]
        e0 = w["ensemble"].iloc[0]
        we = w[w.ensemble == e0]
        unggul = we[we.p_value < 0.05].pembanding.tolist()
        setara = we[we.p_value >= 0.05].pembanding.tolist()
        isi = [f"Peringkat Friedman terbaik diraih <b>{pr.index[0]}</b> (rata-rata peringkat {pr.iloc[0]:.2f}), "
               f"disusul {pr.index[1]} ({pr.iloc[1]:.2f}) dan {pr.index[2]} ({pr.iloc[2]:.2f}).",
               f"Uji Wilcoxon: <b>{e0}</b> signifikan lebih baik daripada {daftar(unggul)}"
               + (f", tetapi <b>tidak berbeda nyata</b> dari {daftar(setara)} (p ≥ 0,05)." if setara else ".")]
        kartu_tujuan(a, "Tujuan 1", "Apakah ensemble TFM memberi probabilitas terbaik?",
                     "Terjawab sebagian" if setara else "Terjawab", isi,
                     "Ensemble layak menjadi sumber probabilitas untuk conformal karena peringkatnya terbaik dan "
                     "unggul atas model pohon serta regresi logistik"
                     + ("; namun keunggulannya atas komponen terbaiknya belum signifikan, sehingga perlu disampaikan "
                        "secara jujur." if setara else "."))
    except Exception:
        kartu_tujuan(a, "Tujuan 1", "Apakah ensemble TFM memberi probabilitas terbaik?", "Belum terjawab",
                     ["Tabel peringkat Friedman atau Wilcoxon tidak ditemukan di folder hasil."], "Periksa isi ZIP.")

    # ---- Tujuan 2: cakupan per kelompok demografis
    try:
        kel = ck_fokus[ck_fokus.kelompok != "Semua"].sort_values("cakupan")
        semua = ck_fokus[ck_fokus.kelompok == "Semua"].iloc[0]
        lulus = int((kel.cakupan >= TARGET).sum())
        isi = [f"Cakupan keseluruhan <b>{pct(semua.cakupan)}</b> dengan rata-rata ukuran himpunan "
               f"<b>{semua.ukuran:.2f}</b> kelas.",
               f"<b>{lulus} dari {len(kel)}</b> kelompok demografis mencapai target {TARGET:.0%}. Terendah: "
               f"<b>{kel.iloc[0].kelompok}</b> ({pct(kel.iloc[0].cakupan)}); selisih antarkelompok terbesar "
               f"{(kel.cakupan.max() - kel.cakupan.min()) * 100:.1f} poin."]
        if bb is not None:
            bd = bb[~bb.kelompok.astype(str).str.startswith("Negara")]
            gagal = bd[bd[kol_p] < 0.05].kelompok.tolist()
            isi.append("Uji binomial: " + (f"<b>{daftar(gagal)}</b> terbukti di bawah target." if gagal else
                                           "<b>tidak ada</b> kelompok demografis yang terbukti di bawah target."))
        else:
            gagal = []
        ok = lulus == len(kel) and not gagal
        kartu_tujuan(b, "Tujuan 2", "Apakah cakupan 90% berlaku adil untuk setiap kelompok?",
                     "Terjawab" if ok else "Terjawab sebagian", isi,
                     "Kalibrasi kondisional berbobot survei membuat jaminan cakupan berlaku bukan hanya rata-rata, "
                     "tetapi juga untuk kelompok rentan dan irisannya." if ok else
                     "Jaminan cakupan belum merata; kelompok yang tertinggal perlu diberi perhatian khusus.")
    except Exception:
        kartu_tujuan(b, "Tujuan 2", "Apakah cakupan 90% berlaku adil untuk setiap kelompok?", "Belum terjawab",
                     ["Data cakupan per responden tidak lengkap."], "Periksa isi ZIP.")

    c, d = st.columns(2)
    # ---- Tujuan 3: kestabilan skema & cakupan per negara
    try:
        isi = []
        pf = D["pilih_friedman"]
        if pf is not None:
            pf = pf[pf.metode == FOKUS] if "metode" in pf.columns else pf
            sig = pf[pf.p_value < 0.05]["ukuran"].tolist()
            isi.append(f"Uji Friedman antar-skema: hasil <b>{'bergantung' if sig else 'tidak bergantung'}</b> pada "
                       f"cara pembagian data" + (f" (signifikan untuk {daftar(sig)})" if sig else "")
                       + f". Skema terpilih dengan aturan peringkat: <b>{META.get('skema_terpilih', '–')}</b>.")
        else:
            sig = []
            isi.append(f"Skema yang dipakai: <b>{META.get('skema_terpilih', '–')}</b> "
                       "(tabel pemilihan skema tidak ada di folder ini).")
        bawah = pn_fokus[pn_fokus.cakupan < TARGET].sort_values("cakupan")
        isi.append(f"Tingkat negara: <b>{len(pn_fokus) - len(bawah)} dari {len(pn_fokus)}</b> negara mencapai target"
                   + (f"; di bawah target: {daftar([f'{NAMA_NEGARA.get(n, n)} ({pct(v)})' for n, v in zip(bawah.negara, bawah.cakupan)])}." if len(bawah) else "."))
        neg_sig = []
        if bb is not None:
            bn = bb[bb.kelompok.astype(str).str.startswith("Negara")]
            neg_sig = [NAMA_NEGARA.get(str(k).split()[-1], str(k).split()[-1]) for k in bn[bn[kol_p] < 0.05].kelompok]
            isi.append("Uji binomial negara: " + (f"<b>{daftar(neg_sig)}</b> signifikan di bawah target." if neg_sig
                                                   else "tidak ada negara yang signifikan di bawah target."))
        kartu_tujuan(c, "Tujuan 3", "Apakah hasilnya stabil antar-skema dan berlaku di tiap negara?",
                     "Terjawab sebagian" if (sig or neg_sig) else "Terjawab", isi,
                     "Pemilihan skema yang ditetapkan sebelumnya mencegah hasil yang hanya kebetulan; cakupan per "
                     "negara yang belum tercapai menjadi catatan keterbatasan dan arah perbaikan.")
    except Exception:
        kartu_tujuan(c, "Tujuan 3", "Apakah hasilnya stabil antar-skema dan berlaku di tiap negara?", "Belum terjawab",
                     ["Tabel pemilihan skema atau uji binomial tidak lengkap."], "Periksa isi ZIP.")

    # ---- Tujuan 4: faktor penentu di Indonesia
    try:
        imp = D["shap_imp"].iloc[:, 0].sort_values(ascending=False)
        isi = [f"Faktor terkuat peluang <b>tidak punya rekening</b>: <b>{imp.index[0]}</b> "
               f"(rata-rata |φ| {imp.iloc[0]:.3f}), disusul {imp.index[1]} ({imp.iloc[1]:.3f}) dan "
               f"{imp.index[2]} ({imp.iloc[2]:.3f})."]
        if D["shap_int"] is not None and len(D["shap_int"]):
            top = D["shap_int"].sort_values("rata2_|SII|", ascending=False).iloc[0]
            isi.append(f"Interaksi terkuat: <b>{top.fitur_1} × {top.fitur_2}</b> (SII {top.rata2_SII:+.4f}), "
                       + ("artinya kedua faktor <b>saling menggantikan</b> sebagian informasi."
                          if top.rata2_SII < 0 else "artinya kedua faktor <b>saling memperkuat</b>."))
        kartu_tujuan(d, "Tujuan 4", "Faktor apa yang menentukan seseorang di Indonesia belum punya rekening?",
                     "Terjawab", isi,
                     f"Program inklusi di Indonesia paling berpeluang berdampak bila menyasar {imp.index[0]} dan "
                     f"{imp.index[1]}.")
    except Exception:
        kartu_tujuan(d, "Tujuan 4", "Faktor apa yang menentukan seseorang di Indonesia belum punya rekening?",
                     "Belum terjawab", ["Tabel Shapley tidak ditemukan."], "Periksa isi ZIP.")

    # ---- Luaran akhir: triase
    try:
        valid = IND[IND.metode == FOKUS].groupby("kategori").apply(lambda g: wavg((g.y == 0).astype(float), g.w))
        porsi = IND[IND.metode == FOKUS].groupby("kategori").w.sum() / IND[IND.metode == FOKUS].w.sum()
        insight("<b>Luaran akhir (triase kebijakan).</b> "
                + "; ".join(f"{k}: {pct(porsi.get(k, np.nan))} responden, {pct(valid.get(k, np.nan))} di antaranya benar-benar tanpa rekening"
                            for k in WARNA_KAT if k in valid.index)
                + ". Kategori Prioritas tepat sasaran bila porsi tanpa rekeningnya tinggi; porsi Verifikasi yang besar "
                  "menandakan data demografi saja belum cukup untuk memutuskan dengan yakin.")
    except Exception:
        pass

# ============================================================== 2. KALKULATOR
with tab[2]:
    st.markdown('<div class="section">Kalkulator himpunan prediksi</div>', unsafe_allow_html=True)
    st.markdown('<div class="caption">Masukkan karakteristik seseorang. Model memberi peluang tiap status, lalu '
                'kalibrasi conformal mengubahnya menjadi himpunan yang dijamin memuat status sebenarnya '
                f'dengan peluang ≥ {TARGET:.0%}.</div>', unsafe_allow_html=True)
    if KAL is None:
        st.warning("File kalkulator_prediksi.csv tidak ditemukan.")
    else:
        grid = META["nilai_grid"]
        LBL = {"female": ("Jenis kelamin", {0: "Laki-laki", 1: "Perempuan"}),
               "pendidikan": ("Pendidikan", {1: "Dasar", 2: "Menengah", 3: "Tinggi"}),
               "pendapatan": ("Kuintil pendapatan", {1: "1 · termiskin", 2: "2", 3: "3", 4: "4", 5: "5 · terkaya"}),
               "kerja": ("Status kerja", {0: "Tidak bekerja", 1: "Bekerja"}),
               "kota": ("Tempat tinggal", {0: "Desa", 1: "Kota"}),
               "ponsel": ("Punya ponsel", {0: "Tidak", 1: "Ya"}),
               "internet": ("Memakai internet", {0: "Tidak", 1: "Ya"}),
               "usia": ("Usia (tahun)", None)}
        kol_in, kol_out = st.columns(2)
        with kol_in:
            neg = st.selectbox("Negara", META["negara"], index=META["negara"].index("IDN") if "IDN" in META["negara"] else 0,
                               format_func=lambda c: f"{NAMA_NEGARA.get(c, c)} ({c})")
            pilih = {}
            for f in META["fitur"]:
                nilai = grid[f]
                judul, peta = LBL.get(f, (f, None))
                if len(nilai) == 1:
                    pilih[f] = nilai[0]
                elif peta is None:
                    pilih[f] = st.select_slider(judul, options=nilai, value=nilai[len(nilai) // 2])
                else:
                    pilih[f] = st.radio(judul, nilai, format_func=lambda v, p=peta: p.get(int(v), v), horizontal=True,
                                        index=0)
        q = (KAL.negara == neg) & (KAL.metode == metode_aktif)
        for f, v in pilih.items():
            q &= np.isclose(KAL[f].astype(float), float(v))
        baris = KAL[q]
        with kol_out:
            if baris.empty:
                st.warning("Kombinasi tidak ditemukan di tabel kalkulator.")
            else:
                r = baris.iloc[0]
                kat = r.kategori
                chips = "".join(f'<span class="setchip" style="background:{WARNA_KELAS.get(k.strip(), NAVY)}">{k.strip()}</span>'
                                for k in r.himpunan.strip("{}").split(","))
                st.markdown(f"**Himpunan prediksi ({metode_aktif})**<br>{chips}", unsafe_allow_html=True)
                st.markdown(f'Kategori kebijakan: <span class="badge" style="background:{WARNA_KAT[kat]}">{kat}</span>',
                            unsafe_allow_html=True)
                arti = {"Prioritas": "Model yakin orang ini **belum punya rekening** → sasaran utama program.",
                        "Verifikasi": "Model **ragu** di antara beberapa status → perlu dicek di lapangan.",
                        "Terlayani": "Model yakin orang ini **sudah punya rekening** → bukan prioritas program."}
                st.markdown(arti[kat])
                pk = pd.DataFrame({"Status": KODE, "Peluang": [r[f"p_{k}"] for k in KODE]})
                pk["Masuk himpunan"] = [k in r.himpunan for k in KODE]
                fig = px.bar(pk, x="Peluang", y="Status", orientation="h", text=pk.Peluang.map(lambda v: f"{v:.0%}"),
                             color="Status", color_discrete_map=WARNA_KELAS)
                fig.update_traces(marker_line_width=[3 if m else 0 for m in pk["Masuk himpunan"]], marker_line_color=NAVY,
                                  textposition="outside")
                fig.update_xaxes(tickformat=".0%", range=[0, 1.1]); fig.update_layout(showlegend=False)
                st.plotly_chart(gaya_fig(fig.update_layout(title="Peluang tiap status (garis tebal = masuk himpunan)"), 280),
                                use_container_width=True)
                if len(METODE) > 1:
                    cmp_rows = []
                    for m in METODE:
                        qq = (KAL.negara == neg) & (KAL.metode == m)
                        for f, v in pilih.items():
                            qq &= np.isclose(KAL[f].astype(float), float(v))
                        if qq.any():
                            rr = KAL[qq].iloc[0]
                            cmp_rows.append({"Metode": m, "Himpunan": rr.himpunan, "Ambang q̂": round(rr.ambang_q, 3),
                                             "Kategori": rr.kategori})
                    st.markdown("**Perbandingan metode kalibrasi**")
                    st.dataframe(pd.DataFrame(cmp_rows), hide_index=True, use_container_width=True)

        st.markdown('<div class="section">Simulasi: apa yang berubah jika satu faktor diubah?</div>', unsafe_allow_html=True)
        faktor = [f for f in META["fitur"] if len(grid[f]) > 1]
        f_ubah = st.selectbox("Faktor yang diubah", faktor, format_func=lambda f: LBL.get(f, (f,))[0],
                              index=faktor.index("internet") if "internet" in faktor else 0)
        qq = (KAL.negara == neg) & (KAL.metode == metode_aktif)
        for f, v in pilih.items():
            if f != f_ubah:
                qq &= np.isclose(KAL[f].astype(float), float(v))
        sim = KAL[qq].sort_values(f_ubah)
        if len(sim):
            peta = LBL.get(f_ubah, (f_ubah, None))[1]
            sim = sim.assign(nilai=sim[f_ubah].map(lambda v: peta.get(int(v), v) if peta else v).astype(str))
            ml = sim.melt(id_vars=["nilai", "himpunan", "kategori"], value_vars=[f"p_{k}" for k in KODE],
                          var_name="Status", value_name="Peluang")
            ml["Status"] = ml.Status.str.replace("p_", "", regex=False)
            fig = px.bar(ml, x="nilai", y="Peluang", color="Status", color_discrete_map=WARNA_KELAS, barmode="stack",
                         hover_data=["himpunan", "kategori"])
            fig.update_yaxes(tickformat=".0%")
            for _, rr in sim.iterrows():
                fig.add_annotation(x=rr.nilai, y=1.06, text=f"{rr.himpunan}<br><b>{rr.kategori}</b>", showarrow=False,
                                   font=dict(size=11, color=WARNA_KAT[rr.kategori]))
            fig.update_layout(xaxis_title=LBL.get(f_ubah, (f_ubah,))[0])
            st.plotly_chart(gaya_fig(fig, 420), use_container_width=True)
        st.caption(META.get("catatan_kalkulator", ""))

# ============================================================== 3. CAKUPAN PER KELOMPOK
with tab[3]:
    st.markdown('<div class="section">Apakah jaminan cakupan berlaku untuk semua kelompok?</div>', unsafe_allow_html=True)
    st.markdown('<div class="caption">Cakupan = persentase responden uji yang status sebenarnya masuk ke himpunan prediksi '
                '(tertimbang bobot survei), dirata-ratakan atas seed final.</div>', unsafe_allow_html=True)
    if len(ck_all):
        urut = ck_all[ck_all.metode == FOKUS].sort_values("cakupan").kelompok.tolist()
        fig = px.scatter(ck_all, x="cakupan", y="kelompok", color="metode", error_x="sd",
                         category_orders={"kelompok": urut, "metode": METODE}, color_discrete_map=WARNA_METODE,
                         hover_data={"n": True, "ukuran": ":.2f", "cakupan": ":.1%"})
        fig.update_traces(marker=dict(size=13, line=dict(color="white", width=1.5)))
        fig.add_vline(x=TARGET, line_dash="dash", line_color=RED)
        fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(gaya_fig(fig.update_layout(title="Cakupan per kelompok"), 560), use_container_width=True)

        a, b = st.columns(2)
        with a:
            st.markdown("**Kelompok beririsan**")
            t = ck_all[ck_all.kelompok.isin(BERIRISAN)].pivot(index="kelompok", columns="metode", values="cakupan")[METODE]
            st.dataframe(t.style.format("{:.1%}").background_gradient(cmap="RdYlGn", vmin=TARGET - 0.04, vmax=TARGET + 0.04),
                         use_container_width=True)
        with b:
            st.markdown("**Trade-off: cakupan kelompok terburuk vs ukuran himpunan**")
            tt = ck_all[ck_all.kelompok != "Semua"].groupby("metode").agg(terburuk=("cakupan", "min"))
            tt["ukuran"] = ck_all[ck_all.kelompok == "Semua"].set_index("metode").ukuran
            fig = px.scatter(tt.reset_index(), x="ukuran", y="terburuk", color="metode", text="metode",
                             color_discrete_map=WARNA_METODE)
            fig.update_traces(marker=dict(size=22), textposition="top center")
            fig.add_hline(y=TARGET, line_dash="dash", line_color=RED)
            fig.update_yaxes(tickformat=".1%"); fig.update_layout(showlegend=False,
                                                                   xaxis_title="Ukuran himpunan (kecil = informatif)",
                                                                   yaxis_title="Cakupan kelompok terburuk")
            st.plotly_chart(gaya_fig(fig, 320), use_container_width=True)
    if D["binom"] is not None:
        with st.expander("Uji binomial: apakah cakupan kelompok terbukti di bawah 90%? (metode kondisional)"):
            bb = D["binom"].copy()
            bb["Kesimpulan"] = np.where(bb.iloc[:, -1] < 0.05, "⚠️ di bawah target", "✅ tidak terbukti di bawah")
            st.dataframe(bb.style.format({"cakupan": "{:.1%}", bb.columns[-2]: "{:.4f}"}), hide_index=True,
                         use_container_width=True)

# ============================================================== 4. NEGARA & TRIASE
with tab[4]:
    st.markdown('<div class="section">Peta prioritas kebijakan</div>', unsafe_allow_html=True)
    if len(pn_m):
        pilih_peta = st.radio("Warna peta", ["Prioritas", "Verifikasi", "tanpa_rekening", "cakupan"], horizontal=True,
                              format_func=lambda v: {"tanpa_rekening": "% tanpa rekening", "cakupan": "Cakupan"}.get(v, f"% {v}"))
        skala = {"Prioritas": "Reds", "Verifikasi": "YlOrBr", "tanpa_rekening": "OrRd", "cakupan": "Greens"}[pilih_peta]
        fig = px.choropleth(pn_m, locations="negara", color=pilih_peta, color_continuous_scale=skala,
                            hover_name=pn_m.negara.map(lambda c: NAMA_NEGARA.get(c, c)),
                            hover_data={"Prioritas": ":.1%", "Verifikasi": ":.1%", "Terlayani": ":.1%",
                                        "cakupan": ":.1%", "negara": False})
        fig.update_geos(showcountries=True, countrycolor="#B8C4CE", showcoastlines=False, showframe=False,
                        projection_type="natural earth", lataxis_range=[-40, 60], lonaxis_range=[-90, 150])
        fig.update_coloraxes(colorbar_tickformat=".0%")
        st.plotly_chart(gaya_fig(fig, 430), use_container_width=True)

        tri = pn_m.assign(Negara=pn_m.negara.map(lambda c: NAMA_NEGARA.get(c, c))).sort_values("Prioritas")
        ml = tri.melt(id_vars="Negara", value_vars=list(WARNA_KAT), var_name="Kategori", value_name="Porsi")
        fig = px.bar(ml, y="Negara", x="Porsi", color="Kategori", orientation="h", color_discrete_map=WARNA_KAT,
                     text=ml.Porsi.map(lambda v: f"{v:.0%}" if v >= 0.06 else ""))
        fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(gaya_fig(fig.update_layout(title=f"Triase per negara ({metode_aktif})"), 460),
                        use_container_width=True)
        valid = IND_M.groupby("kategori").apply(lambda d: wavg((d.y == 0).astype(float), d.w))
        c = st.columns(len(valid))
        for i, (k, v) in enumerate(valid.items()):
            kpi(c[i], f"Benar-benar tanpa rekening · {k}", pct(v), "validasi aturan triase",
                {"Prioritas": "red", "Verifikasi": "", "Terlayani": "teal"}.get(k, ""))
        insight("Kategori <b>Prioritas</b> yang tepat sasaran ditandai porsi “benar-benar tanpa rekening” yang tinggi; "
                "kategori <b>Terlayani</b> sebaliknya harus rendah. Porsi <b>Verifikasi</b> yang besar berarti data "
                "demografi saja belum cukup untuk memutuskan dengan yakin.")

# ============================================================== 5. KINERJA MODEL
with tab[5]:
    st.markdown('<div class="section">Model mana yang memberi probabilitas terbaik?</div>', unsafe_allow_html=True)
    st.markdown('<div class="caption">Log-loss dipakai sebagai metrik utama karena conformal memakai probabilitas.</div>',
                unsafe_allow_html=True)
    if D["akurasi"] is not None:
        ak = D["akurasi"]
        N_BLOK = max(1, len(META.get("seeds_final", [])) * len(META["negara"]))
        tabel = pd.DataFrame({"Log-loss": ak[("log_loss", "mean")], "SD": ak[("log_loss", "std")],
                              "Macro-F1": ak[("macro_f1", "mean")], "Akurasi": ak[("akurasi", "mean")]}).sort_values("Log-loss")
        kiri, kanan = st.columns(2)
        with kiri:
            warna = [TEAL if "Ensemble" in m else (GOLD if m in ("TabPFNv2", "TabICLv2") else GREY) for m in tabel.index]
            fig = go.Figure(go.Bar(x=tabel["Log-loss"], y=tabel.index, orientation="h", marker_color=warna,
                                   error_x=dict(type="data", array=tabel.SD / np.sqrt(N_BLOK), color="#9AA9B6"),
                                   text=tabel["Log-loss"].map(lambda v: f"{v:.4f}"), textposition="outside"))
            fig.update_yaxes(autorange="reversed")
            fig.update_xaxes(range=[tabel["Log-loss"].min() * 0.95, tabel["Log-loss"].max() * 1.05])
            st.plotly_chart(gaya_fig(fig.update_layout(title="Log-loss data uji (± galat baku; lebih kecil lebih baik)"), 420),
                            use_container_width=True)
        with kanan:
            st.dataframe(tabel.style.format("{:.4f}").highlight_min(subset=["Log-loss"], color="#CDEBE3")
                         .highlight_max(subset=["Macro-F1", "Akurasi"], color="#F6E7C1"), use_container_width=True)
            if D["peringkat"] is not None:
                pr = D["peringkat"].iloc[:, 0].sort_values()
                insight(f"Peringkat Friedman terbaik: <b>{pr.index[0]}</b> ({pr.iloc[0]:.2f}), "
                        f"lalu {pr.index[1]} ({pr.iloc[1]:.2f}).")
    if D["wilcoxon"] is not None:
        st.markdown("**Uji Wilcoxon: apakah ensemble signifikan lebih baik?**")
        w = D["wilcoxon"].copy()
        w["Hasil"] = np.where(w.p_value < 0.05, "✅ ensemble lebih baik", "≈ setara")
        st.dataframe(w.style.format({"median_selisih": "{:+.5f}", "p_value": "{:.4f}", "W": "{:.0f}"}),
                     hide_index=True, use_container_width=True)
    bobot = META["ensemble"].get("bobot_seed_kalkulator", {})
    if bobot:
        fig = px.pie(names=list(bobot), values=list(bobot.values()), hole=.55,
                     color_discrete_sequence=[GOLD, TEAL, GREY])
        fig.update_layout(title="Bobot ensemble (seed final pertama)")
        st.plotly_chart(gaya_fig(fig, 300), use_container_width=True)

# ============================================================== 6. PEMILIHAN SKEMA
with tab[6]:
    st.markdown('<div class="section">Skema pembagian data mana yang paling stabil?</div>', unsafe_allow_html=True)
    st.markdown('<div class="caption">Lima skema dibandingkan dengan 10 pengulangan (seed 0–9). Skema terpilih lalu '
                'dijalankan ulang pada seed baru untuk hasil final.</div>', unsafe_allow_html=True)
    pr = D["pilih_ring"]
    if pr is not None:
        pr = pr.sort_values("skor")
        c = st.columns(4)
        best = pr.iloc[0]
        kpi(c[0], "Skema terpilih", best.skema, f"skor rata-rata peringkat {best.skor:.2f}", "teal")
        kpi(c[1], "Cakupan rata-rata", pct(best.cakupan_mean), f"SD {best.cakupan_sd*100:.2f} poin")
        kpi(c[2], "Kelompok terburuk", pct(best.terburuk_kelompok), str(best.kelompok_terburuk),
            "teal" if best.terburuk_kelompok >= TARGET else "red")
        kpi(c[3], "Data kalibrasi", f"{best.n_kal:,.0f}".replace(",", "."), "observasi per pengulangan", "navy")
        if D["pilih_kel"] is not None:
            pk = D["pilih_kel"]
            ps = pk[pk.kelompok == "Semua"][["skema", "seed", "metode", "cakupan", "ukuran"]]
            pw = pk[(pk.kelompok != "Semua") & (~pk.kelompok.str.startswith("Negara"))].groupby(
                ["skema", "seed", "metode"]).cakupan.min().rename("terburuk").reset_index()
            ps = ps.merge(pw, on=["skema", "seed", "metode"])
            a, b = st.columns(2)
            for kol, var, judul in [(a, "terburuk", "Cakupan kelompok terburuk per pengulangan"),
                                    (b, "ukuran", "Ukuran himpunan per pengulangan")]:
                fig = px.box(ps, x="skema", y=var, color="metode", points="all", color_discrete_map=WARNA_METODE,
                             category_orders={"skema": pr.skema.tolist()},
                             labels={"terburuk": "Cakupan kelompok terburuk", "ukuran": "Ukuran himpunan",
                                     "skema": "", "metode": "Metode"})
                if var == "terburuk":
                    fig.add_hline(y=TARGET, line_dash="dash", line_color=RED); fig.update_yaxes(tickformat=".0%")
                fig.update_layout(title=judul, xaxis_title="")
                kol.plotly_chart(gaya_fig(fig, 400), use_container_width=True)
        st.dataframe(pr[["skema", "cakupan_mean", "cakupan_sd", "terburuk_kelompok", "kelompok_terburuk",
                         "terburuk_seed_sd", "ukuran", "n_kal", "skor"]].style.format(
            {"cakupan_mean": "{:.2%}", "cakupan_sd": "{:.4f}", "terburuk_kelompok": "{:.2%}", "terburuk_seed_sd": "{:.4f}",
             "ukuran": "{:.3f}", "n_kal": "{:,.0f}", "skor": "{:.2f}"}).highlight_min(subset=["skor"], color="#CDEBE3"),
            hide_index=True, use_container_width=True)
    if D["pilih_friedman"] is not None:
        with st.expander("Uji Friedman antar-skema"):
            f = D["pilih_friedman"].copy()
            f["Kesimpulan"] = np.where(f.p_value < 0.05, "bergantung pada skema", "stabil antar-skema")
            st.dataframe(f.style.format({"chi2": "{:.2f}", "p_value": "{:.4f}"}), hide_index=True, use_container_width=True)
    if D["pilih_ks"] is not None:
        with st.expander("Kondisional vs split per skema (Wilcoxon)"):
            st.dataframe(D["pilih_ks"].style.format({"kondisional": "{:.2%}", "split": "{:.2%}",
                                                    "kondisional_lebih_tinggi": "{:.0%}", "p_value": "{:.4f}"}),
                         hide_index=True, use_container_width=True)

# ============================================================== 7. SHAPLEY
with tab[7]:
    st.markdown('<div class="section">Apa yang membuat seseorang di Indonesia tidak punya rekening?</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="caption">Nilai Shapley membagi peluang “tanpa rekening” secara adil ke setiap faktor; '
                'indeks interaksi mengukur efek gabungan dua faktor.</div>', unsafe_allow_html=True)
    if D["shap_imp"] is not None:
        a, b = st.columns(2)
        imp = D["shap_imp"].iloc[:, 0].sort_values()
        fig = go.Figure(go.Bar(x=imp.values, y=imp.index, orientation="h",
                               marker_color=[GOLD if i >= len(imp) - 3 else TEAL for i in range(len(imp))],
                               text=[f"{v:.3f}" for v in imp.values], textposition="outside"))
        a.plotly_chart(gaya_fig(fig.update_layout(title="Rata-rata |nilai Shapley|"), 380), use_container_width=True)
        if D["shap_int"] is not None:
            si = D["shap_int"]
            f_all = sorted(set(si.fitur_1) | set(si.fitur_2))
            M = pd.DataFrame(0.0, index=f_all, columns=f_all)
            for _, r in si.iterrows():
                M.loc[r.fitur_1, r.fitur_2] = M.loc[r.fitur_2, r.fitur_1] = r.rata2_SII
            lim = float(np.abs(M.values).max()) or 1
            fig = px.imshow(M, color_continuous_scale=[[0, TEAL], [0.5, "#FFFFFF"], [1, RED]], zmin=-lim, zmax=lim, text_auto=".3f", aspect="auto")
            b.plotly_chart(gaya_fig(fig.update_layout(title="Interaksi antarfaktor (rata-rata SII)"), 380),
                           use_container_width=True)
            top = si.sort_values("rata2_|SII|", ascending=False).iloc[0]
            insight(f"Interaksi terkuat: <b>{top.fitur_1} × {top.fitur_2}</b> (SII rata-rata {top.rata2_SII:+.3f}). "
                    + ("Nilai negatif berarti kedua faktor saling menggantikan sebagian." if top.rata2_SII < 0
                       else "Nilai positif berarti kedua faktor saling memperkuat."))
    if D["shap"] is not None and len(D["shap"]):
        sh = D["shap"]
        st.markdown("**Penjelasan per responden**")
        urut = sh.sort_values("p_tanpa_rekening", ascending=False).reset_index(drop=True)
        i = st.slider("Pilih responden (diurutkan dari peluang tanpa rekening tertinggi)", 1, len(urut), 1) - 1
        r = urut.iloc[i]
        fit = [c.replace("shap_", "") for c in sh.columns if c.startswith("shap_")]
        nilai = [r[f"shap_{f}"] for f in fit]
        o = np.argsort(np.abs(nilai))[::-1]
        fig = go.Figure(go.Waterfall(orientation="h", measure=["absolute"] + ["relative"] * len(fit) + ["total"],
                                     y=["Rata-rata dasar"] + [f"{fit[j]} = {r[f'nilai_{fit[j]}']:.0f}" for j in o] + ["Peluang responden"],
                                     x=[r.basis] + [nilai[j] for j in o] + [r.p_tanpa_rekening],
                                     increasing=dict(marker_color=RED), decreasing=dict(marker_color=TEAL),
                                     totals=dict(marker_color=NAVY), connector=dict(line=dict(color="#C9D3DC"))))
        fig.update_yaxes(autorange="reversed"); fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(gaya_fig(fig.update_layout(title=f"Peluang tanpa rekening: {r.p_tanpa_rekening:.0%} "
                                                         f"(rata-rata {r.basis:.0%})"), 420), use_container_width=True)

# ============================================================== 8. DATA
with tab[8]:
    st.markdown('<div class="section">Penjelajah data responden uji</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    kat_f = a.multiselect("Kategori", list(WARNA_KAT), default=list(WARNA_KAT))
    kel_f = b.selectbox("Kelompok", list(KELOMPOK))
    cak_f = c.radio("Status cakupan", ["Semua", "Tercakup", "Tidak tercakup"], horizontal=True)
    d = IND_M[IND_M.kategori.isin(kat_f)]
    d = d[np.asarray(KELOMPOK[kel_f](d))]
    if cak_f != "Semua":
        d = d[d.tercakup == (1 if cak_f == "Tercakup" else 0)]
    kolom = ["seed", "negara", "kelas_sebenarnya", "himpunan", "ukuran", "tercakup", "kategori"] + \
            [f"p_{k}" for k in KODE] + META["fitur"] + ["w"]
    kolom = [k for k in kolom if k in d.columns]
    st.caption(f"{len(d):,} baris".replace(",", "."))
    st.dataframe(d[kolom].head(2000), hide_index=True, use_container_width=True)
    st.download_button("⬇️ Unduh data terfilter (CSV)", d[kolom].to_csv(index=False).encode(),
                       file_name="responden_terfilter.csv", mime="text/csv")

st.markdown(f"<div style='text-align:center;color:#8A9A95;font-size:.8rem;margin-top:24px'>"
            f"Final Project Analisis Data Lanjut · Departemen Statistika ITS · Data: World Bank Global Findex 2025 · "
            f"{' + '.join(META['ensemble']['komponen'])} · {versi}</div>", unsafe_allow_html=True)
