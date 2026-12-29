const pairs=`Analiz|Analysis
＋ Oyun ekle|＋ Add game
Oyun ekle|Add game
Tahtayı çevir|Flip board
İlk konum|First position
Önceki|Previous
Sonraki|Next
Son konum|Last position
Ana oyuna dön|Return to game
Puan platformu|Rating platform
Kullanıcı adı|Username
Profil kullanıcı adı|Profile username
Bul|Find
Tempo|Time control
Puan sürgüsü|Rating slider
Elle girildi|Manual rating
Manuel puan|Manual rating
Hesaplama|How it works
Yeniden dene|Retry
Varyantlar|Variations
Doğruluk|Accuracy
Hesapla|Calculate
Oyuncu|Player
Gerçek maçlar|Game statistics
Mat fırsatında kalan süre|Time left
Tüm süreler|All times
10 saniye veya az|10 seconds or less
10 saniyeden fazla|Over 10 seconds
GM’lerle karşılaştır|Compare with GMs
Hamleler|Moves
Kapat|Close
seçilen puanda iyi bir hamle oynama olasılığını tahmin eder. Varyantlarda her hamlenin kendi olasılığı yer alır.|estimates the chance of a good move at your rating. Each variation shows the probability of its first move.
yüklediğin oyunlarda kazanma şansını en fazla 5 yüzde puan düşüren hamlelerin oranıdır. Tek seçenekli konumlar sayılmaz.|is the share of moves losing at most five percentage points of winning chances. Forced moves are excluded.
Yöntem ve test sonuçları|Methods and test results
HumanChess bağımsızdır. Chess.com ile bağlantısı yoktur.|HumanChess is independent and is not affiliated with Chess.com.
Terfi|Promotion
İptal|Cancel
Maç platformu|Game platform
Maç temposu|Game time control
Getir|Fetch
Seçili tempoda son 10 maç · Dosyadan PGN veya FEN|Last 10 games at this time control · Import PGN or FEN
Örnek maç|Sample game
Analiz et|Analyze
puan, analiz için 2500 ile sınırlandı.|capped at 2500 for analysis.
Maç puanı|Game rating
Bu tempoda puan yok|Unrated at this speed
Yeni profil ara|Search for another player
Puan aranıyor…|Finding rating…
Puan alınamadı · Elle gir|Rating unavailable · Enter manually
Yükleniyor…|Loading…
GM verisi yüklenemedi|GM data unavailable
Yetersiz veri|Insufficient data
karar)|decisions)
%95 GA|95% CI
yaklaşık|approximate
Chess.com puanı yaklaşık kullanılır.|Chess.com ratings are approximate.
Lichess puanı · Tempo modele girmez.|Lichess ratings · The model does not use time controls.
En kısa mat (M|Fastest mate (M
Oyun sonu|Game over
Puan seç|Choose a rating
Maia yüklenemedi|Maia unavailable
Maia yükleniyor…|Loading Maia…
Motor bekleniyor…|Waiting for engine…
Kazancı koruyan|Preserves the win
İyi hamle olasılığı|Good move probability
Oynanan|Played
Veri yüklenemedi|Data unavailable
Bu platform için veri yok|No data for this platform
İlk tercih · grup oranı|Top choice · group rate
Tek yasal hamle|Only legal move
En sık oynanan ·|Most played ·
Açılış tercihleri|Opening choices
şahlı diziler|checking lines
grup oranı|group rate
gözlem · oran için en az 30 gerekli|observations · 30 required
ilk hamle tahmini|first move estimate
az veri|small sample
Şah çekmeyen ilk hamle için tahmin yok|No estimate for quiet moves
Model yüklenemedi|Model unavailable
Tam mat dizisi bekleniyor|Waiting for mate line
Model için yetersiz veri|Not enough model data
Mat modeli · grup verisinden|Mate model · group data
Yakın hamle dâhil · grup oranı|Including close alternatives · group rate
Ölçümün kapsadığı puanlar ve tempo|Rating range and time control
Opera Oyunu · 1858|Opera Game · 1858
Başlangıç konumu|Starting position
yarım hamle|plies
Beyaz oynar|White to move
Siyah oynar|Black to move
Beyaz|White
Siyah|Black
Motor başlatılamadı. Sayfayı yenileyin.|Engine unavailable. Refresh the page.
En iyi hamle|Best move
Hesaplanıyor…|Analyzing…
Derinlik|Depth
Mat|Checkmate
Siyah kazandı|Black wins
Beyaz kazandı|White wins
Berabere|Draw
Daha az|Show less
Tüm hamleler ↓|All moves ↓
Geçerli standart maç bulunamadı. PGN veya FEN metnini kontrol et.|No valid game. Check your PGN or FEN.
Önce bir oyun ekle.|Add a game first.
Kullanıcı adını kontrol et.|Check the username.
Maçlar aranıyor…|Looking for games…
maçı bulunamadı.|games not found.
Son üç aktif ay tarandı.|Checked the last three active months.
üzerinden maç alınamadı. Kullanıcı adını kontrol et veya PGN dosyasını yükle.|request failed. Check the username or upload a PGN.
Tarama durduruldu.|Scan stopped.
İncelenecek karar yok.|No decisions to analyze.
Durdur|Stop
Motor hazırlanıyor…|Starting engine…
karar inceleniyor ·|decisions ·
İncelenecek hamleler|Moves to review
İlk 12 konum gösteriliyor.|Showing the first 12 positions.
Tarama tamamlanamadı. Yeniden dene.|Scan failed. Try again.
iyi hamle|good moves
Kolay|Easy
Orta|Medium
Zor|Hard
Boğmaca matı|Smothered mate
Son yatay matı|Back rank mate
Vezirle temas matı|Queen contact mate
Vezir matı|Queen mate
Kale matı|Rook mate
Fil matı|Bishop mate
At matı|Knight mate
Piyon matı|Pawn mate
Diğer mat|Other mate
mat hamlesi|mating moves
Şahla başlıyor|Starts with check
Şahsız başlıyor|Quiet first move
şah seçeneği|checks
Tüm puanlar|All ratings
Oklar|Arrows
Değerlendirme|Evaluation
Kişisel|Personal
önceki oyun|earlier games
Grafik yüklenemedi|Chart unavailable
Şahane|Brilliant
En iyi|Best
Mükemmel|Excellent
İyi|Good
İsabetsiz|Inaccuracy
Hata|Mistake
Büyük hata|Blunder
Zorunlu|Forced
Önceki maçlarda aynı konum oynandıysa kişisel oran ayrıca gösterilir.|A personal estimate appears when earlier games contain the same position.
`.trim().split('\n').map(x=>x.split('|'))
const en=new Map(pairs)
export let english=false
try{english=localStorage.getItem('hc-language')==='en'}catch{}
export function t(s){
 if(!english)return s
 return en.has(s.trim())?s.replace(s.trim(),en.get(s.trim())):s
}
export function phrase(s){
 if(!english)return s
 return s.split(' · ').map(t).join(' · ').replace(/(\d+) mat hamlesi/g,'$1 mating moves').replace(/(\d+) şah seçeneği/g,'$1 checks')
}
const originals=[]
export function language(button,refresh){
 const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT)
 while(walk.nextNode()){
  const n=walk.currentNode
  if(en.has(n.data.trim()))originals.push(()=>{n.data=t(original)})
  const original=n.data
 }
 for(const el of document.querySelectorAll('[aria-label],[placeholder],[title]')){
  for(const attr of ['aria-label','title','placeholder']){
   const original=el.getAttribute(attr)
   if(original)originals.push(()=>el.setAttribute(attr,t(original)))
  }
 }
 function apply(){
  document.documentElement.lang=english?'en':'tr'
  document.title='HumanChess • '+t('Analiz')
  button.textContent=english?'TR':'EN'
  for(const f of originals)f()
  for(const b of document.querySelectorAll('nav button[title]'))b.setAttribute('aria-label',b.title)
 }
 apply()
 button.onclick=()=>{
  english=!english
  try{localStorage.setItem('hc-language',english?'en':'tr')}catch{}
  apply();refresh()
 }
}
