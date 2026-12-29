# HumanChess • Maia‑3

Ana yüzde, aynı puandaki bir rakibe karşı seçili puanın hamle dağılımından gelir. Stockfish 17.1 Lite tüm yasal hamleleri karşılaştırır. En iyi hamleye en fazla 20 centipawn uzaklıktakilerin olasılıkları toplanır. Mat puanında işaret ve mesafe aynı olmalıdır. %60 üstü Kolay, %30–60 Orta, %30 altı Zor. Etiket hamle seçimini anlatır, oyuncunun tüm diziyi gördüğünü göstermez. Derinlik 6’dan 14’e ilerlerken sonuç değişebilir.

[Çalışmada](https://arxiv.org/html/2605.19091v1) eğitim için Ocak 2023 – Temmuz 2025 Lichess Blitz oyunları kullanılmıştır. Model süre almaz. İki Elo girdisine de seçili puan verilir. Chess.com değeri doğrudan girildiğinden sonuç yaklaşık kabul edilmelidir. Tempo, hesap puanını ve alttaki grup istatistiklerini değiştirebilir.

## Gerçek hamlelerle karşılaştırma

[Ocak 2025 Lichess CC0](https://database.lichess.org/) arşivinin ilk 100 MiB bölümünde her grupta ilk 100 uygun maçtan maç kimliğinin özetiyle birer yarım hamle seçildi. 500 karar, 477 farklı FEN, gözlenen puanlar 590–2493. Tekrarlanan açılışlar dahil. Testte aynı motor tüm yasal hamleleri derinlik 8'de değerlendirdi. Her karar için tahmin yukarıdaki toplam, sonuç ise oynanan hamlenin bu kümede olup olmadığıdır.

| Lichess | Ortalama tahmin | Oynanan | Brier |
|---|---:|---:|---:|
| <1000 | %49,47 | 46/100 | 0,1624 |
| 1000–1399 | %49,92 | 47/100 | 0,1621 |
| 1400–1799 | %54,92 | 53/100 | 0,1371 |
| 1800–2199 | %59,10 | 56/100 | 0,1463 |
| 2200–2500 | %64,93 | 52/100 | 0,2212 |
| Dengeli toplam | %55,67 | 254/500 | 0,1658 |

Brier, tahmin ile 0/1 sonuç arasındaki kare farkların ortalamasıdır. En yüksek grupta tahmin 12,93 yüzde puan fazla. Her grupta örnek küçük, eğitim dönemiyle örtüşme olası. Yalnızca 12 kararda motor mat puanı verdi. Bu çalışma bağımsız doğrulama, 500 puana özel ölçüm veya mat türüne göre kalibrasyon sağlamaz. Chess.com için ayrı kalibrasyon yapılmadı.

## Tekrar çalıştırma

README'deki 2025-01.zst dosyasını kullanın (SHA-256 651d8d2cb3dd7d886b1d1a32aaab4fe5985680ef5f8d39ef5a65737df7802c4e). Python bağımlılıkları requirements.txt dosyasındadır. Node 24 kullanıldı.

```sh
npm install --no-save onnxruntime-web@1.23.2
curl -fL https://raw.githubusercontent.com/CSSLab/maia-platform-frontend/53759b352ecfd128e6643cc67289c4bc4e107fd6/public/maia3/maia3_simplified.onnx -o ../maia.onnx
python maia_sample.py ../2025-01.zst > ../scores
node maia_eval.mjs ../maia.onnx ../scores
node test_maia.mjs
# Ayrı terminalde python -m http.server 8766
python smoke_maia.py
```

Playwright Chromium, 390×844 mobil görünüm, yerel uygulama ve uzak model, tek deneme. ONNX aktarımı 5,08 sn, ilk yüzde 7,75 sn, yeniden açılış 2,09 sn. İki açılışta tek ONNX isteği. Fiziksel telefon veya mobil bağlantı ölçülmedi. Tarayıcı depolamayı temizlerse veya Cache Storage kullanılamazsa dosya yeniden indirilebilir.

## Kaynaklar ve lisanslar

- [CSSLab Maia Chess Platform](https://github.com/CSSLab/maia-platform-frontend/tree/53759b352ecfd128e6643cc67289c4bc4e107fd6) • [GPL-3.0](Copying.txt). HumanChess için tensor.ts ve maia.ts işlevleri sadeleştirilerek maia.mjs içinde uyarlandı. all_moves_maia3.json yalnızca boşlukları değiştirilerek aktarıldı. Worker ve arayüz entegrasyonu bu depoda kaynak olarak sunulur.
- [CSSLab Maia‑3](https://github.com/CSSLab/maia3) • [AGPL-3.0 metni](model-license.txt). Bu lisans motor deposunda yer alıyor. Kullanılan ONNX doğrudan yukarıdaki GPL ön yüz deposundan alınır. Dosyaya özel ayrı bir ağırlık lisansı doğrulanamadı. Ağırlıklar burada tekrar dağıtılmaz. SHA-256 47172964fecdc8ee8018e15059dc679baef550766bc7adacec227ada1288624b.
- [ONNX Runtime Web 1.23.2](https://github.com/microsoft/onnxruntime/blob/v1.23.2/LICENSE) • MIT, jsDelivr üzerinden yüklenir. Çıkarım cihazdaki Web Worker içinde yapılır.
