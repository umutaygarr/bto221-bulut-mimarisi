"""Regal Estate için bağlantı ve veri konumu analizi."""
import json
from pathlib import Path

import matplotlib
import networkx as nx

matplotlib.use("Agg")  # Pencere açmadan PNG üret.
import matplotlib.pyplot as plt

KOK = Path(__file__).resolve().parent


def baglanti_kontrol(graf, baglanti):
    if not isinstance(baglanti, list) or len(baglanti) != 2:
        raise ValueError("Her bağlantı iki uçtan oluşmalı.")
    a, b = baglanti
    if a not in graf or b not in graf or a == b:
        raise ValueError(f"Tanımsız uç veya öz döngü: {baglanti}")


def graf_kur(veri):
    """Bağlantılar erişim yönünü değil, iki bileşenin komşuluğunu gösterir."""
    graf = nx.Graph()
    for b in veri["bilesenler"]:
        if not b["id"] or b["id"] in graf:
            raise ValueError("Bileşen kimlikleri dolu ve benzersiz olmalı.")
        if type(b["kisisel_veri"]) is not bool or len(b["ulke"]) != 2:
            raise ValueError("Veri bayrağını ve iki harfli ülke kodunu kontrol edin.")
        graf.add_node(b["id"], **b)
    if not 5 <= len(graf) <= 7:
        raise ValueError("Mimari 5 ile 7 arasında bileşen içermeli.")
    for kenar in veri["baglantilar"]:
        baglanti_kontrol(graf, kenar)
        if graf.has_edge(*kenar):
            raise ValueError(f"Yinelenen bağlantı: {kenar}")
        graf.add_edge(*kenar)
    if not nx.is_connected(graf):
        raise ValueError("Başlangıç mimarisi bağlantılı olmalı.")
    return graf


def analiz(graf):
    """Kesme noktalarını bul ve her kayıpta kalan grupları göster."""
    kritik = sorted(nx.articulation_points(graf))
    gruplar = {}
    for dugum in kritik:
        kopya = graf.copy()
        kopya.remove_node(dugum)
        gruplar[dugum] = sorted(sorted(g) for g in nx.connected_components(kopya))
    return {
        "bilesen_sayisi": len(graf),
        "baglanti_sayisi": graf.number_of_edges(),
        "kesme_noktalari": kritik,
        "silinince_kalan_gruplar": gruplar,
    }


def kvkk_kontrol(graf):
    """Bu ders kuralı inceleme gerektiren kayıtları işaretler."""
    uyarilar = []
    for kimlik, b in graf.nodes(data=True):
        if b["kisisel_veri"] and b["ulke"].upper() != "TR":
            uyarilar.append({"id": kimlik, "ad": b["ad"], "ulke": b["ulke"],
                             "uyari": "Yurt dışında kişisel veri depolama senaryosunu inceleyin."})
    return uyarilar


def karsilastir(veri):
    ilk = graf_kur(veri)
    ek = veri["ek_baglanti"]
    baglanti_kontrol(ilk, ek)
    ikinci = ilk.copy()
    ikinci.add_edge(*ek)
    return ilk, ikinci


def diyagram(graflar, rapor, hedef):
    """Kırmızı kutu kesme noktası, kesikli çizgi yeni bağlantıdır."""
    lacivert, kirmizi, yesil = "#142F4B", "#B83927", "#007462"
    sekil, alanlar = plt.subplots(1, 2, figsize=(16, 7.6))
    sekil.subplots_adjust(left=0.02, right=0.98, bottom=0.13, top=0.78, wspace=0.04)
    sekil.text(0.04, 0.91, "Regal Estate | Bulut mimarisi", color=lacivert, size=25, weight="bold")
    for i, (graf, ax) in enumerate(zip(graflar, alanlar)):
        sonuc = rapor[["ilk", "ikinci"][i]]
        baslik = ["İlk yapı", "İkinci yapı"][i]
        ax.set_title(f"{baslik}   /   {graf.number_of_edges()} bağlantı", color=lacivert,
                     weight="bold", size=17, pad=12)
        ax.set(xlim=(-5.8, 5.8), ylim=(-4, 4))
        ax.axis("off")
        konum = nx.get_node_attributes(graf, "konum")
        for a, b in graf.edges:
            yeni = not graflar[0].has_edge(a, b)
            x1, y1 = konum[a]
            x2, y2 = konum[b]
            ax.plot([x1, x2], [y1, y2], color=yesil if yeni else "#98ADBF",
                    lw=3.2 if yeni else 2.2, ls="--" if yeni else "-")
        for kod, b in graf.nodes(data=True):
            renk = kirmizi if kod in sonuc["kesme_noktalari"] else lacivert
            ax.text(*konum[kod], b["ad"], color="white", size=13, weight="bold",
                    ha="center", va="center", bbox=dict(boxstyle="round,pad=0.65", fc=renk, ec="none"))
        sayi = len(sonuc["kesme_noktalari"])
        ax.text(0, -3.92, f"Kesme noktası sayısı: {sayi}", ha="center", size=15,
                color=kirmizi if sayi else yesil, weight="bold")
    sekil.text(0.5, 0.042, "Kırmızı kutu kesme noktasını, yeşil kesikli çizgi eklenen bağlantıyı gösterir.",
               ha="center", size=13, color="#415773")
    sekil.savefig(hedef, dpi=135, facecolor="white")
    plt.close(sekil)


def yorumla(ilk, rapor):
    cumleler = []
    for kod, gruplar in rapor["ilk"]["silinince_kalan_gruplar"].items():
        adlar = [", ".join(ilk.nodes[k]["ad"] for k in grup) for grup in gruplar]
        cumleler.append(f"{ilk.nodes[kod]['ad']} çıkarıldığında kalan bileşenler "
                        f"{len(gruplar)} gruba ayrılıyor ({' / '.join(adlar)}).")
    if not cumleler:
        cumleler.append("İlk yapıda kesme noktası bulunmadı.")
    a, b = rapor["ek_baglanti"]
    durum = "zaten var" if ilk.has_edge(a, b) else "ikinci yapıda eklendi"
    cumleler.append(f"{ilk.nodes[a]['ad']} ile {ilk.nodes[b]['ad']} arasındaki bağlantı {durum}.")
    kalan = rapor["ikinci"]["kesme_noktalari"]
    cumleler.append(f"İkinci yapıda kesme noktası sayısı {len(kalan)}.")
    cumleler.append("Bağlantıların korunması hizmetin kesintisiz çalışacağını garanti etmez.")
    return " ".join(cumleler)


def calistir(girdi, cikti):
    veri = json.loads(girdi.read_text(encoding="utf-8"))
    ilk, ikinci = karsilastir(veri)
    rapor = {"ilk": analiz(ilk), "ikinci": analiz(ikinci), "ek_baglanti": veri["ek_baglanti"]}
    uyarilar = kvkk_kontrol(ilk)
    yorum = yorumla(ilk, rapor)
    cikti.mkdir(exist_ok=True, parents=True)
    for ad, sonuc in [("analiz.json", rapor), ("kvkk_raporu.json", uyarilar)]:
        metin = json.dumps(sonuc, indent=2, ensure_ascii=False)
        (cikti / ad).write_text(metin + "\n", encoding="utf-8", newline="\n")
    (cikti / "yorum.md").write_text(yorum + "\n", encoding="utf-8", newline="\n")
    diyagram([ilk, ikinci], rapor, cikti / "mimari.png")
    print(yorum)
    print(f"KVKK kontrolü: {len(uyarilar)} uyarı. Çıktılar: {cikti.name}/")


if __name__ == "__main__":
    try:
        calistir(KOK / "mimari.json", KOK / "outputs")
    except (OSError, ValueError, KeyError, TypeError) as hata:
        raise SystemExit(f"İşlem tamamlanamadı: {hata}") from hata
