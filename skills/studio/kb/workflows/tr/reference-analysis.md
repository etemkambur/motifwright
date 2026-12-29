# Referans analizi (sesi anonim özellik kartına çevir, sıfır taklit)

1. Kullanıcıdan ses dosyasını ve (isteğe bağlı) soyut bir etiket al. Sanatçı/parça adı İSTEME ve yazma.
2. `python tools/analyze_reference.py <dosya> --out reference_cards/ref_<NNN>.json --label "<soyut etiket>"`
3. Kartı özetle: tempo, tonalite, akor döngüsü, bant dağılımı, enerji eğrisi, yapı sınırları. Bunlar otomatik tahmindir; emin değilsen söyle.
4. Kullanıcı isterse kartlardan yeni bir `styles/<ad>.yaml` stil profili türet (isim yok, sayı var).
