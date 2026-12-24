"""Her test mimari.json'u yeniden okur, asıl çıktıları değiştirmez."""
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import networkx as nx
from PIL import Image

import main


class MimariTesti(unittest.TestCase):
    def setUp(self):
        self.girdi = main.KOK / "mimari.json"
        self.veri = json.loads(self.girdi.read_text(encoding="utf-8"))

    def test_iki_yapi(self):
        ilk, son = main.karsilastir(self.veri)
        self.assertEqual((len(ilk), ilk.number_of_edges()), (6, 7))
        self.assertEqual((len(son), son.number_of_edges()), (6, 8))
        self.assertFalse(ilk.has_edge("web2", "yz"))

    def test_kopan_gruplar(self):
        ilk, son = main.karsilastir(self.veri)
        sonuc = main.analiz(ilk)
        self.assertEqual(sonuc["kesme_noktalari"], ["web1"])
        self.assertEqual(sonuc["silinince_kalan_gruplar"]["web1"],
                         [["db", "foto", "lb", "web2"], ["yz"]])
        self.assertEqual(main.analiz(son)["kesme_noktalari"], [])
        self.assertEqual(len(ilk), 6)

    def test_her_bileseni_tek_tek_sil(self):
        for graf in main.karsilastir(self.veri):
            bulunan = []
            for kod in graf:
                deneme = graf.copy()
                deneme.remove_node(kod)
                if not nx.is_connected(deneme):
                    bulunan.append(kod)
            self.assertEqual(sorted(bulunan), main.analiz(graf)["kesme_noktalari"])

    def test_iki_web_sunucusu_ayni_anda_kaldirilirsa(self):
        ilk, ikinci = main.karsilastir(self.veri)
        for ad, graf in [("ilk", ilk), ("ikinci", ikinci)]:
            with self.subTest(yapi=ad):
                deneme = graf.copy()
                deneme.remove_nodes_from(["web1", "web2"])
                gruplar = list(nx.connected_components(deneme))
                self.assertCountEqual(gruplar, [{"lb"}, {"db"}, {"foto"}, {"yz"}])
                self.assertEqual(deneme.number_of_edges(), 0)

    def test_farkli_baglanti(self):
        self.veri["ek_baglanti"] = ["web1", "web2"]
        ilk, son = main.karsilastir(self.veri)
        self.assertEqual(main.analiz(son)["kesme_noktalari"], ["web1"])

    def test_zaten_var_olan_kenar(self):
        self.veri["ek_baglanti"] = ["yz", "web1"]
        ilk, son = main.karsilastir(self.veri)
        self.assertEqual(main.analiz(ilk), main.analiz(son))

    def test_veri_konumu(self):
        graf = main.graf_kur(self.veri)
        self.assertEqual([u["id"] for u in main.kvkk_kontrol(graf)], ["foto"])
        graf.nodes["foto"]["ulke"] = "TR"
        self.assertEqual(main.kvkk_kontrol(graf), [])
        graf.nodes["yz"]["kisisel_veri"] = True
        self.assertEqual([u["id"] for u in main.kvkk_kontrol(graf)], ["yz"])

    def test_bozuk_kenarlar(self):
        for kenar in [["web1", "yok"], ["db", "db"], ["web2", "lb"], ["lb"]]:
            with self.subTest(kenar=kenar), self.assertRaises(ValueError):
                main.graf_kur({**self.veri, "baglantilar": self.veri["baglantilar"] + [kenar]})

    def test_ayrik_graf(self):
        self.veri["baglantilar"].remove(["web1", "yz"])
        with self.assertRaisesRegex(ValueError, "bağlantılı"):
            main.graf_kur(self.veri)

    def test_tekrar_eden_kimlik(self):
        self.veri["bilesenler"].append(self.veri["bilesenler"][0])
        with self.assertRaisesRegex(ValueError, "benzersiz"):
            main.graf_kur(self.veri)

    def test_urun_kaynaklari(self):
        for b in self.veri["bilesenler"]:
            self.assertEqual(set(b["urunler"]), {"AWS", "Azure", "Google"})
            for urun in b["urunler"].values():
                self.assertTrue(urun["ad"])
                self.assertTrue(urun["kaynak"].startswith("https://"))

    def test_dosyalar(self):
        with TemporaryDirectory() as gecici, redirect_stdout(io.StringIO()):
            klasor = Path(gecici)
            main.calistir(self.girdi, klasor)
            self.assertEqual({p.name for p in klasor.iterdir()},
                             {"analiz.json", "kvkk_raporu.json", "yorum.md", "mimari.png"})
            rapor = json.loads((klasor / "analiz.json").read_text(encoding="utf-8"))
            self.assertEqual(rapor["ilk"]["kesme_noktalari"], ["web1"])
            self.assertEqual(rapor["ikinci"]["kesme_noktalari"], [])
            with Image.open(klasor / "mimari.png") as grafik:
                self.assertEqual(grafik.format, "PNG")
                grafik.verify()
            self.assertIn("Web 1", (klasor / "yorum.md").read_text(encoding="utf-8"))
            self.assertIn("foto", (klasor / "kvkk_raporu.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
