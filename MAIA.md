# HumanChess • Maia‑3

Ana yüzde, aynı puandaki bir rakibe karşı seçili puanın hamle dağılımından gelir. Stockfish 17.1 Lite tüm yasal hamleleri hamle sırası kendisinde olan oyuncu açısından değerlendirir. %60 üstü Kolay, %30–60 Orta, %30 altı Zor. Derinlik 6’dan 14’e ilerlerken sonuç değişebilir.

## Kazanma şansı ve mat

[Lichess Win%](https://lichess.org/page/accuracy) dönüşümünü kullanıyoruz. Motor değerlendirmesi centipawn cinsinden c ise p(c) = 1 / (1 + exp(−0,00368208 × c)). Kazandıran mat 1, kaybettiren mat 0 kabul edilir. Bu ölçü yaklaşık bir kazanma şansıdır, oyun sonu veritabanı garantisi vermez.

En iyi hamleden en fazla **5 yüzde puan** kaybettiren hamlelerin Maia olasılıkları toplanır. Bu ürün eşiğini yeni sonuçlara bakmadan seçtik. Eşitlikte yaklaşık 0,55 piyonluk kayba izin verir. Zorunlu mat varken yaklaşık +8,00 piyon veya daha iyi değerlendirmeleri ve daha uzun matları kapsar. Örneğin +9,00 değerlendirmesi %96,5 civarındadır. Böylece vezirle kazanılan konumda pat veya veziri boşa vermek dışarıda kalırken kazanma şansını koruyan hamleler sayılır. Tamamen kayıp konumlarda da farklar küçülebilir. Kolay etiketi burada kazanmanın kolay olduğu anlamına gelmez.

En kısa mat yalnızca motorun bulduğu en kısa matı aynı mesafede sürdüren ilk hamlelerin toplamıdır. Bu, ana oranın alt kümesidir. Tüm diziyi görme olasılığı ölçülmez. Alttaki eski gerçek maç gruplarının etiketleme yöntemi korunmuştur (genel yakın hamle verisi derinlik 8, beş aday, 20 centipawn).

[Çalışmada](https://arxiv.org/html/2605.19091v1) eğitim için Ocak 2023 – Temmuz 2025 Lichess Blitz oyunları kullanılmıştır. Model süre almaz. İki Elo girdisine de seçili puan verilir. Chess.com değeri doğrudan girildiğinden sonuç yaklaşık kabul edilmelidir. Tempo, hesap puanını ve alttaki grup istatistiklerini değiştirebilir. HumanChess bağımsızdır ve Chess.com ile bağlantısı yoktur.

## Eğitim dönemi sonrası karşılaştırma

[1 Ağustos 2025 Lichess CC0](https://database.lichess.org/) arşivinin ilk 100 MiB bölümünde her grupta ilk 1.000 uygun maçtan maç kimliğinin özetiyle birer yarım hamle seçildi. 5.000 karar, 4.641 farklı FEN, gözlenen puanlar 414–2500. Tekrarlanan açılışlar dahil. Testte aynı motor tüm yasal hamleleri derinlik 8'de değerlendirdi. Tahmin yukarıdaki toplam, sonuç ise oynanan hamlenin bu kümede olup olmadığıdır.

| Lichess | Ortalama tahmin | Oynanan | Brier |
|---|---:|---:|---:|
| <1000 | %74,00 | 729/1000 | 0,1295 |
| 1000–1399 | %77,43 | 759/1000 | 0,1156 |
| 1400–1799 | %80,35 | 805/1000 | 0,1041 |
| 1800–2199 | %84,33 | 818/1000 | 0,1039 |
| 2200–2500 | %85,43 | 812/1000 | 0,1125 |
| Dengeli toplam | %80,31 | 3923/5000 | 0,1131 |

Brier, tahmin ile 0/1 sonuç arasındaki kare farkların ortalamasıdır. Düşük değer daha iyidir. [Grup toplamlarında](maia_results.json) sum olasılıkların, hits isabetlerin, brier kare hataların toplamıdır. Gerçekleşen oran %78,46 iken tahmin %80,31 oldu. En yüksek puan grubunda model 4,23 yüzde puan fazla tahmin etti. İlk 500 kararlık çalışmada hem tarih aralığı hem de başarı ölçütü farklıydı. Artan oranlar tek başına modelin iyileştiğini göstermez.

Maç tarihleri eğitimden sonradır. Tek bir zaman dilimi ve eşit grup ağırlıkları genel oyuncu dağılımını temsil etmez. Oyuncular ve açılışlar tekrar edebilir. 121 kararda ilk sırada pozitif veya negatif mat puanı vardı. Mat türlerine, tek bir puana ya da Chess.com oyuncularına özel kalibrasyon sonucu çıkarılamaz. Tabloda tarayıcıyla aynı ONNX Runtime Web kullanıldı. Aynı kararlarda ek CPU kontrolünde grup ortalamaları 0,005 yüzde puandan az farklı çıktı.

## Tekrar çalıştırma

Node 24, Python 3.12, zstd ve requirements.txt bağımlılıkları kullanıldı. Arşiv parçasının SHA-256 değeri fa6d04fdcf4544cd8219a81eaebe47e3ba9a3a2f3bab373462b0b9339625b638. İlk çalıştırmada 5.000 satır sekiz eşit parçaya ayrılarak hesaplandı ve grup toplamları birleştirildi. Aşağıdaki tek süreçli sürüm tüm satırları sırayla değerlendirir.

```sh
curl -fL -r 0-104857599 https://database.lichess.org/standard/lichess_db_standard_rated_2025-08.pgn.zst -o ../2025-08.zst
npm install --no-save onnxruntime-web@1.23.2
curl -fL https://raw.githubusercontent.com/CSSLab/maia-platform-frontend/53759b352ecfd128e6643cc67289c4bc4e107fd6/public/maia3/maia3_simplified.onnx -o ../maia.onnx
python maia_sample.py ../2025-08.zst > ../scores
node maia_eval.mjs ../maia.onnx ../scores
node test_maia.mjs
# Ayrı terminalde python -m http.server 8766
python smoke_maia.py
```

Önceki sürümün ölçümü. Playwright Chromium, 390×844 mobil görünüm, yerel uygulama ve uzak model, tek deneme. ONNX aktarımı 5,08 sn, ilk yüzde 7,75 sn, yeniden açılış 2,09 sn. İki açılışta tek ONNX isteği. Fiziksel telefon veya mobil bağlantı ölçülmedi. Tarayıcı depolamayı temizlerse veya Cache Storage kullanılamazsa dosya yeniden indirilebilir.

## Kaynaklar ve lisanslar

- [CSSLab Maia Chess Platform](https://github.com/CSSLab/maia-platform-frontend/tree/53759b352ecfd128e6643cc67289c4bc4e107fd6) • [GPL-3.0](Copying.txt). HumanChess için tensor.ts ve maia.ts işlevleri sadeleştirilerek maia.mjs içinde uyarlandı. all_moves_maia3.json yalnızca boşlukları değiştirilerek aktarıldı. Worker ve arayüz entegrasyonu bu depoda kaynak olarak sunulur.
- [CSSLab Maia‑3](https://github.com/CSSLab/maia3) • [AGPL-3.0 metni](model-license.txt). Bu lisans motor deposunda yer alıyor. Kullanılan ONNX doğrudan yukarıdaki GPL ön yüz deposundan alınır. Dosyaya özel ayrı bir ağırlık lisansı doğrulanamadı. Ağırlıklar burada tekrar dağıtılmaz. SHA-256 47172964fecdc8ee8018e15059dc679baef550766bc7adacec227ada1288624b.
- [ONNX Runtime Web 1.23.2](https://github.com/microsoft/onnxruntime/blob/v1.23.2/LICENSE) • MIT, jsDelivr üzerinden yüklenir. Çıkarım cihazdaki Web Worker içinde yapılır.

## October 2025 check and personal estimates

The October 1 Lichess CC0 sample uses the same five bins and decision rule as August, with 1,000 more games per bin. The [raw totals](october.json) give 80.29% predicted versus 3,903/5,000 (78.06%) observed. By ascending rating group, predicted vs observed percentages were 74.51/73.50, 77.15/75.00, 80.14/78.70, 83.61/80.90 and 86.04/82.20. The model still overestimates high-rated play. This is a later sample, not a separate population.

The personal estimate uses earlier games from the same loaded collection, matching player, color, board, side to move, castling and en passant. Only the first occurrence per game counts. For undated imports we assume newest first. With n previous moves, the probability of each move is (5 × Maia probability + times played) / (5 + n). Five pseudo-observations limit the influence of a single game. The main Maia estimate stays separate. Without history the personal estimate is hidden.

For a separate comparison we took the first 1,000 distinct players with a repeated position on plies 3–6 in games of at least ten plies, with rating at most 2500. Each history contains only earlier UTC starts already seen in the archive, up to 29 games. Top prediction matched 477 moves for Maia and 588 after personalization. Mean natural log loss fell from 1.6532 to 1.1316. This tests exact moves in repeated openings only. These games can overlap the general October sample. No claim about unseen middlegames or Chess.com follows.

Use the dependencies and model above. SHA-256 for the prefix is fa433acf2fda7b71fe64ddcb5153c97817ba08b918f51ca7b8e09e6f3fbb1660.

```sh
curl -fL -r 0-104857599 https://database.lichess.org/standard/lichess_db_standard_rated_2025-10.pgn.zst -o ../oct25.zst
python maia_sample.py ../oct25.zst > ../octscores
node maia_eval.mjs ../maia.onnx ../octscores
python personal_sample.py ../oct25.zst > ../repeat
node personal_eval.mjs ../maia.onnx ../repeat
```

## Review labels

The green arrow marks Stockfish's first choice. Up to two blue alternatives meet the five-point rule. The graph shows White's winning chances at depth 10. Its provisional move markers use adjacent positions. Selecting the position before a move gives a refined MultiPV label. Loss thresholds are 2, 5, 10 and 20 percentage points for Excellent, Good, Inaccuracy and Mistake respectively. Larger losses are Blunders. Best is the engine choice. Brilliant is a heuristic for a unique best move keeping at least even chances, beating the next move by more than five points and offering a higher-value piece to a cheaper attacker with a material gap of at least two over the immediate capture. It does not prove a sacrifice. Forced moves are labeled separately.
