# Deneme ve düzeltme notları

İlk çalıştırmada yedi bağlantılı mimariden Web 1'i çıkardım. İkinci sunucu çalışsa da görsel analizi servisi tek başına kaldı. İki web sunucusunu birbirine bağlamayı denedim. Bu değişiklik işe yaramadı çünkü görsel analizi servisinin başka bir komşusu yoktu. Yeni bağlantının uçlarını Web 2 ve görsel analizi servisi olarak değiştirdiğimde kesme noktası sayısı sıfıra düştü.

İlk ve ikinci yapıyı aynı anda karşılaştırabilmek için yeni kenarı grafın bir kopyasına ekledim. Sonucu kontrol etmek için iki yapıdaki bileşenleri sırayla çıkarıp her seferinde kalan grafın bağlantısını sınadım. Ayrıca fotoğraf deposunun ülke kodunu testte DE'den TR'ye çevirdim ve uyarının kaybolduğunu gördüm. Tanımsız bir uç girildiğinde NetworkX'in kendiliğinden yeni düğüm oluşturmasını önlemek için kenarları eklemeden önce iki ucun da tanımlı olmasını şart koştum.
