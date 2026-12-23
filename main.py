"""Regal Estate için bağlantı ve veri konumu analizi."""
import json
from pathlib import Path

import networkx as nx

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
